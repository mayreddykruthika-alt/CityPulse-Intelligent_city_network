"""Background polling of the controller and processing of what changes."""
import asyncio
import logging
import threading
from datetime import datetime, timezone

from app.integration.controller_adapter import AdapterError

from .monitoring_pipeline import process_observation
from .system_log import write_log

logger = logging.getLogger("citypulse.monitor")


def _fingerprint(observation):
    return (tuple(sorted(observation.devices.items())),
            tuple(sorted((h.name, h.ip, h.switch, h.port, h.reachable)
                         for h in observation.hosts.values())))


class Monitor:
    def __init__(self, adapter, session_factory, hub, interval=5.0, settle_seconds=0.0):
        self.adapter, self.session_factory, self.hub = adapter, session_factory, hub
        self.interval, self.settle_seconds = interval, settle_seconds
        self._changed_at = None
        self.state, self.detail = "disconnected", "Not synchronised yet"
        self.observation = None      # last stable observation
        self.last_sync = None
        self._previous = None
        self._lock = threading.Lock()

    def status(self):
        return {"state": self.state, "detail": self.detail,
                "last_sync": self.last_sync.isoformat() if self.last_sync else None,
                "poll_seconds": self.interval,
                "data_source": None if self.observation is None else
                ("live" if self.state == "connected" else "historical")}

    def _set_state(self, db, state, detail):
        if state != self.state:
            write_log(db, "info" if state == "connected" else "warning", "integration",
                      f"{state}: {detail}")
        self.state, self.detail = state, detail

    def poll_once(self):
        """One read of the controller.

        The controller updates devices one at a time over many seconds, so a change is
        acted on only after it has stayed the same for settle_seconds (and two reads).
        """
        with self._lock, self.session_factory() as db:
            if self.state != "connected":
                self.state, self.detail = "connecting", "Contacting the controller"
                previous_failed = True
            else:
                previous_failed = False
            try:
                observation = self.adapter.fetch_observation()
            except AdapterError as error:
                self._previous = None
                if not previous_failed or self.detail != str(error):
                    write_log(db, "warning", "integration", f"{error.state}: {error}")
                self.state, self.detail = error.state, str(error)
                return None
            self._set_state(db, "connected", "Reading live data from Packet Tracer")
            self.last_sync = observation.taken_at
            fingerprint = _fingerprint(observation)
            if fingerprint != self._previous:
                self._previous, self._changed_at = fingerprint, observation.taken_at
                return None
            # The very first picture after start-up does not have to wait
            waited = (observation.taken_at - self._changed_at).total_seconds()
            if self.observation is not None and waited < self.settle_seconds:
                return None
            self.observation = observation
            return process_observation(db, observation)

    def signature(self, db):
        """Changes whenever the dashboard has something new to show."""
        from app.database.models import IncidentEvent, MobilityEvent
        newest = lambda model: getattr(db.query(model).order_by(model.id.desc()).first(), "id", 0)
        return (self.state, _fingerprint(self.observation) if self.observation else None,
                newest(IncidentEvent), newest(MobilityEvent))

    async def notify(self, reason="update"):
        await self.hub.broadcast({"type": reason, "integration": self.status(),
                                  "at": datetime.now(timezone.utc).isoformat()})

    async def sync(self):
        await asyncio.to_thread(self.poll_once)
        await self.notify()
        return self.status()

    async def run(self):
        last = None
        while True:
            try:
                await asyncio.to_thread(self.poll_once)
                with self.session_factory() as db:
                    current = self.signature(db)
                if current != last:
                    last = current
                    await self.notify()
            except Exception:
                logger.exception("Monitoring cycle failed")
                self.state, self.detail = "synchronization_error", "Monitoring cycle failed; see log"
            await asyncio.sleep(self.interval)
