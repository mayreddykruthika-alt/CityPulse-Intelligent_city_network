
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import NetworkMetric

router = APIRouter()


@router.get("/metrics")
def get_metrics(
    limit: int = 50,
    db: Session = Depends(get_db)
):
    limit = max(1, min(limit, 500))

    return db.query(NetworkMetric).order_by(
        NetworkMetric.recorded_at.desc()
    ).limit(limit).all()


@router.post("/metrics")
def add_metric(
    latency: float = 0,
    packet_loss: float = 0,
    bandwidth_usage: float = 0,
    utilization: float = 0,
    device_id: int = None,
    db: Session = Depends(get_db)
):
    metric = NetworkMetric(
        device_id=device_id,
        latency=latency,
        packet_loss=packet_loss,
        bandwidth_usage=bandwidth_usage,
        utilization=utilization
    )

    db.add(metric)
    db.commit()
    db.refresh(metric)

    return metric

