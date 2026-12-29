"""Turn Network Controller JSON into an engine Observation."""
from datetime import datetime

from app.engine.city import MANAGEMENT_IPS
from app.engine.observation import HostState, Observation


def parse_observation(network_devices, hosts, taken_at, source="live"):
    """network_devices / hosts: the full replies of GET /network-device and GET /host."""
    by_ip = {ip: name for name, ip in MANAGEMENT_IPS.items()}
    devices = {}
    for entry in network_devices.get("response", []):
        name = by_ip.get(entry.get("managementIpAddress"))  # routers report no hostname
        if name:
            devices[name] = entry.get("reachabilityStatus") == "Reachable"
    found = {}
    for entry in hosts.get("response", []):
        name = entry.get("hostName")
        if name:
            found[name] = HostState(name, entry.get("hostIp", ""),
                                    entry.get("connectedNetworkDeviceName", ""),
                                    entry.get("connectedInterfaceName", ""),
                                    entry.get("pingStatus") == "SUCCESS")
    return Observation(taken_at, devices, found, source)


def parse_snapshot(snapshot, source="historical"):
    """A file saved by tools/pt_snapshot.py."""
    return parse_observation(snapshot["network-device"], snapshot["host"],
                             datetime.fromisoformat(snapshot["taken_at"]), source)
