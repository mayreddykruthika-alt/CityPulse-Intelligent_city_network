
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.routing.topology import build_network
from app.routing.shortest_path import find_shortest_path
from app.routing.recovery import simulate_recovery

router = APIRouter()


class RouteRequest(BaseModel):
    source: str
    destination: str


class FailureRequest(BaseModel):
    source: str
    destination: str


@router.get("/routes")
def get_routes():
    graph = build_network()

    return {
        "nodes": list(graph.nodes()),
        "links": [
            {
                "source": source,
                "destination": destination,
                "weight": data["weight"],
                "active": data["active"]
            }
            for source, destination, data in graph.edges(data=True)
        ]
    }


@router.post("/routes/shortest")
def shortest_route(request: RouteRequest):
    graph = build_network()

    try:
        path = find_shortest_path(
            graph,
            request.source,
            request.destination
        )

        return {
            "source": request.source,
            "destination": request.destination,
            "path": path,
            "hops": len(path) - 1
        }

    except (ValueError, Exception) as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@router.post("/simulation/failure")
def simulate_failure(request: FailureRequest):
    try:
        result = simulate_recovery(
            request.source,
            request.destination
        )

        return result

    except Exception as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )
