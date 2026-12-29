"""Live network, analysis, incident history, recovery and integration endpoints."""
import asyncio

from fastapi import APIRouter, Depends, HTTPException, Request, WebSocket, WebSocketDisconnect
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import (Incident, IncidentEvent, MobilityEvent, ObservationRecord,
                                 RecoveryOperation, SystemLog)
from app.engine.city import MANAGEMENT_IPS, all_links
from app.engine.paths import analyze_path, degraded_links, single_points_of_failure
from app.engine.traffic import allocate_bandwidth, classify
from app.integration.controller_adapter import AdapterError
from app.services import link_metrics, network_view
from app.services.monitoring_pipeline import (close_incident, enabled_standby_links,
                                              mark_recovery_applied)
from app.services.system_log import write_log

router = APIRouter()
socket_router = APIRouter()


class MetricsInput(BaseModel):
    link_id: str
    utilization_pct: float = Field(0, ge=0, le=100)
    latency_ms: float = Field(0, ge=0)
    loss_pct: float = Field(0, ge=0, le=100)


class CongestionInput(BaseModel):
    capacity_mbps: float = Field(100, gt=0)
    emergency: float = Field(0, ge=0)
    institutional: float = Field(0, ge=0)
    normal: float = Field(0, ge=0)
    background: float = Field(0, ge=0)


class ConnectivityInput(BaseModel):
    source: str
    destination: str


def monitor_of(request: Request):
    return request.app.state.monitor


@router.get("/integration/status")
def integration_status(request: Request):
    return monitor_of(request).status()


@router.post("/integration/sync")
async def integration_sync(request: Request):
    return await monitor_of(request).sync()


@router.get("/topology")
def get_topology(request: Request, db: Session = Depends(get_db)):
    return network_view.topology(db, monitor_of(request))


@router.get("/zones")
def get_zones(request: Request, db: Session = Depends(get_db)):
    return network_view.zones(db, monitor_of(request))


@router.get("/paths/analyze")
def path_analysis(request: Request, source: str, destination: str,
                  db: Session = Depends(get_db)):
    observation = monitor_of(request).observation
    links, nodes, _ = network_view.suspected_failures(db)
    try:
        return analyze_path(source, destination, metrics=link_metrics.latest_metrics(db),
                            enabled_standby=enabled_standby_links(db), failed_links=links,
                            failed_nodes=nodes,
                            host_ports=observation.host_ports() if observation else None)
    except ValueError as error:
        raise HTTPException(400, str(error))


@router.get("/bottlenecks")
def bottlenecks(db: Session = Depends(get_db)):
    metrics = link_metrics.latest_metrics(db)
    return {"degraded": degraded_links(metrics), "metrics": metrics,
            "metrics_source": "simulated",
            "single_points_of_failure": single_points_of_failure(
                enabled_standby=enabled_standby_links(db))}


@router.post("/metrics/links")
async def add_link_metrics(body: MetricsInput, request: Request, db: Session = Depends(get_db)):
    if body.link_id not in {l.id for l in all_links()}:
        raise HTTPException(404, "Unknown link")
    problems = link_metrics.record_metrics(db, body.link_id,
                                           body.model_dump(exclude={"link_id"}))
    await monitor_of(request).notify()
    return {"source": "simulated", "problems": problems}


@router.get("/traffic/classify")
def traffic_classify(source_ip: str, destination_ip: str):
    return {"class": classify(source_ip, destination_ip)}


@router.post("/traffic/simulate")
def traffic_simulate(body: CongestionInput):
    return allocate_bandwidth(body.capacity_mbps, body.model_dump(exclude={"capacity_mbps"}))


@router.post("/connectivity/test")
async def connectivity_test(body: ConnectivityInput, request: Request,
                            db: Session = Depends(get_db)):
    monitor = monitor_of(request)
    observation = monitor.observation
    hosts = observation.hosts if observation else {}

    def address(name):
        ip = hosts[name].ip if name in hosts else MANAGEMENT_IPS.get(name)
        if not ip:
            raise HTTPException(404, f"No known address for {name}")
        return ip

    source_ip, destination_ip = address(body.source), address(body.destination)
    try:
        trace = await asyncio.to_thread(monitor.adapter.trace_path, source_ip, destination_ip)
    except AdapterError as error:
        write_log(db, "warning", "command", f"Path trace failed: {error}")
        raise HTTPException(503, str(error))
    # The controller says COMPLETED even for a trace that stops half way
    last = trace["hops"][-1] if trace["hops"] else {}
    reached = last.get("ip") == destination_ip or last.get("name") == body.destination
    outcome = "reached" if reached else f"stopped at {last.get('name', 'the source')}"
    write_log(db, "info" if reached else "warning", "command",
              f"Path trace {body.source} to {body.destination}: {outcome}")
    return {"source": body.source, "destination": body.destination, "data_source": "live",
            "reached": reached, "stopped_at": None if reached else last.get("name"),
            "class": classify(source_ip, destination_ip), **trace,
            "note": "A path trace follows routing tables; device pings remain the proof of recovery."}


def _incident_or_404(db, incident_id):
    incident = db.get(Incident, incident_id)
    if incident is None:
        raise HTTPException(404, "Incident not found")
    return incident


@router.get("/incidents/{incident_id}/timeline")
def timeline(incident_id: int, db: Session = Depends(get_db)):
    return {
        "incident": _incident_or_404(db, incident_id),
        "events": db.query(IncidentEvent).filter_by(incident_id=incident_id)
                    .order_by(IncidentEvent.at, IncidentEvent.id).all(),
        "recovery": db.query(RecoveryOperation).filter_by(incident_id=incident_id)
                      .order_by(RecoveryOperation.id).all(),
    }


@router.post("/incidents/{incident_id}/close")
async def close(incident_id: int, request: Request, db: Session = Depends(get_db)):
    try:
        incident = close_incident(db, incident_id)
    except ValueError as error:
        raise HTTPException(409, str(error))
    db.refresh(incident)
    await monitor_of(request).notify()
    return incident


@router.get("/recovery")
def recovery_operations(db: Session = Depends(get_db)):
    return db.query(RecoveryOperation).order_by(RecoveryOperation.id.desc()).limit(100).all()


@router.post("/recovery/{operation_id}/applied")
async def recovery_applied(operation_id: int, request: Request, db: Session = Depends(get_db)):
    try:
        operation = mark_recovery_applied(db, operation_id)
    except ValueError as error:
        raise HTTPException(409, str(error))
    db.refresh(operation)
    await monitor_of(request).notify()
    return operation


@router.get("/mobility")
def mobility(db: Session = Depends(get_db)):
    return db.query(MobilityEvent).order_by(MobilityEvent.id.desc()).limit(100).all()


@router.get("/history/observations")
def observation_history(db: Session = Depends(get_db)):
    """One entry per change of the network, oldest first."""
    rows = db.query(ObservationRecord).order_by(ObservationRecord.id.desc()).limit(100).all()
    return [{"taken_at": r.taken_at, "source": r.source, "unreachable_count": r.unreachable_count,
             "total": len(r.data["devices"]) + len(r.data["hosts"])} for r in reversed(rows)]


@router.get("/logs")
def logs(db: Session = Depends(get_db)):
    return db.query(SystemLog).order_by(SystemLog.id.desc()).limit(200).all()


@socket_router.websocket("/ws")
async def websocket(socket: WebSocket):
    # Browsers send an Origin header: refuse pages other than the local dashboard
    origin = socket.headers.get("origin")
    if origin and origin not in socket.app.state.allowed_origins:
        await socket.close(code=1008)
        return
    await socket.accept()
    hub = socket.app.state.monitor.hub
    hub.clients.add(socket)
    try:
        await socket.send_json({"type": "hello", "integration": socket.app.state.monitor.status()})
        while True:
            await socket.receive_text()
    except WebSocketDisconnect:
        pass
    finally:
        hub.clients.discard(socket)
