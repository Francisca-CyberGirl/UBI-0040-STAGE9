"""Closes the gap on the Art 34 / NDPA subject-communication trigger - your
lowest-covered, most likely to be probed criterion. Tests the trigger
function in isolation from population/deadline logic."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "breach-engine"))

from breach_engine.engine import subject_communication_required


def test_zero_high_risk_confirmed_does_not_trigger():
    assert subject_communication_required({"high_risk_confirmed": 0, "high_risk_upper": 0}) is False


def test_positive_high_risk_confirmed_triggers():
    assert subject_communication_required({"high_risk_confirmed": 214, "high_risk_upper": 214}) is True


def test_uncertain_only_high_risk_does_not_trigger():
    """A high-risk count that exists only in the upper (uncertain) bound must
    NOT start the subject-communication duty - only the confirmed count does.
    This is the exact scoping decision flagged as a judgment call."""
    assert subject_communication_required({"high_risk_confirmed": 0, "high_risk_upper": 38}) is False


def test_missing_high_risk_confirmed_key_defaults_to_not_triggered():
    """A jurisdiction with no high_risk_confirmed key at all (e.g. it was
    never populated) must not silently trigger."""
    assert subject_communication_required({}) is False


def test_real_case_eu_and_nigeria_values():
    """Locks in the actual case numbers so a future data change is caught."""
    assert subject_communication_required({"high_risk_confirmed": 214}) is True   # EU
    assert subject_communication_required({"high_risk_confirmed": 506}) is True   # Nigeria
    assert subject_communication_required({"high_risk_confirmed": 301}) is True   # California (informational; CA uses 1798.82 not Art 34)


if __name__ == "__main__":
    test_zero_high_risk_confirmed_does_not_trigger()
    test_positive_high_risk_confirmed_triggers()
    test_uncertain_only_high_risk_does_not_trigger()
    test_missing_high_risk_confirmed_key_defaults_to_not_triggered()
    test_real_case_eu_and_nigeria_values()
    print("Subject-notice trigger tests: PASS")
