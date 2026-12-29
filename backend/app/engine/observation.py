"""What was seen on the network at one moment, independent of where it came from."""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class HostState:
    name: str
    ip: str
    switch: str
    port: str
    reachable: bool


@dataclass
class Observation:
    taken_at: datetime
    devices: dict            # router/switch name -> reachable (bool)
    hosts: dict = field(default_factory=dict)   # name -> HostState
    source: str = "simulated"   # live | historical | simulated

    def reachability(self):
        return {**self.devices, **{n: h.reachable for n, h in self.hosts.items()}}

    def unreachable(self):
        return {name for name, ok in self.reachability().items() if not ok}

    def host_ports(self):
        return {n: (h.switch, h.port) for n, h in self.hosts.items() if h.switch and h.port}
