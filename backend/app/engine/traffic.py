"""Traffic classification and a congestion model that mirrors the router QoS policy."""
from .city import BACKGROUND, EMERGENCY, INSTITUTIONAL, NORMAL, PRIORITY_ORDER, ZONES, zone_of_ip

# Same shares as `policy-map CITY-QOS` (network/configurations/stage4/QoS_all_routers.txt)
GUARANTEED_SHARE = {EMERGENCY: 0.30, INSTITUTIONAL: 0.25, NORMAL: 0.15, BACKGROUND: 0.0}

LABELS = {EMERGENCY: "Critical Emergency", INSTITUTIONAL: "High-Priority Institutional",
          NORMAL: "Normal Institutional", BACKGROUND: "Low-Priority Background"}


def classify(source_ip, destination_ip):
    """The highest-priority zone on either end wins, as in the router class order."""
    found = {ZONES[z].priority for z in (zone_of_ip(source_ip), zone_of_ip(destination_ip)) if z}
    return next((p for p in PRIORITY_ORDER if p in found), BACKGROUND)


def allocate_bandwidth(capacity_mbps, demands_mbps):
    """SIMULATION of priority treatment on one link.

    Each class first receives up to its guaranteed share; spare capacity is then
    handed out strictly in priority order.
    """
    if capacity_mbps <= 0:
        raise ValueError("Capacity must be greater than zero")
    demand = {c: max(0.0, float(demands_mbps.get(c, 0.0))) for c in PRIORITY_ORDER}
    given = {c: min(demand[c], capacity_mbps * GUARANTEED_SHARE[c]) for c in PRIORITY_ORDER}
    spare = capacity_mbps - sum(given.values())
    for name in PRIORITY_ORDER:
        extra = min(spare, demand[name] - given[name])
        given[name] += extra
        spare -= extra
    offered = sum(demand.values())
    return {
        "source": "simulated",
        "capacity_mbps": capacity_mbps,
        "offered_mbps": round(offered, 2),
        "offered_load_pct": round(offered / capacity_mbps * 100, 2),
        "congested": offered > capacity_mbps,
        "classes": [{"class": c, "label": LABELS[c], "demand_mbps": round(demand[c], 2),
                     "allocated_mbps": round(given[c], 2),
                     "dropped_mbps": round(demand[c] - given[c], 2)} for c in PRIORITY_ORDER],
    }
