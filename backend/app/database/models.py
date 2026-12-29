
from datetime import datetime

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    Boolean,
    ForeignKey,
    JSON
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
    # Added in Phase 3 (nullable, so older databases can be upgraded in place)
    kind = Column(String)
    target = Column(String)
    certainty = Column(String)
    details = Column(JSON)
    source = Column(String)
    updated_at = Column(DateTime)
    resolved_at = Column(DateTime)


class RecoveryLog(Base):
    __tablename__ = "recovery_logs"

    id = Column(Integer, primary_key=True, index=True)
    failed_link = Column(String, nullable=False)
    alternate_route = Column(String)
    recovery_status = Column(String, default="Pending")
    created_at = Column(DateTime, default=datetime.utcnow)


class IncidentEvent(Base):
    __tablename__ = "incident_events"

    id = Column(Integer, primary_key=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False, index=True)
    at = Column(DateTime, nullable=False, index=True)
    event = Column(String, nullable=False)
    message = Column(String, nullable=False)


class RecoveryOperation(Base):
    __tablename__ = "recovery_operations"

    id = Column(Integer, primary_key=True)
    incident_id = Column(Integer, ForeignKey("incidents.id"), nullable=False, index=True)
    action = Column(String, nullable=False)
    link = Column(String)
    execution_mode = Column(String, nullable=False)
    # recommended | applied | verified | superseded | closed
    status = Column(String, nullable=False, index=True)
    plan = Column(JSON, nullable=False)
    result = Column(JSON)
    created_at = Column(DateTime, nullable=False)
    applied_at = Column(DateTime)
    verified_at = Column(DateTime)


class MobilityEvent(Base):
    __tablename__ = "mobility_events"

    id = Column(Integer, primary_key=True)
    device = Column(String, nullable=False, index=True)
    from_zone = Column(String)
    to_zone = Column(String)
    at = Column(DateTime, nullable=False, index=True)
    source = Column(String, nullable=False)
    details = Column(JSON, nullable=False)


class ObservationRecord(Base):
    """Stored only when the network state changes."""

    __tablename__ = "observations"

    id = Column(Integer, primary_key=True)
    taken_at = Column(DateTime, nullable=False, index=True)
    source = Column(String, nullable=False)
    unreachable_count = Column(Integer, nullable=False)
    data = Column(JSON, nullable=False)


class TrafficSample(Base):
    __tablename__ = "traffic_samples"

    id = Column(Integer, primary_key=True)
    at = Column(DateTime, nullable=False, index=True)
    link_id = Column(String, nullable=False, index=True)
    source = Column(String, nullable=False)
    utilization_pct = Column(Float, default=0.0)
    latency_ms = Column(Float, default=0.0)
    loss_pct = Column(Float, default=0.0)


class SystemLog(Base):
    __tablename__ = "system_logs"

    id = Column(Integer, primary_key=True)
    at = Column(DateTime, nullable=False, index=True)
    level = Column(String, nullable=False)
    category = Column(String, nullable=False)
    message = Column(String, nullable=False)
