
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Incident
from app.services.monitoring_pipeline import close_incident

router = APIRouter()


@router.get("/incidents")
def get_incidents(db: Session = Depends(get_db)):
    return db.query(Incident).order_by(
        Incident.created_at.desc()
    ).all()


@router.post("/incidents")
def create_incident(
    title: str,
    description: str = "",
    severity: str = "Low",
    affected_device: str = "",
    db: Session = Depends(get_db)
):
    incident = Incident(
        title=title,
        description=description,
        severity=severity,
        affected_device=affected_device,
        status="Open"
    )

    db.add(incident)
    db.commit()
    db.refresh(incident)

    return incident


@router.patch("/incidents/{incident_id}/resolve")
def resolve_incident(
    incident_id: int,
    db: Session = Depends(get_db)
):
    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    if incident.kind and incident.kind != "link_degraded" and incident.status != "Resolved":
        close_incident(db, incident_id)
    else:
        incident.status = "Resolved"
        db.commit()
    db.refresh(incident)

    return {
        "message": "Incident resolved successfully",
        "incident": incident
    }
