
import networkx as nx


def find_shortest_path(graph, source, destination):
    if source not in graph:
        raise ValueError(f"Source node '{source}' does not exist")

    if destination not in graph:
        raise ValueError(
            f"Destination node '{destination}' does not exist"
        )

    # Create a graph containing only active links
    active_graph = nx.Graph()

    active_graph.add_nodes_from(graph.nodes(data=True))

    for u, v, data in graph.edges(data=True):
        if data.get("active", True):
            active_graph.add_edge(
                u,
                v,
                weight=data.get("weight", 1)
            )

    try:
        return nx.shortest_path(
            active_graph,
            source=source,
            target=destination,
            weight="weight",
            method="dijkstra"
        )

    except nx.NetworkXNoPath:
        raise ValueError("No available route between the nodes")
