"""Adapter, monitor, API and WebSocket tests using a stand-in controller (no Packet Tracer)."""
from datetime import datetime, timedelta, timezone

import httpx
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.database.connection import Base, get_db
from app.database.models import Incident
from app.integration.controller_adapter import (AdapterError, AuthenticationFailed,
                                                ControllerAdapter, ControllerUnreachable)
from app.main import app
from app.services.hub import Hub
from app.services.monitor import Monitor
from test_engine import load


class FakeAdapter:
    """Replays a real captured state with a current timestamp."""

    def __init__(self):
        self.state, self.error = "01_baseline", None

    def fetch_observation(self):
        if self.error:
            raise self.error
        observation = load(self.state)
        observation.taken_at, observation.source = datetime.now(timezone.utc), "simulated"
        return observation


@pytest.fixture
def system(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'l.db'}",
                           connect_args={"check_same_thread": False})
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine)
    adapter, original = FakeAdapter(), app.state.monitor
    app.state.monitor = Monitor(adapter, sessions, Hub())

    def override():
        with sessions() as db:
            yield db
    app.dependency_overrides[get_db] = override
    yield TestClient(app), adapter, sessions
    app.state.monitor = original
    app.dependency_overrides.clear()


def sync(client, times=2):
    for _ in range(times):
        reply = client.post("/api/integration/sync")
    return reply.json()


def test_connection_states(system):
    client, adapter, _ = system
    assert client.get("/api/integration/status").json()["state"] == "disconnected"
    assert sync(client)["state"] == "connected"
    for error in (AuthenticationFailed("no"), ControllerUnreachable("no"), AdapterError("no")):
        adapter.error = error
        status = sync(client, 1)
        assert status["state"] == error.state and status["data_source"] == "historical"


def test_one_odd_reading_does_not_open_an_incident(system):
    client, adapter, sessions = system
    sync(client)
    adapter.state = "02_core1_core2_down"
    sync(client, 1)
    adapter.state = "01_baseline"
    sync(client)
    with sessions() as db:
        assert db.query(Incident).count() == 0


def test_failure_to_recovery_through_the_api(system):
    client, adapter, _ = system
    sync(client)
    adapter.state = "02_core1_core2_down"
    sync(client)
    [incident] = client.get("/api/incidents").json()
    assert incident["severity"] == "Critical" and incident["status"] == "Open"
    links = {l["id"]: l["state"] for l in client.get("/api/topology").json()["links"]}
    assert links["Core-1--Core-2"] == "suspected" and links["Core-1--Core-3"] == "standby_off"
    assert client.get("/api/paths/analyze?source=HOSP-PC&destination=GOV-PC").json()["best"] is None

    operation = client.get("/api/recovery").json()[0]
    assert client.post(f"/api/recovery/{operation['id']}/applied").json()["status"] == "applied"
    adapter.state = "03_standby_enabled"
    sync(client)
    history = client.get(f"/api/incidents/{incident['id']}/timeline").json()
    assert history["incident"]["status"] == "Mitigated"
    assert history["events"][-1]["event"] == "recovery_verified"
    path = client.get("/api/paths/analyze?source=HOSP-PC&destination=GOV-PC").json()
    assert "Core-2" not in path["best"]["nodes"]
    links = {l["id"]: l["state"] for l in client.get("/api/topology").json()["links"]}
    assert links["Core-1--Core-2"] == "down_inferred" and links["Core-1--Core-3"] == "up_inferred"
    assert client.post(f"/api/incidents/{incident['id']}/close").json()["status"] == "Resolved"
    assert client.get("/api/dashboard").json()["total_devices"] == 15


def test_simulated_congestion_opens_and_resolves(system):
    client, _, _ = system
    body = {"link_id": "Core-1--Core-2", "utilization_pct": 95}
    assert client.post("/api/metrics/links", json=body).json()["source"] == "simulated"
    assert client.get("/api/incidents").json()[0]["title"].startswith("SIMULATED")
    client.post("/api/metrics/links", json={**body, "utilization_pct": 20})
    assert client.get("/api/incidents").json()[0]["status"] == "Resolved"
    assert client.post("/api/metrics/links", json={"link_id": "x"}).status_code == 404


def test_websocket_receives_updates(system):
    client, _, _ = system
    with client.websocket_connect("/ws") as socket:
        assert socket.receive_json()["type"] == "hello"
        client.post("/api/integration/sync")
        assert socket.receive_json()["integration"]["state"] == "connected"


def controller(handler):
    return ControllerAdapter("http://controller", "u", "p", httpx.MockTransport(handler))


def test_adapter_reports_refused_login_and_unreachable():
    refused = controller(lambda r: httpx.Response(401, json={"response": {"message": "Bad"}}))
    with pytest.raises(AuthenticationFailed):
        refused.fetch_observation()

    def offline(request):
        raise httpx.ConnectError("refused")
    with pytest.raises(ControllerUnreachable):
        controller(offline).fetch_observation()


def test_adapter_logs_in_again_when_the_ticket_expires():
    logins = []

    def handler(request):
        if request.url.path.endswith("/ticket"):
            logins.append(1)
            return httpx.Response(201, json={"response": {"serviceTicket": f"t{len(logins)}"}})
        if request.headers["X-Auth-Token"] == "t1":
            return httpx.Response(401, json={})
        if request.url.path.endswith("/network-device"):
            return httpx.Response(200, json={"response": [
                {"managementIpAddress": "10.255.0.1", "reachabilityStatus": "Reachable"}]})
        return httpx.Response(200, json={"version": "1.0"})

    assert controller(handler).fetch_observation().devices == {"Core-1": True}
    assert len(logins) == 2


def test_changes_must_settle_before_they_count(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 's.db'}")
    Base.metadata.create_all(engine)
    adapter, clock = FakeAdapter(), [datetime(2026, 1, 1, tzinfo=timezone.utc)]
    original = adapter.fetch_observation

    def timed():
        observation = original()
        observation.taken_at = clock[0]
        return observation
    adapter.fetch_observation = timed
    monitor = Monitor(adapter, sessionmaker(bind=engine), Hub(), settle_seconds=20)

    def poll(seconds):
        clock[0] += timedelta(seconds=seconds)
        return monitor.poll_once()

    poll(0), poll(5)
    adapter.state = "02_core1_core2_down"
    assert poll(5) is None and poll(15) is None
    assert poll(5)["diagnosis"]["severity"] == "Critical"


@pytest.mark.parametrize("last_hop, reached", [("GOV-PC", True), ("Core-2", False)])
def test_trace_that_stops_half_way_is_not_a_success(system, last_hop, reached):
    client, adapter, _ = system
    sync(client)
    adapter.trace_path = lambda *a: {"status": "COMPLETED", "failure_reason": None,
                                     "hops": [{"name": last_hop, "ip": "x", "type": "x"}]}
    body = {"source": "HOSP-PC", "destination": "GOV-PC"}
    assert client.post("/api/connectivity/test", json=body).json()["reached"] is reached
