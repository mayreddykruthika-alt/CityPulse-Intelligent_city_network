"""Root-cause diagnosis by elimination.

Every single link or device failure is tried against the design. A candidate is
kept only if it would make exactly the observed set of devices unreachable.
"""
from .city import (DEVICE_ZONES, EMERGENCY, HOME_PORTS, INSTITUTIONAL, MANAGEMENT_IPS, MONITOR,
                   NORMAL, ROUTERS, ZONES, all_links, zone_of_ip)
from .topology import build_graph, cut_off_from


def _affected_zones(unreachable, observation):
    zones = set()
    for name in unreachable:
        zones.update(DEVICE_ZONES.get(name, []))
        host = observation.hosts.get(name)
        if host:
            zones.add(zone_of_ip(host.ip) or "Unknown")
    return sorted(zones)


def _severity(zones):
    priorities = {ZONES[z].priority for z in zones if z in ZONES}
    if EMERGENCY in priorities:
        return "Critical"
    if INSTITUTIONAL in priorities:
        return "High"
    return "Medium" if NORMAL in priorities else "Low"


def _candidates(observation, enabled_standby):
    ports = observation.host_ports()
    observable = set(observation.reachability())
    observed = observation.unreachable()
    found = []

    def test(kind, target, **failure):
        graph = build_graph(enabled_standby, host_ports=ports, **failure)
        predicted = cut_off_from(graph, MONITOR) | set(failure.get("failed_nodes", ()))
        if predicted & observable == observed:
            found.append({"kind": kind, "target": target})

    for link in all_links(ports):
        if not link.standby or link.id in enabled_standby:
            test("link_failure", link.id, failed_links=(link.id,))
    for name in list(MANAGEMENT_IPS) + list(HOME_PORTS):
        kind = ("router_failure" if name in ROUTERS else
                "switch_failure" if name in MANAGEMENT_IPS else "device_disconnected")
        test(kind, name, failed_nodes=(name,))
    return found


def _how_to_confirm(candidate):
    target = candidate["target"]
    if candidate["kind"] == "link_failure":
        a, b = target.split("--")
        return f"On {a} and {b}, run 'show ip interface brief' and check the port facing the other."
    if candidate["kind"] == "device_disconnected":
        return f"Check the cable, power and IP configuration of {target}."
    return f"Open {target} and check that it is powered on and its CLI responds."


def diagnose(observation, enabled_standby=()):
    """Return None when everything observed is reachable, else a diagnosis."""
    unreachable = observation.unreachable()
    if not unreachable:
        return None
    candidates = _candidates(observation, enabled_standby)
    for candidate in candidates:
        candidate["how_to_confirm"] = _how_to_confirm(candidate)

    zones = _affected_zones(unreachable, observation)
    names = ", ".join(sorted(unreachable))
    if not candidates:
        certainty, kind, target = "unexplained", "multiple_failures", ",".join(sorted(unreachable))
        summary = f"{names} unreachable. No single failure explains this; check for several faults."
    else:
        kind, target = candidates[0]["kind"], candidates[0]["target"]
        certainty = "single_cause" if len(candidates) == 1 else "ambiguous"
        options = " or ".join(f"{c['kind'].replace('_', ' ')} ({c['target']})" for c in candidates)
        summary = f"{names} unreachable. Probable cause: {options}."
        if certainty == "ambiguous":
            summary += " Reachability alone cannot tell these apart."

    return {
        "kind": kind,
        "target": target,
        "certainty": certainty,
        "inferred": True,
        "severity": _severity(zones),
        "affected_devices": sorted(unreachable),
        "affected_zones": zones,
        "candidates": candidates,
        "summary": summary,
        "evidence": [f"{n} did not respond to the controller" for n in sorted(unreachable)]
                    + [f"{sum(observation.reachability().values())} other devices still respond"],
    }
