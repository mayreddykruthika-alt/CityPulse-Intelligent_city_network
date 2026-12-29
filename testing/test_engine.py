"""Engine tests. The snapshot files are real captures from Packet Tracer 9.0.1."""
import copy
import json
from datetime import timedelta
from pathlib import Path

import pytest

from app.engine.diagnosis import diagnose
from app.engine.mobility import detect_moves
from app.engine.paths import analyze_path, degraded_links, single_points_of_failure
from app.engine.policy import can_initiate
from app.engine.recovery import plan_recovery, verify_recovery
from app.engine.traffic import allocate_bandwidth, classify
from app.integration.controller_parser import parse_snapshot

SNAPSHOTS = Path(__file__).resolve().parents[1] / "documentation" / "research" / "snapshots"
STANDBY = "Core-1--Core-3"
AFFECTED = ["AMB-01", "Core-1", "HOSP-PC", "POL-PC", "SW-HOSP-POL"]


def load(name):
    return parse_snapshot(json.loads((SNAPSHOTS / f"{name}.json").read_text()))


def test_real_baseline_is_healthy():
    observation = load("01_baseline")
    assert len(observation.devices) == 6 and len(observation.hosts) == 9
    assert diagnose(observation) is None


def test_real_link_failure_is_diagnosed():
    result = diagnose(load("02_core1_core2_down"))
    assert result["affected_devices"] == AFFECTED
    assert result["affected_zones"] == ["Hospital", "Police"]
    assert result["severity"] == "Critical"
    # Reachability cannot separate a dead link from a dead Core-1, and must say so
    assert result["certainty"] == "ambiguous"
    assert {c["target"] for c in result["candidates"]} == {"Core-1--Core-2", "Core-1"}


def test_recovery_plan_names_the_standby_link():
    observation = load("02_core1_core2_down")
    plan = plan_recovery(diagnose(observation), observation)
    assert plan["link"] == STANDBY and plan["execution_mode"] == "manual"
    assert plan["helps_if_cause_is"] == ["Core-1--Core-2"]
    assert plan["will_not_help_if_cause_is"] == ["Core-1"]


def test_recovery_needs_a_newer_healthy_observation():
    down, recovered = load("02_core1_core2_down"), load("03_standby_enabled")
    applied = down.taken_at + timedelta(seconds=1)
    assert not verify_recovery(AFFECTED, down, applied)["verified"]
    assert verify_recovery(AFFECTED, recovered, applied)["verified"]


def test_single_host_failure():
    observation = load("01_baseline")
    observation.hosts["GOV-PC"].reachable = False
    result = diagnose(observation)
    assert result["affected_devices"] == ["GOV-PC"] and result["severity"] == "High"


def test_path_uses_core2_and_reroutes_over_standby():
    assert analyze_path("HOSP-PC", "GOV-PC")["best"]["nodes"] == [
        "HOSP-PC", "SW-HOSP-POL", "Core-1", "Core-2", "Core-3", "SW-COLL-GOV", "GOV-PC"]
    rerouted = analyze_path("HOSP-PC", "GOV-PC", enabled_standby=(STANDBY,),
                            failed_links=("Core-1--Core-2",))
    assert "Core-2" not in rerouted["best"]["nodes"]
    assert analyze_path("HOSP-PC", "GOV-PC", failed_links=("Core-1--Core-2",))["best"] is None


def test_congestion_changes_the_weighted_choice():
    busy = {"Core-1--Core-2": {"utilization_pct": 95}, "Core-2--Core-3": {"utilization_pct": 95}}
    result = analyze_path("Core-1", "Core-3", metrics=busy, enabled_standby=(STANDBY,))
    assert result["best"]["nodes"] == ["Core-1", "Core-3"]
    assert len(degraded_links(busy)) == 2
    assert "Core-1--Core-2" in single_points_of_failure()


def test_classification_matches_router_policy():
    assert classify("10.1.0.100", "10.6.0.100") == "emergency"
    assert classify("10.5.0.100", "10.7.0.10") == "normal"
    assert classify("10.5.0.100", "10.4.0.100") == "institutional"
    assert classify("10.7.0.100", "10.7.0.10") == "background"


def test_emergency_traffic_is_protected_during_congestion():
    result = allocate_bandwidth(100, {"emergency": 40, "institutional": 50,
                                      "normal": 50, "background": 50})
    classes = {c["class"]: c for c in result["classes"]}
    assert result["congested"] and result["source"] == "simulated"
    assert classes["emergency"]["dropped_mbps"] == 0
    assert classes["background"]["allocated_mbps"] == 0
    assert sum(c["allocated_mbps"] for c in result["classes"]) == pytest.approx(100)


def test_mobility_to_traffic_zone():
    before = load("01_baseline")
    after = copy.deepcopy(before)
    after.hosts["AMB-01"].switch, after.hosts["AMB-01"].port = "SW-FIRE-TRAF", "FastEthernet0/3"
    after.hosts["AMB-01"].ip = "10.4.0.101"
    [event] = detect_moves(before, after)
    assert (event["from_zone"], event["to_zone"]) == ("Hospital", "Traffic")
    assert event["gateway"] == "10.4.0.1" and all(c["passed"] for c in event["checks"])
    assert event["new_priority"] == "institutional"
    after.hosts["AMB-01"].ip = "10.1.0.101"      # kept the old address
    assert not detect_moves(before, after)[0]["checks"][0]["passed"]


def test_college_policy():
    assert not can_initiate("College", "Hospital")
    assert can_initiate("Hospital", "College")
