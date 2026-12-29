"""Link measurements. Packet Tracer provides none, so these are SIMULATED inputs."""
from datetime import datetime, timezone

from app.database.models import Incident, IncidentEvent, TrafficSample
from app.engine.paths import THRESHOLDS, degraded_links

KEYS = ("utilization_pct", "latency_ms", "loss_pct")


def latest_metrics(db):
    found = {}
    for sample in db.query(TrafficSample).order_by(TrafficSample.id):
        found[sample.link_id] = {k: getattr(sample, k) for k in KEYS}
    return found


def record_metrics(db, link_id, values, source="simulated"):
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    db.add(TrafficSample(at=now, link_id=link_id, source=source, **values))
    problems = degraded_links({link_id: values})
    incident = db.query(Incident).filter_by(kind="link_degraded", target=link_id,
                                            status="Open").first()
    if problems and not incident:
        text = ", ".join(f"{p['metric']} {p['value']} (limit {p['threshold']})" for p in problems)
        incident = Incident(
            title=f"SIMULATED congestion or degradation: {link_id}",
            description=f"{link_id} crossed thresholds: {text}.",
            severity="High", status="Open", affected_device=link_id.replace("--", ", "),
            kind="link_degraded", target=link_id, certainty="single_cause", source=source,
            details={"problems": problems, "thresholds": THRESHOLDS}, created_at=now,
            updated_at=now)
        db.add(incident)
        db.flush()
        db.add(IncidentEvent(incident_id=incident.id, at=now, event="detected",
                             message=incident.description))
    elif incident and not problems:
        incident.status, incident.resolved_at, incident.updated_at = "Resolved", now, now
        db.add(IncidentEvent(incident_id=incident.id, at=now, event="resolved",
                             message="Measurements are back under the thresholds."))
    db.commit()
    return problems
