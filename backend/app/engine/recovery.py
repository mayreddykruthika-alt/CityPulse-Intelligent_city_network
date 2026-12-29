"""Recovery planning and verification.

CityPulse has no verified way to change router configuration, so every plan is
applied by a person. A recovery only counts after a later observation proves it.
"""
from .city import CORE_LINKS, MONITOR
from .topology import build_graph, cut_off_from


def _commands(port, action):
    return ["enable", "configure terminal", f"interface {port}", action, "end"]


def plan_recovery(diagnosis, observation, enabled_standby=()):
    """Find a standby link that would reconnect the affected devices."""
    ports = observation.host_ports()
    affected = set(diagnosis["affected_devices"])
    standby = [l for l in CORE_LINKS if l.standby and l.id not in enabled_standby]

    for link in standby:
        helps, does_not_help = [], []
        for cause in diagnosis["candidates"]:
            is_link = cause["kind"] == "link_failure"
            failed_nodes = set() if is_link else {cause["target"]}
            graph = build_graph(set(enabled_standby) | {link.id}, host_ports=ports,
                                failed_links=(cause["target"],) if is_link else (),
                                failed_nodes=failed_nodes)
            restored = not affected & (cut_off_from(graph, MONITOR) | failed_nodes)
            (helps if restored else does_not_help).append(cause["target"])
        if helps:
            return {
                "action": "enable_standby_link",
                "link": link.id,
                "execution_mode": "manual",
                "steps": [
                    {"device": link.a, "commands": _commands(link.a_port, "no shutdown")},
                    {"device": link.b, "commands": _commands(link.b_port, "no shutdown")},
                ],
                "rollback": [
                    {"device": link.a, "commands": _commands(link.a_port, "shutdown")},
                    {"device": link.b, "commands": _commands(link.b_port, "shutdown")},
                ],
                "expected_to_restore": sorted(affected),
                "helps_if_cause_is": helps,
                "will_not_help_if_cause_is": does_not_help,
                "explanation": f"Enabling {link.id} gives the affected devices another path.",
            }
    return {
        "action": "manual_repair", "link": None, "execution_mode": "manual", "steps": [],
        "rollback": [], "expected_to_restore": [], "helps_if_cause_is": [],
        "will_not_help_if_cause_is": [c["target"] for c in diagnosis["candidates"]],
        "explanation": "No standby link can restore these devices. Repair the failed item.",
    }


def verify_recovery(expected_devices, observation, applied_at):
    """Verified only if a NEWER observation shows every expected device responding."""
    if observation.taken_at <= applied_at:
        return {"verified": False, "reason": "No observation taken after the action yet.",
                "still_unreachable": sorted(expected_devices)}
    state = observation.reachability()
    missing = sorted(d for d in expected_devices if not state.get(d, False))
    if not expected_devices:
        return {"verified": False, "reason": "Nothing to verify.", "still_unreachable": []}
    if missing:
        return {"verified": False, "reason": "Some devices still do not respond.",
                "still_unreachable": missing}
    return {"verified": True, "reason": f"All {len(expected_devices)} affected devices respond.",
            "still_unreachable": []}
