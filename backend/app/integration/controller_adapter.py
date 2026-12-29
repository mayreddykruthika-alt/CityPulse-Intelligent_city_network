"""PacketTracerAdapter for the Network Controller REST API.

Only calls verified on Packet Tracer 9.0.1 (documentation/integration_findings.md).
It cannot change device configuration: no such call has been found.
"""
import time
from datetime import datetime, timezone

import httpx

from .controller_parser import parse_observation


class AdapterError(Exception):
    state = "synchronization_error"


class ControllerUnreachable(AdapterError):
    state = "disconnected"


class AuthenticationFailed(AdapterError):
    state = "authentication_failed"


class ControllerAdapter:
    def __init__(self, url, username, password, transport=None):
        self.username, self.password = username, password
        self.client = httpx.Client(base_url=url.rstrip("/") + "/api/v1", timeout=10,
                                   transport=transport, trust_env=False)
        self.ticket = None

    def _send(self, method, path, **kwargs):
        try:
            return self.client.request(method, path, **kwargs)
        except httpx.HTTPError as error:
            self.ticket = None
            raise ControllerUnreachable(
                f"Cannot reach the controller ({type(error).__name__}). Is Packet Tracer open "
                "with Access Enabled on NOC-CTRL?") from error

    @staticmethod
    def _json(reply):
        try:
            return reply.json()
        except ValueError as error:
            raise AdapterError(f"Controller sent a non-JSON reply (HTTP {reply.status_code})") from error

    def _login(self):
        if not self.username or not self.password:
            raise AuthenticationFailed("Controller username/password missing in backend/.env")
        reply = self._send("POST", "/ticket",
                           json={"username": self.username, "password": self.password})
        response = self._json(reply).get("response") or {}
        self.ticket = response.get("serviceTicket")
        if not self.ticket:
            raise AuthenticationFailed(response.get("message") or "Login was refused")

    def _call(self, method, path, **kwargs):
        for attempt in (1, 2):
            if not self.ticket:
                self._login()
            reply = self._send(method, path, headers={"X-Auth-Token": self.ticket}, **kwargs)
            if reply.is_success:
                return self._json(reply)
            self.ticket = None      # the ticket may have expired: log in once more
        raise AdapterError(f"{method} {path} failed with HTTP {reply.status_code}")

    def fetch_observation(self):
        observation = parse_observation(self._call("GET", "/network-device"),
                                        self._call("GET", "/host"),
                                        datetime.now(timezone.utc), source="live")
        if not observation.devices:
            raise AdapterError("The controller lists no CityPulse devices. Add them under "
                               "Provisioning > Network Device.")
        return observation

    def trace_path(self, source_ip, destination_ip, wait_seconds=20):
        """Ask Packet Tracer for the hop-by-hop path between two addresses."""
        created = self._call("POST", "/flow-analysis",
                             json={"sourceIP": source_ip, "destIP": destination_ip})
        trace_id = (created.get("response") or {}).get("flowAnalysisId")
        if not trace_id:
            raise AdapterError("The controller did not start a path trace")
        deadline = time.monotonic() + wait_seconds
        while True:
            result = self._call("GET", f"/flow-analysis/{trace_id}").get("response") or {}
            request = result.get("request") or {}
            if request.get("status") != "INPROGRESS" or time.monotonic() > deadline:
                break
            time.sleep(1)
        return {"status": request.get("status", "UNKNOWN"),
                "failure_reason": request.get("failureReason"),
                "hops": [{"name": h.get("name"), "type": h.get("type"), "ip": h.get("ip")}
                         for h in result.get("networkElementsInfo", [])]}
