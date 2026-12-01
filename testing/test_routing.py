
import networkx as nx


def create_test_network():
    graph = nx.Graph()

    graph.add_edge("Hospital", "Core-1", weight=1)
    graph.add_edge("Core-1", "Core-2", weight=2)
    graph.add_edge("Core-2", "Government", weight=1)
    graph.add_edge("Hospital", "Core-3", weight=4)
    graph.add_edge("Core-3", "Government", weight=2)

    return graph


def test_shortest_path():
    graph = create_test_network()

    path = nx.shortest_path(
        graph,
        source="Hospital",
        target="Government",
        weight="weight",
    )

    assert path[0] == "Hospital"
    assert path[-1] == "Government"


def test_alternate_path_after_failure():
    graph = create_test_network()

    graph.remove_edge("Core-1", "Core-2")

    path = nx.shortest_path(
        graph,
        source="Hospital",
        target="Government",
        weight="weight",
    )

    assert path == ["Hospital", "Core-3", "Government"]
