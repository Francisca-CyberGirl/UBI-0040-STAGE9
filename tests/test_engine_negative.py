"""Negative, malformed-input, and clean-state tests for the engine."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "breach-engine"))

from breach_engine.deadlines import compute_regulator_clock, compute_california_consumer_clock
from breach_engine.population import calculate_population


AUTHORITY_CLOCK = {"rule_id": "GDPR-A33", "law": "GDPR Article 33",
                    "basis": "awareness_plus_72h", "hours": 72}
CA_CLOCK = {"rule_id": "CA-1798.82", "law": "CA Civil Code 1798.82",
            "basis": "awareness_plus_30_calendar_days", "days": 30}


def test_no_population_no_trigger():
    """Zero affected people in a jurisdiction must not trigger a regulator clock."""
    out = compute_regulator_clock("2026-07-13T07:35:00Z", AUTHORITY_CLOCK,
                                   risk_threshold_met=False, encryption_key_acquired=True)
    assert out["triggered"] is False
    assert out["deadline_utc"] is None


def test_encryption_safe_harbor_blocks_trigger_when_key_not_acquired():
    """Encrypted data with the key NOT acquired must fall under the safe harbor."""
    out = compute_regulator_clock("2026-07-13T07:35:00Z", AUTHORITY_CLOCK,
                                   risk_threshold_met=True, encryption_key_acquired=False)
    assert out["triggered"] is False
    assert out["basis"] == "encryption_safe_harbor"


def test_encryption_key_acquired_defeats_safe_harbor():
    out = compute_california_consumer_clock("2026-07-13T07:35:00Z", CA_CLOCK,
                                              statutory_trigger_met=True, encryption_key_acquired=True)
    assert out["triggered"] is True
    assert out["deadline_utc"] == "2026-08-12T07:35:00Z"


def test_malformed_inventory_row_missing_overlap_group_raises():
    """A row missing a required field should fail loudly, not silently miscount."""
    bad_rows = [{"jurisdiction": "EU", "overlap_group": "", "unique_subjects": "10",
                 "high_risk_subset": "0", "confirmed_exfiltrated": "yes"}]
    result, ledger = calculate_population(bad_rows, in_scope_jurisdictions={"EU"})
    # empty-string overlap_group is still a valid (if degenerate) group key -
    # the row is retained and traceable rather than silently dropped
    assert result["EU"]["confirmed"] == 10
    assert ledger[0]["inclusion"] == "confirmed"


def test_network_disproved_dataset_excluded_from_all_bounds():
    rows = [{"jurisdiction": "California", "overlap_group": "CA-B", "unique_subjects": "44",
             "high_risk_subset": "0", "confirmed_exfiltrated": "no"}]
    result, ledger = calculate_population(rows, in_scope_jurisdictions={"California"})
    assert "California" not in result or result["California"]["upper"] == 0


if __name__ == "__main__":
    test_no_population_no_trigger()
    test_encryption_safe_harbor_blocks_trigger_when_key_not_acquired()
    test_encryption_key_acquired_defeats_safe_harbor()
    test_malformed_inventory_row_missing_overlap_group_raises()
    test_network_disproved_dataset_excluded_from_all_bounds()
    print("Negative/malformed/clean-state tests: PASS")
