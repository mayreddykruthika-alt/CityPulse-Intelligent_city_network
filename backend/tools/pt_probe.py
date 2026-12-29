"""Read-only probe of the Packet Tracer Network Controller.

Logs in with the credentials in backend/.env and calls GET endpoints only.
Never prints the password or the service ticket.

Usage: python3 tools/pt_probe.py [endpoint ...]
"""
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[1] / ".env"
DEFAULT_ENDPOINTS = [
    "network-device", "host", "topology/physical-topology",
    "network-health", "assurance/health", "assurance/health-issues",
    "discovery", "flow-analysis",
]


def load_env():
    values = {}
    for line in ENV_FILE.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith("#") and "=" in line:
            key, value = line.split("=", 1)
            values[key.strip()] = value.strip()
    return values


def call(url, body=None, ticket=None):
    headers = {"Content-Type": "application/json"}
    if ticket:
        headers["X-Auth-Token"] = ticket
    data = json.dumps(body).encode() if body is not None else None
    request = urllib.request.Request(url, data=data, headers=headers)
    try:
        with urllib.request.urlopen(request, timeout=10) as response:
            status, raw = response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        status, raw = error.code, error.read().decode()
    try:
        return status, json.loads(raw)
    except ValueError:
        return status, raw


def main():
    env = load_env()
    base = env.get("PT_CONTROLLER_URL", "http://127.0.0.1:58000") + "/api/v1"
    user = env.get("PT_CONTROLLER_USERNAME")
    password = env.get("PT_CONTROLLER_PASSWORD")
    if not user or not password:
        sys.exit("Username or password is empty in backend/.env")

    try:
        status, reply = call(base + "/ticket", {"username": user, "password": password})
    except OSError as error:
        sys.exit(f"Cannot reach the controller: {error}")

    response = reply.get("response") if isinstance(reply, dict) else None
    ticket = response.get("serviceTicket") if isinstance(response, dict) else None
    if not ticket:
        detail = response if isinstance(response, dict) else {}
        sys.exit(f"Login failed: HTTP {status} {detail.get('errorCode')} {detail.get('message')}")
    print(f"Login OK (HTTP {status}); reply fields: {sorted(response)}")

    for endpoint in sys.argv[1:] or DEFAULT_ENDPOINTS:
        status, reply = call(f"{base}/{endpoint}", ticket=ticket)
        print(f"\n=== GET /{endpoint} -> HTTP {status}")
        print(json.dumps(reply, indent=1)[:2500] if not isinstance(reply, str) else reply[:300])


if __name__ == "__main__":
    main()
