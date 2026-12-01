
from network.simulation.network_scenarios import (
    get_all_scenarios,
    get_scenario,
)


def test_scenarios_are_available():
    scenarios = get_all_scenarios()

    assert len(scenarios) > 0


def test_hospital_failure_scenario():
    scenario = get_scenario(1)

    assert scenario is not None
    assert scenario["institution"] == "Hospital"
    assert scenario["event"] == "link_failure"


def test_invalid_scenario():
    scenario = get_scenario(999)

    assert scenario is None
