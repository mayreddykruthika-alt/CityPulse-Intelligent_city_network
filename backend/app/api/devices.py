
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database.connection import get_db
from app.database.models import Device

router = APIRouter()


@router.get("/devices")
def get_devices(db: Session = Depends(get_db)):
    return db.query(Device).order_by(Device.id).all()


@router.get("/devices/{device_id}")
def get_device(device_id: int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    return device


@router.post("/devices")
def add_device(
    name: str,
    device_type: str,
    institution: str,
    ip_address: str,
    db: Session = Depends(get_db)
):
    existing = db.query(Device).filter(
        Device.ip_address == ip_address
    ).first()

    if existing:
        raise HTTPException(
            status_code=400,
            detail="This IP address is already registered"
        )

    device = Device(
        name=name,
        device_type=device_type,
        institution=institution,
        ip_address=ip_address,
        status="Unknown"
    )

    db.add(device)
    db.commit()
    db.refresh(device)

    return device


@router.delete("/devices/{device_id}")
def delete_device(device_id: int, db: Session = Depends(get_db)):
    device = db.query(Device).filter(
        Device.id == device_id
    ).first()

    if not device:
        raise HTTPException(
            status_code=404,
            detail="Device not found"
        )

    db.delete(device)
    db.commit()

    return {"message": "Device deleted successfully"}
