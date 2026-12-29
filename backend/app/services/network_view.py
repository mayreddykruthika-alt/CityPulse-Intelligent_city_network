"""Combine the designed network with what was last observed."""
from app.database.models import Incident
from app.engine.city import MANAGEMENT_IPS, MONITOR, PORT_ZONES, ROUTERS, ZONES, all_links, zone_of_ip
from app.services.monitoring_pipeline import ACTIVE, enabled_standby_links


def outage_incident(db):
    return db.query(Incident).filter(Incident.status.in_(ACTIVE), Incident.kind.isnot(None),
                                     Incident.kind != "link_degraded").first()


def suspected_failures(db):
    """(links, nodes) that an active incident still blames."""
    incident = outage_incident(db)
    candidates = (incident.details or {}).get("candidates", []) if incident else []
    if incident and incident.status == "Mitigated":
        # The devices respond again, so "that device is dead" has been disproven
        candidates = [c for c in candidates if c["kind"] == "link_failure"]
    links = [c["target"] for c in candidates if c["kind"] == "link_failure"]
    nodes = [c["target"] for c in candidates if c["kind"] != "link_failure"]
    return links, nodes, len(candidates) == 1


def topology(db, monitor):
    observation = monitor.observation
    reach = observation.reachability() if observation else {}
    ports = observation.host_ports() if observation else {}
    enabled = enabled_standby_links(db)
    bad_links, _, certain = suspected_failures(db)

    nodes, seen = [], set()
    links = []
    for link in all_links(ports):
        if link.standby and link.id not in enabled:
            state = "standby_off"
        elif link.id in bad_links:
            state = "down_inferred" if certain else "suspected"
        elif all(reach.get(end, end == MONITOR) for end in (link.a, link.b)):
            state = "up_inferred"
        else:
            state = "unknown"
        links.append({"id": link.id, "source": link.a, "target": link.b,
                      "source_port": link.a_port, "target_port": link.b_port,
                      "cost": link.cost, "capacity_mbps": link.capacity_mbps,
                      "standby": link.standby, "state": state})
        for name in (link.a, link.b):
            if name in seen:
                continue
            seen.add(name)
            host = observation.hosts.get(name) if observation else None
            kind = ("router" if name in ROUTERS else "switch" if name in MANAGEMENT_IPS else
                    "controller" if name == MONITOR else "host")
            status = "unknown" if name not in reach else ("online" if reach[name] else "offline")
            if name == MONITOR and monitor.state == "connected":
                status = "online"       # it is the one answering us
            nodes.append({"id": name, "type": kind, "status": status,
                          "ip": host.ip if host else MANAGEMENT_IPS.get(name),
                          "zone": zone_of_ip(host.ip) if host else
                          PORT_ZONES.get(ports.get(name)),
                          "location": f"{host.switch} {host.port}" if host else None})
    return {"data_source": monitor.status()["data_source"],
            "observed_at": observation.taken_at.isoformat() if observation else None,
            "link_state_note": "Link states are inferred from device reachability and the design.",
            "nodes": nodes, "links": links}


def zones(db, monitor):
    observation = monitor.observation
    result = []
    for zone in ZONES.values():
        hosts = [h for h in (observation.hosts.values() if observation else [])
                 if zone_of_ip(h.ip) == zone.name]
        result.append({"name": zone.name, "vlan": zone.vlan, "subnet": zone.subnet,
                       "gateway": zone.gateway, "priority": zone.priority,
                       "hosts": sorted(h.name for h in hosts),
                       "online": sum(h.reachable for h in hosts), "total": len(hosts)})
    return result
