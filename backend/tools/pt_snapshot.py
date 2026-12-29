"""Save a read-only snapshot of controller data, to compare before/after a change.

Usage: python3 tools/pt_snapshot.py LABEL
"""
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from pt_probe import call, load_env

OUT_DIR = Path(__file__).resolve().parents[2] / "documentation" / "research" / "snapshots"
ENDPOINTS = ["network-device", "host", "topology/physical-topology", "network-health"]


def main():
    env = load_env()
    base = env["PT_CONTROLLER_URL"] + "/api/v1"
    _, reply = call(base + "/ticket", {"username": env["PT_CONTROLLER_USERNAME"],
                                       "password": env["PT_CONTROLLER_PASSWORD"]})
    ticket = reply["response"]["serviceTicket"]
    snapshot = {"taken_at": datetime.now(timezone.utc).isoformat()}
    for endpoint in ENDPOINTS:
        snapshot[endpoint] = call(f"{base}/{endpoint}", ticket=ticket)[1]

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / f"{sys.argv[1]}.json"
    path.write_text(json.dumps(snapshot, indent=1))
    for device in snapshot["network-device"].get("response", []):
        print(f"{device.get('managementIpAddress'):12} {device.get('hostname') or '-':14} "
              f"{device.get('collectionStatus'):12} {device.get('reachabilityStatus'):12} "
              f"links={list(zip(device.get('connectedInterfaceName', []), device.get('connectedNetworkDeviceName', [])))}")
    for host in snapshot["host"].get("response", []):
        print(f"host {host.get('hostName'):9} {host.get('hostIp'):12} {host.get('connectedNetworkDeviceName'):13} "
              f"{host.get('connectedInterfaceName'):16} ping={host.get('pingStatus')}")
    print("health:", snapshot["network-health"])


if __name__ == "__main__":
    main()
