"""Weighted Dijkstra path selection and bottleneck analysis.

Routers forward using OSPF cost only. The weighted score here adds latency,
utilisation and loss to explain and compare paths; it does not change routing.
"""
from itertools import islice

import networkx as nx

from .topology import build_graph

DEFAULT_WEIGHTS = {"base": 1.0, "latency_ms": 1.0, "utilization_pct": 0.5, "loss_pct": 5.0}
THRESHOLDS = {"latency_ms": 100.0, "utilization_pct": 80.0, "loss_pct": 10.0}


def link_score(link, metrics=None, weights=None):
    """Return (total, breakdown) for one link."""
    weights = {**DEFAULT_WEIGHTS, **(weights or {})}
    values = (metrics or {}).get(link.id, {})
    breakdown = {"base": link.cost * weights["base"]}
    for key in ("latency_ms", "utilization_pct", "loss_pct"):
        breakdown[key] = values.get(key, 0.0) * weights[key]
    return sum(breakdown.values()), breakdown


def _describe(graph, nodes, metrics, weights):
    hops = []
    for a, b in zip(nodes, nodes[1:]):
        link = graph[a][b]["link"]
        score, breakdown = link_score(link, metrics, weights)
        used = (metrics or {}).get(link.id, {}).get("utilization_pct", 0.0)
        hops.append({"link": link.id, "score": round(score, 2), "breakdown": breakdown,
                     "utilization_pct": used,
                     "available_mbps": round(link.capacity_mbps * (1 - used / 100), 2)})
    return {"nodes": nodes, "score": round(sum(h["score"] for h in hops), 2), "hops": hops}


def analyze_path(source, destination, metrics=None, weights=None, alternatives=3, **topology):
    """Best path plus alternatives, with the reason for the choice."""
    graph = build_graph(**topology)
    for name in (source, destination):
        if name not in graph:
            raise ValueError(f"Unknown or failed node: {name}")
    for a, b, data in graph.edges(data=True):
        data["score"] = link_score(data["link"], metrics, weights)[0]
    try:
        found = list(islice(nx.shortest_simple_paths(graph, source, destination, weight="score"),
                            alternatives))
    except nx.NetworkXNoPath:
        return {"best": None, "alternatives": [],
                "explanation": f"No available path from {source} to {destination}."}

    paths = [_describe(graph, nodes, metrics, weights) for nodes in found]
    best, others = paths[0], paths[1:]
    bottleneck = min(best["hops"], key=lambda h: h["available_mbps"], default=None)
    text = f"{' -> '.join(best['nodes'])} has the lowest weighted score ({best['score']})."
    if others:
        text += f" Next best scores {others[0]['score']} via {' -> '.join(others[0]['nodes'])}."
    else:
        text += " No alternative path exists with the current links."
    return {"best": best, "alternatives": others, "bottleneck": bottleneck, "explanation": text}


def degraded_links(metrics):
    """Links whose measurements cross a threshold."""
    problems = []
    for link_id, values in metrics.items():
        for key, limit in THRESHOLDS.items():
            if values.get(key, 0.0) >= limit:
                problems.append({"link": link_id, "metric": key, "value": values[key],
                                 "threshold": limit})
    return problems


def single_points_of_failure(**topology):
    """Links whose loss would split the network (structural bottlenecks)."""
    graph = build_graph(**topology)
    return sorted(graph[a][b]["link"].id for a, b in nx.bridges(graph)
                  if graph.degree(a) > 1 and graph.degree(b) > 1)
