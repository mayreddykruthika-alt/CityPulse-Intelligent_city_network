
from app.routing.shortest_path import find_shortest_path


def find_alternate_route(
    graph,
    source,
    destination,
    failed_source,
    failed_destination
):
    if not graph.has_edge(failed_source, failed_destination):
        raise ValueError("The specified link does not exist")

    # Work on a copy so the original graph is not changed
    updated_graph = graph.copy()

    updated_graph[failed_source][failed_destination]["active"] = False

    alternate_path = find_shortest_path(
        updated_graph,
        source,
        destination
    )

    return {
        "failed_link": [
            failed_source,
            failed_destination
        ],
        "alternate_route": alternate_path,
        "hops": len(alternate_path) - 1
    }
