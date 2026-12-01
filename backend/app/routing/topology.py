
import networkx as nx


def build_network():
    graph = nx.Graph()

    # Core network routers
    graph.add_nodes_from([
        "Core-1",
        "Core-2",
        "Core-3"
    ])

    # Six city institutions
    graph.add_nodes_from([
        "Hospital",
        "Police",
        "Fire",
        "Traffic",
        "College",
        "Government"
    ])

    # Institutional connections
    links = [
        ("Hospital", "Core-1", 2),
        ("Police", "Core-1", 3),
        ("Fire", "Core-2", 2),
        ("Traffic", "Core-2", 3),
        ("College", "Core-3", 2),
        ("Government", "Core-3", 3),

        # Connections between core routers
        ("Core-1", "Core-2", 2),
        ("Core-2", "Core-3", 2),
        ("Core-1", "Core-3", 5)
    ]

    for source, destination, weight in links:
        graph.add_edge(
            source,
            destination,
            weight=weight,
            active=True
        )

    return graph
