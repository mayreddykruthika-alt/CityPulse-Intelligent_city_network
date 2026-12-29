"""Full cycle with real captures: detect, recommend, apply, verify, persist."""
from datetime import timedelta

import pytest
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.database.connection import Base
from app.database.initialize import add_missing_columns
from app.database.models import Device, Incident, IncidentEvent, RecoveryOperation
from app.services.monitoring_pipeline import (close_incident, mark_recovery_applied,
                                              process_observation)
from test_engine import load


@pytest.fixture
def sessions(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'p.db'}")
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)


def events(db):
    return [e.event for e in db.query(IncidentEvent).order_by(IncidentEvent.id)]


def test_failure_recovery_cycle_is_persisted(sessions):
    db = sessions()
    process_observation(db, load("01_baseline"))
    assert db.query(Incident).count() == 0 and db.query(Device).count() == 15

    down = load("02_core1_core2_down")
    process_observation(db, down)
    process_observation(db, down)   # polling again must not duplicate anything
    assert db.query(Incident).count() == 1
    assert events(db) == ["detected", "recovery_recommended"]

    operation = db.query(RecoveryOperation).one()
    mark_recovery_applied(db, operation.id, down.taken_at + timedelta(seconds=5))
    assert db.query(Incident).one().status == "Open"      # applying is not proof

    process_observation(db, load("03_standby_enabled"))
    incident = db.query(Incident).one()
    assert incident.status == "Mitigated" and operation.status == "verified"

    close_incident(db, incident.id)
    db.close()
    fresh = sessions()              # history survives a new session
    assert fresh.query(Incident).one().status == "Resolved"
    assert events(fresh) == ["detected", "recovery_recommended", "recovery_applied",
                             "recovery_verified", "resolved"]


def test_unverified_recovery_stays_open(sessions):
    db = sessions()
    down = load("02_core1_core2_down")
    process_observation(db, down)
    operation = db.query(RecoveryOperation).one()
    mark_recovery_applied(db, operation.id, down.taken_at - timedelta(seconds=1))
    process_observation(db, down)
    assert events(db)[-1] == "recovery_applied"           # too early to judge
    down.taken_at += timedelta(seconds=120)
    process_observation(db, down)
    assert operation.status == "applied" and db.query(Incident).one().status == "Open"
    assert events(db)[-1] == "recovery_not_verified"


def test_old_database_is_upgraded_without_losing_rows(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with engine.begin() as c:
        c.execute(text("CREATE TABLE incidents (id INTEGER PRIMARY KEY, title VARCHAR NOT NULL,"
                       " description VARCHAR, severity VARCHAR, status VARCHAR,"
                       " affected_device VARCHAR, created_at DATETIME)"))
        c.execute(text("INSERT INTO incidents (title, status) VALUES ('old row', 'Open')"))
    Base.metadata.create_all(engine)
    add_missing_columns(engine)
    row = sessionmaker(bind=engine)().query(Incident).one()
    assert row.title == "old row" and row.kind is None


def test_hand_registered_duplicate_address_does_not_stop_monitoring(sessions):
    db = sessions()
    db.add(Device(name="Printer", device_type="Printer", institution="Hospital",
                  ip_address="10.1.0.100"))
    db.commit()
    process_observation(db, load("01_baseline"))
    assert db.query(Device).filter_by(name="HOSP-PC").one().ip_address == "10.1.0.100"
    assert db.query(Device).filter_by(name="Printer").one().ip_address.startswith("10.1.0.100 (")
