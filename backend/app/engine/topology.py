"""Graph view of the city network."""
import networkx as nx

from .city import all_links


def build_graph(enabled_standby=(), failed_links=(), failed_nodes=(), host_ports=None):
    """Graph of links that can currently carry traffic.

    enabled_standby: ids of standby links that have been switched on.
    failed_links / failed_nodes: removed from the graph.
    """
    graph = nx.Graph()
    for link in all_links(host_ports):
        graph.add_nodes_from([link.a, link.b])
        if link.standby and link.id not in enabled_standby:
            continue
        if link.id in failed_links:
            continue
        graph.add_edge(link.a, link.b, link=link, cost=link.cost)
    graph.remove_nodes_from([n for n in failed_nodes if n in graph])
    return graph


def cut_off_from(graph, vantage):
    """Nodes that cannot be reached from the vantage point."""
    if vantage not in graph:
        return set(graph.nodes)
    return set(graph.nodes) - nx.node_connected_component(graph, vantage)
