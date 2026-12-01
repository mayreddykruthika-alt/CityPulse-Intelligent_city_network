
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Boolean,
    ForeignKey
)

from .connection import Base


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    device_type = Column(String, nullable=False)
    institution = Column(String, nullable=False)
    ip_address = Column(String, unique=True, nullable=False)
    status = Column(String, default="Unknown")
    created_at = Column(DateTime, default=datetime.utcnow)


class NetworkLink(Base):
    __tablename__ = "network_links"

    id = Column(Integer, primary_key=True, index=True)
    source = Column(String, nullable=False)
    destination = Column(String, nullable=False)
    bandwidth = Column(Float, default=100.0)
    latency = Column(Float, default=0.0)
    packet_loss = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)


class NetworkMetric(Base):
    __tablename__ = "network_metrics"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(Integer, ForeignKey("devices.id"), nullable=True)
    latency = Column(Float, default=0.0)
    packet_loss = Column(Float, default=0.0)
    bandwidth_usage = Column(Float, default=0.0)
    utilization = Column(Float, default=0.0)
    recorded_at = Column(DateTime, default=datetime.utcnow)


class Incident(Base):
    __tablename__ = "incidents"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    description = Column(String)
    severity = Column(String, default="Low")
    status = Column(String, default="Open")
    affected_device = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)


class RecoveryLog(Base):
    __tablename__ = "recovery_logs"

    id = Column(Integer, primary_key=True, index=True)
    failed_link = Column(String, nullable=False)
    alternate_route = Column(String)
    recovery_status = Column(String, default="Pending")
    created_at = Column(DateTime, default=datetime.utcnow)
