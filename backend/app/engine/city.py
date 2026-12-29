"""The designed city network (documentation/00_phase0_findings_and_design.md, section 7).

This is the DESIGN, not live data. The controller does not report router-to-router
links, so link state is inferred by comparing observations against this model.
"""
import ipaddress
from dataclasses import dataclass

MONITOR = "NOC-CTRL"  # reachability is observed from the Network Controller

EMERGENCY, INSTITUTIONAL, NORMAL, BACKGROUND = "emergency", "institutional", "normal", "background"
PRIORITY_ORDER = [EMERGENCY, INSTITUTIONAL, NORMAL, BACKGROUND]


@dataclass(frozen=True)
class Zone:
    name: str
    vlan: int
    subnet: str
    priority: str

    @property
    def gateway(self):
        return str(ipaddress.ip_network(self.subnet)[1])


ZONES = {z.name: z for z in [
    Zone("Hospital", 10, "10.1.0.0/24", EMERGENCY),
    Zone("Police", 20, "10.2.0.0/24", EMERGENCY),
    Zone("Fire", 30, "10.3.0.0/24", EMERGENCY),
    Zone("Traffic", 40, "10.4.0.0/24", INSTITUTIONAL),
    Zone("College", 50, "10.5.0.0/24", NORMAL),
    Zone("Government", 60, "10.6.0.0/24", INSTITUTIONAL),
    Zone("NOC", 70, "10.7.0.0/24", BACKGROUND),
]}


@dataclass(frozen=True)
class Link:
    a: str
    a_port: str
    b: str
    b_port: str
    cost: int = 1
    capacity_mbps: int = 100
    standby: bool = False

    @property
    def id(self):
        return f"{self.a}--{self.b}"


CORE_LINKS = [
    Link("Core-1", "GigabitEthernet0/0", "Core-2", "GigabitEthernet0/0", 20, 1000),
    Link("Core-2", "GigabitEthernet0/1", "Core-3", "GigabitEthernet0/0", 20, 1000),
    Link("Core-1", "GigabitEthernet0/1", "Core-3", "GigabitEthernet0/1", 50, 1000, standby=True),
]
UPLINKS = [
    Link("Core-1", "GigabitEthernet0/2", "SW-HOSP-POL", "GigabitEthernet0/1", 1, 1000),
    Link("Core-2", "GigabitEthernet0/2", "SW-FIRE-TRAF", "GigabitEthernet0/1", 1, 1000),
    Link("Core-3", "GigabitEthernet0/2", "SW-COLL-GOV", "GigabitEthernet0/1", 1, 1000),
]

ROUTERS = {"Core-1": "10.255.0.1", "Core-2": "10.255.0.2", "Core-3": "10.255.0.3"}
SWITCHES = {"SW-HOSP-POL": "10.99.1.2", "SW-FIRE-TRAF": "10.99.2.2", "SW-COLL-GOV": "10.99.3.2"}
MANAGEMENT_IPS = {**ROUTERS, **SWITCHES}

# Zones that sit behind each network device
DEVICE_ZONES = {
    "Core-1": ["Hospital", "Police"], "SW-HOSP-POL": ["Hospital", "Police"],
    "Core-2": ["Fire", "Traffic", "NOC"], "SW-FIRE-TRAF": ["Fire", "Traffic", "NOC"],
    "Core-3": ["College", "Government"], "SW-COLL-GOV": ["College", "Government"],
}

# (switch, port) -> zone, taken from the switch VLAN configuration
PORT_ZONES = {
    ("SW-HOSP-POL", "FastEthernet0/1"): "Hospital",
    ("SW-HOSP-POL", "FastEthernet0/2"): "Police",
    ("SW-HOSP-POL", "FastEthernet0/3"): "Hospital",
    ("SW-FIRE-TRAF", "FastEthernet0/1"): "Fire",
    ("SW-FIRE-TRAF", "FastEthernet0/2"): "Traffic",
    ("SW-FIRE-TRAF", "FastEthernet0/3"): "Traffic",
    ("SW-FIRE-TRAF", "FastEthernet0/4"): "NOC",
    ("SW-FIRE-TRAF", "FastEthernet0/5"): "NOC",
    ("SW-FIRE-TRAF", "FastEthernet0/6"): "NOC",
    ("SW-COLL-GOV", "FastEthernet0/1"): "College",
    ("SW-COLL-GOV", "FastEthernet0/2"): "Government",
}

HOME_PORTS = {
    "HOSP-PC": ("SW-HOSP-POL", "FastEthernet0/1"),
    "POL-PC": ("SW-HOSP-POL", "FastEthernet0/2"),
    "AMB-01": ("SW-HOSP-POL", "FastEthernet0/3"),
    "FIRE-PC": ("SW-FIRE-TRAF", "FastEthernet0/1"),
    "TRAF-PC": ("SW-FIRE-TRAF", "FastEthernet0/2"),
    "NOC-SRV": ("SW-FIRE-TRAF", "FastEthernet0/4"),
    "NOC-PC": ("SW-FIRE-TRAF", "FastEthernet0/6"),
    "COLL-PC": ("SW-COLL-GOV", "FastEthernet0/1"),
    "GOV-PC": ("SW-COLL-GOV", "FastEthernet0/2"),
}


def zone_of_ip(ip):
    try:
        address = ipaddress.ip_address(ip)
    except ValueError:
        return None
    return next((z.name for z in ZONES.values() if address in ipaddress.ip_network(z.subnet)), None)


def all_links(host_ports=None):
    """Designed links, with hosts attached to the switch where they currently are."""
    ports = {**HOME_PORTS, **(host_ports or {})}
    links = CORE_LINKS + UPLINKS
    links += [Link(switch, port, host, "FastEthernet0") for host, (switch, port) in ports.items()]
    links.append(Link("SW-FIRE-TRAF", "FastEthernet0/5", MONITOR, "GigabitEthernet0"))
    return links
