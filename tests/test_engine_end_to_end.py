"""End-to-end test of engine.run() against a small synthetic facts+inventory
+config input - nothing before this test exercised the full orchestration,
only the individual functions in isolation."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "breach-engine"))

from breach_engine.engine import run

SYNTHETIC_CONFIG = {
    "jurisdictions": {
        "EU": {
            "regulator_clock": {"rule_id": "GDPR-A33", "law": "GDPR Article 33",
                                 "basis": "awareness_plus_72h", "hours": 72},
        },
        "Nigeria": {
            "regulator_clock": {"rule_id": "NDPA-S40", "law": "NDPA s.40",
                                 "basis": "awareness_plus_72h", "hours": 72},
        },
        "California": {
            "consumer_clock": {"rule_id": "CA-1798.82", "law": "CA Civil Code 1798.82",
                                "basis": "awareness_plus_30_calendar_days", "days": 30},
            "ag_sample_clock": {"rule_id": "CA-1798.82(f)", "law": "CA Civil Code 1798.82(f)",
                                 "basis": "consumer_notice_plus_15_calendar_days",
                                 "days": 15, "threshold_residents_notified": 500},
        },
    },
}

SYNTHETIC_FACTS = {
    "events": {
        "awareness_utc": "2026-01-01T00:00:00Z",
        "processor_detected_utc": "2025-12-31T12:00:00Z",
        "processor_notified_controller_utc": "2026-01-01T06:00:00Z",
        "processor_contract_notice_hours": 24,
    },
    "encryption_key_acquired": True,
}

SYNTHETIC_ROWS_SMALL = [
    {"jurisdiction": "EU", "overlap_group": "E1", "unique_subjects": "10",
     "high_risk_subset": "2", "confirmed_exfiltrated": "yes"},
    {"jurisdiction": "California", "overlap_group": "C1", "unique_subjects": "501",
     "high_risk_subset": "0", "confirmed_exfiltrated": "yes"},
]


def test_end_to_end_produces_expected_work_item_rule_ids():
    result = run(SYNTHETIC_FACTS, SYNTHETIC_ROWS_SMALL, SYNTHETIC_CONFIG)
    rule_ids = {w["rule_id"] for w in result["work_items"]}
    # EU: regulator (yes, confirmed>0) + subject (yes, high_risk_confirmed=2>0)
    assert "GDPR-A33" in rule_ids
    assert "GDPR-A34" in rule_ids
    # Nigeria: no rows at all -> no regulator or subject item
    assert "NDPA-S40" not in rule_ids
    assert "NDPA-S40-SUBJECT" not in rule_ids
    # California: 501 > 500 threshold -> consumer notice AND AG sample notice
    assert "CA-1798.82" in rule_ids
    assert "CA-1798.82(f)" in rule_ids
    # Processor clock item is always present
    assert "CONTRACT-PROCESSOR" in rule_ids


def test_end_to_end_deadline_values_are_correct():
    result = run(SYNTHETIC_FACTS, SYNTHETIC_ROWS_SMALL, SYNTHETIC_CONFIG)
    by_rule = {w["rule_id"]: w for w in result["work_items"]}
    assert by_rule["GDPR-A33"]["deadline_utc"] == "2026-01-04T00:00:00Z"
    assert by_rule["CA-1798.82"]["deadline_utc"] == "2026-01-31T00:00:00Z"
    assert by_rule["CA-1798.82(f)"]["deadline_utc"] == "2026-02-15T00:00:00Z"
    assert by_rule["GDPR-A33"]["population_affected"] == 10
    assert by_rule["CA-1798.82"]["population_affected"] == 501


def test_end_to_end_no_triggers_produces_only_processor_item():
    empty_rows = []
    result = run(SYNTHETIC_FACTS, empty_rows, SYNTHETIC_CONFIG)
    rule_ids = [w["rule_id"] for w in result["work_items"]]
    assert rule_ids == ["CONTRACT-PROCESSOR"]


def test_end_to_end_below_california_ag_threshold_skips_ag_notice():
    rows = [{"jurisdiction": "California", "overlap_group": "C1", "unique_subjects": "200",
             "high_risk_subset": "0", "confirmed_exfiltrated": "yes"}]
    result = run(SYNTHETIC_FACTS, rows, SYNTHETIC_CONFIG)
    rule_ids = {w["rule_id"] for w in result["work_items"]}
    assert "CA-1798.82" in rule_ids
    assert "CA-1798.82(f)" not in rule_ids


if __name__ == "__main__":
    test_end_to_end_produces_expected_work_item_rule_ids()
    test_end_to_end_deadline_values_are_correct()
    test_end_to_end_no_triggers_produces_only_processor_item()
    test_end_to_end_below_california_ag_threshold_skips_ag_notice()
    print("End-to-end engine tests: PASS")
