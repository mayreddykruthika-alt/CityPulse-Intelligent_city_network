"""Detect devices that moved and check their new network context."""
from .city import PORT_ZONES, ZONES, zone_of_ip
from .paths import analyze_path
from .policy import blocked_destinations


def detect_moves(previous, current, enabled_standby=()):
    events = []
    for name, now in current.hosts.items():
        before = previous.hosts.get(name)
        # Location data of unreachable hosts is stale, so only reachable hosts are judged
        if not before or not now.reachable:
            continue
        if (before.switch, before.port, before.ip) == (now.switch, now.port, now.ip):
            continue
        old_zone = PORT_ZONES.get((before.switch, before.port))
        new_zone = PORT_ZONES.get((now.switch, now.port))
        ip_ok = new_zone is not None and zone_of_ip(now.ip) == new_zone
        checks = [
            {"check": "ip_addressing", "passed": ip_ok,
             "detail": f"{now.ip} " + (f"belongs to {new_zone}" if ip_ok else
                                       f"does not match zone {new_zone}; renew DHCP")},
            {"check": "connectivity", "passed": now.reachable,
             "detail": "Controller ping succeeded"},
        ]
        path = analyze_path(name, "NOC-SRV", enabled_standby=enabled_standby,
                            host_ports=current.host_ports())
        events.append({
            "device": name,
            "from_zone": old_zone, "to_zone": new_zone,
            "from_location": f"{before.switch} {before.port}",
            "to_location": f"{now.switch} {now.port}",
            "old_ip": before.ip, "new_ip": now.ip,
            "gateway": ZONES[new_zone].gateway if new_zone else None,
            "old_priority": ZONES[old_zone].priority if old_zone else None,
            "new_priority": ZONES[new_zone].priority if new_zone else None,
            "blocked_destinations": blocked_destinations(new_zone),
            "path_to_noc": path["best"]["nodes"] if path["best"] else None,
            "checks": checks,
        })
    return events
