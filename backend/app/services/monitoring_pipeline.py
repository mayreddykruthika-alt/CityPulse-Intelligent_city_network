"""Observation in, history out: mobility, incidents, recovery recommendations and proof."""
from dataclasses import asdict
from datetime import datetime, timedelta, timezone

from app.database.models import (Device, Incident, IncidentEvent, MobilityEvent,
                                 ObservationRecord, RecoveryOperation)
from app.engine.city import DEVICE_ZONES, MANAGEMENT_IPS, ROUTERS, zone_of_ip
from app.engine.diagnosis import diagnose
from app.engine.mobility import detect_moves
from app.engine.observation import HostState, Observation
from app.engine.recovery import plan_recovery, verify_recovery

ACTIVE = ("Open", "Mitigated")
# Time for the operator to type the commands and for routing and the controller to catch up
RECOVERY_GRACE = timedelta(seconds=120)


def to_db(moment):
    """SQLite has no time zones: everything is stored as UTC."""
    return moment.astimezone(timezone.utc).replace(tzinfo=None)


def from_db(moment):
    return moment.replace(tzinfo=timezone.utc)


def _state(observation):
    return {"devices": observation.devices,
            "hosts": {n: asdict(h) for n, h in observation.hosts.items()}}


def _last_observation(db):
    record = db.query(ObservationRecord).order_by(ObservationRecord.id.desc()).first()
    if not record:
        return None
    hosts = {n: HostState(**h) for n, h in record.data["hosts"].items()}
    return Observation(from_db(record.taken_at), record.data["devices"], hosts, record.source)


def enabled_standby_links(db):
    """Standby links proven to be on (a verified recovery that is not yet closed)."""
    rows = db.query(RecoveryOperation).filter(RecoveryOperation.status == "verified").all()
    return tuple(r.link for r in rows if r.link)


def _log(db, incident, moment, event, message):
    db.add(IncidentEvent(incident_id=incident.id, at=to_db(moment), event=event, message=message))
    incident.updated_at = to_db(moment)


def _sync_devices(db, observation):
    rows = {d.name: d for d in db.query(Device).all()}
    wanted = {}
    for name, ok in observation.devices.items():
        kind = "Router" if name in ROUTERS else "Switch"
        wanted[name] = (kind, ", ".join(DEVICE_ZONES[name]), MANAGEMENT_IPS[name], ok)
    for name, host in observation.hosts.items():
        wanted[name] = ("Host", zone_of_ip(host.ip) or "Unknown",
                        host.ip or f"unassigned:{name}", host.reachable)
    # ip_address is unique: free changed addresses first so two devices can swap them
    for name, (_, _, ip, _) in wanted.items():
        if name in rows and rows[name].ip_address != ip:
            rows[name].ip_address = f"changing:{name}"
    # A hand-registered device must not block a live one that holds the same address
    live_ips = {ip: name for name, (_, _, ip, _) in wanted.items()}
    for name, row in rows.items():
        if name not in wanted and row.ip_address in live_ips:
            row.ip_address = f"{row.ip_address} (now used by {live_ips[row.ip_address]})"
    db.flush()
    for name, (kind, zone, ip, ok) in wanted.items():
        row = rows.get(name)
        if row is None:
            row = Device(name=name)
            db.add(row)
        row.device_type, row.institution, row.ip_address = kind, zone, ip
        row.status = "Online" if ok else "Offline"


def _recommend(db, incident, diagnosis, observation):
    for old in db.query(RecoveryOperation).filter_by(incident_id=incident.id,
                                                     status="recommended"):
        old.status = "superseded"
    plan = plan_recovery(diagnosis, observation, enabled_standby_links(db))
    db.add(RecoveryOperation(incident_id=incident.id, action=plan["action"], link=plan["link"],
                             execution_mode=plan["execution_mode"], status="recommended",
                             plan=plan, created_at=to_db(observation.taken_at)))
    _log(db, incident, observation.taken_at, "recovery_recommended", plan["explanation"])


def _check_applied_recoveries(db, observation):
    for operation in db.query(RecoveryOperation).filter_by(status="applied").all():
        incident = db.get(Incident, operation.incident_id)
        result = verify_recovery(operation.plan["expected_to_restore"], observation,
                                 from_db(operation.applied_at))
        waiting = observation.taken_at - from_db(operation.applied_at) < RECOVERY_GRACE
        if waiting and not result["verified"]:
            continue    # too early to call it a failure
        changed = operation.result != result
        operation.result = result
        if result["verified"]:
            operation.status = "verified"
            operation.verified_at = to_db(observation.taken_at)
            incident.status = "Mitigated"
            _log(db, incident, observation.taken_at, "recovery_verified", result["reason"])
        elif changed:
            _log(db, incident, observation.taken_at, "recovery_not_verified", result["reason"])


def process_observation(db, observation):
    """Apply one observation. Safe to call repeatedly with an unchanged network."""
    previous = _last_observation(db)
    _sync_devices(db, observation)

    moves = detect_moves(previous, observation, enabled_standby_links(db)) if previous else []
    for move in moves:
        db.add(MobilityEvent(device=move["device"], from_zone=move["from_zone"],
                             to_zone=move["to_zone"], at=to_db(observation.taken_at),
                             source=observation.source, details=move))

    if previous is None or _state(previous) != _state(observation):
        db.add(ObservationRecord(taken_at=to_db(observation.taken_at), source=observation.source,
                                 unreachable_count=len(observation.unreachable()),
                                 data=_state(observation)))
    _check_applied_recoveries(db, observation)
    db.flush()

    diagnosis = diagnose(observation, enabled_standby_links(db))
    incident = db.query(Incident).filter(Incident.status.in_(ACTIVE),
                                         Incident.kind.isnot(None),
                                         Incident.kind != "link_degraded").first()
    if diagnosis:
        signature = (diagnosis["kind"], diagnosis["target"], ",".join(diagnosis["affected_devices"]))
        known = incident and signature == (incident.kind, incident.target, incident.affected_device
                                           .replace(", ", ","))
        if not known:
            is_new = incident is None
            if is_new:
                incident = Incident(created_at=to_db(observation.taken_at))
                db.add(incident)
            incident.title = (f"{diagnosis['kind'].replace('_', ' ').capitalize()}: "
                              f"{', '.join(diagnosis['affected_zones']) or diagnosis['target']}")
            incident.description = diagnosis["summary"]
            incident.severity = diagnosis["severity"]
            incident.status = "Open"
            incident.kind, incident.target = diagnosis["kind"], diagnosis["target"]
            incident.certainty = diagnosis["certainty"]
            incident.affected_device = ", ".join(diagnosis["affected_devices"])
            incident.details = diagnosis
            incident.source = observation.source
            db.flush()
            _log(db, incident, observation.taken_at, "detected" if is_new else "changed",
                 diagnosis["summary"])
            _recommend(db, incident, diagnosis, observation)
    elif incident and incident.status == "Open":
        incident.status = "Resolved"
        incident.resolved_at = to_db(observation.taken_at)
        for operation in db.query(RecoveryOperation).filter_by(incident_id=incident.id):
            if operation.status in ("recommended", "applied"):
                operation.status = "superseded"
        _log(db, incident, observation.taken_at, "resolved",
             "All devices respond again; no verified recovery action was recorded.")
    db.commit()
    return {"diagnosis": diagnosis, "moves": moves,
            "incident_id": incident.id if incident else None}


def mark_recovery_applied(db, operation_id, moment=None):
    """The operator reports that they typed the recommended commands."""
    moment = moment or datetime.now(timezone.utc)
    operation = db.get(RecoveryOperation, operation_id)
    if operation is None or operation.status != "recommended" or not operation.link:
        raise ValueError("No recommended recovery action with that id")
    operation.status, operation.applied_at = "applied", to_db(moment)
    _log(db, db.get(Incident, operation.incident_id), moment, "recovery_applied",
         f"Operator reports enabling {operation.link}; waiting for verification.")
    db.commit()
    return operation


def close_incident(db, incident_id, moment=None):
    """The operator confirms the original fault is repaired and standby links are off again."""
    moment = moment or datetime.now(timezone.utc)
    incident = db.get(Incident, incident_id)
    if incident is None or incident.status not in ACTIVE:
        raise ValueError("No active incident with that id")
    incident.status, incident.resolved_at = "Resolved", to_db(moment)
    for operation in db.query(RecoveryOperation).filter_by(incident_id=incident_id):
        operation.status = "closed" if operation.status == "verified" else "superseded"
    _log(db, incident, moment, "resolved", "Closed by operator.")
    db.commit()
    return incident
