
from app.database.connection import SessionLocal
from app.database.models import RecoveryLog
from app.routing.topology import build_network
from app.routing.alternate_route import find_alternate_route


def simulate_recovery(failed_source, failed_destination):
    graph = build_network()

    db = SessionLocal()

    try:
        result = find_alternate_route(
            graph,
            failed_source,
            failed_destination,
            failed_source,
            failed_destination
        )

        recovery = RecoveryLog(
            failed_link=f"{failed_source} - {failed_destination}",
            alternate_route=" -> ".join(
                result["alternate_route"]
            ),
            recovery_status="Simulated"
        )

        db.add(recovery)
        db.commit()

        return {
            "message": "Alternate route found successfully",
            "failed_link": result["failed_link"],
            "alternate_route": result["alternate_route"],
            "hops": result["hops"],
            "recovery_status": "Simulated"
        }

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
