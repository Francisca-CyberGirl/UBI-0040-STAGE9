"""Malformed authority-config.json must fail loudly (raise), not silently
compute a wrong or default deadline. This is a required test category per
the Technical Assessment Contract ('unattended positive, negative,
malformed-input, and clean-state tests')."""
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "breach-engine"))

from breach_engine.deadlines import compute_regulator_clock, compute_california_ag_clock
from breach_engine.engine import run


def test_missing_hours_key_raises():
    bad_clock = {"rule_id": "GDPR-A33", "law": "GDPR Article 33", "basis": "awareness_plus_72h"}
    with pytest.raises(KeyError):
        compute_regulator_clock("2026-07-13T07:35:00Z", bad_clock,
                                 risk_threshold_met=True, encryption_key_acquired=True)


def test_missing_threshold_key_raises():
    bad_clock = {"rule_id": "CA-1798.82(f)", "law": "CA 1798.82(f)",
                 "basis": "consumer_notice_plus_15_calendar_days", "days": 15}
    with pytest.raises(KeyError):
        compute_california_ag_clock("2026-08-12T07:35:00Z", bad_clock, california_unique_notified=600)


def test_wrong_type_for_hours_raises_on_arithmetic():
    bad_clock = {"rule_id": "GDPR-A33", "law": "GDPR Article 33",
                 "basis": "awareness_plus_72h", "hours": "72"}  # string, not int
    with pytest.raises(TypeError):
        compute_regulator_clock("2026-07-13T07:35:00Z", bad_clock,
                                 risk_threshold_met=True, encryption_key_acquired=True)


def test_engine_run_raises_on_config_missing_jurisdiction():
    incomplete_config = {"jurisdictions": {"EU": {
        "regulator_clock": {"rule_id": "GDPR-A33", "law": "GDPR Article 33",
                             "basis": "awareness_plus_72h", "hours": 72},
    }}}  # Nigeria and California missing entirely
    facts = {
        "events": {"awareness_utc": "2026-01-01T00:00:00Z",
                   "processor_detected_utc": "2025-12-31T12:00:00Z",
                   "processor_notified_controller_utc": "2026-01-01T06:00:00Z",
                   "processor_contract_notice_hours": 24},
        "encryption_key_acquired": True,
    }
    rows = [{"jurisdiction": "Nigeria", "overlap_group": "N1", "unique_subjects": "5",
             "high_risk_subset": "0", "confirmed_exfiltrated": "yes"}]
    with pytest.raises(KeyError):
        run(facts, rows, incomplete_config)


if __name__ == "__main__":
    test_missing_hours_key_raises()
    test_missing_threshold_key_raises()
    test_wrong_type_for_hours_raises_on_arithmetic()
    test_engine_run_raises_on_config_missing_jurisdiction()
    print("Malformed config tests: PASS")
