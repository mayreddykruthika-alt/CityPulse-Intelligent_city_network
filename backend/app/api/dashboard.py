
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Device, Incident, NetworkMetric

router = APIRouter()


@router.get("/dashboard")
def get_dashboard(db: Session = Depends(get_db)):
    total_devices = db.query(Device).count()

    active_devices = db.query(Device).filter(
        Device.status == "Online"
    ).count()

    offline_devices = db.query(Device).filter(
        Device.status == "Offline"
    ).count()

    latest_metrics = db.query(NetworkMetric).order_by(
        NetworkMetric.recorded_at.desc()
    ).limit(20).all()

    average_latency = 0
    average_packet_loss = 0
    average_utilization = 0

    if latest_metrics:
        count = len(latest_metrics)

        average_latency = round(
            sum(m.latency for m in latest_metrics) / count, 2
        )

        average_packet_loss = round(
            sum(m.packet_loss for m in latest_metrics) / count, 2
        )

        average_utilization = round(
            sum(m.utilization for m in latest_metrics) / count, 2
        )

    open_incidents = db.query(Incident).filter(
        Incident.status == "Open"
    ).count()

    if offline_devices > 0 or open_incidents > 0:
        status = "Warning"
    else:
        status = "Healthy"

    return {
        "total_devices": total_devices,
        "active_devices": active_devices,
        "offline_devices": offline_devices,
        "network_health": (
            round(active_devices / total_devices * 100, 2)
            if total_devices else 0
        ),
        "average_latency": average_latency,
        "packet_loss": average_packet_loss,
        "average_utilization": average_utilization,
        "open_incidents": open_incidents,
        "status": status
    }
