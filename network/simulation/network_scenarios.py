
"""
CityPulse Network Simulation Scenarios

These are controlled test scenarios for the application.
They do not directly change Cisco Packet Tracer devices.
"""

SCENARIOS = [
    {
        "id": 1,
        "name": "Hospital Link Failure",
        "institution": "Hospital",
        "event": "link_failure",
        "severity": "Critical",
        "description": "Hospital loses its connection to the core network.",
    },
    {
        "id": 2,
        "name": "Police Network Congestion",
        "institution": "Police Station",
        "event": "high_utilization",
        "severity": "High",
        "description": "Police network utilization exceeds the threshold.",
    },
    {
        "id": 3,
        "name": "Fire Department Packet Loss",
        "institution": "Fire Department",
        "event": "packet_loss",
        "severity": "High",
        "description": "Fire department experiences packet loss.",
    },
    {
        "id": 4,
        "name": "Traffic Control Latency",
        "institution": "Traffic Control",
        "event": "high_latency",
        "severity": "Medium",
        "description": "Traffic control communication experiences high latency.",
    },
    {
        "id": 5,
        "name": "Core Link Failure",
        "institution": "Core Network",
        "event": "core_link_failure",
        "severity": "Critical",
        "description": "A connection between core routers becomes unavailable.",
    },
]


def get_all_scenarios():
    return SCENARIOS


def get_scenario(scenario_id):
    for scenario in SCENARIOS:
        if scenario["id"] == scenario_id:
            return scenario

    return None


if __name__ == "__main__":
    for scenario in get_all_scenarios():
        print(f'{scenario["id"]}. {scenario["name"]}')
        print(f'   Event: {scenario["event"]}')
        print(f'   Severity: {scenario["severity"]}')
        print()
