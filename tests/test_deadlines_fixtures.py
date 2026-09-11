"""Validate deadline engine against published V1-V6 fixtures (public-fixtures.json).
No case-specific values are hard-coded here - only the generic rule functions."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "breach-engine"))

from breach_engine.deadlines import (
    compute_regulator_clock,
    compute_california_consumer_clock,
    compute_california_ag_clock,
)

HERE = os.path.dirname(__file__)
CONFIG = json.load(open(os.path.join(HERE, "..", "rules", "authority-config.json")))
FIXTURES = json.load(open(os.path.join(HERE, "..", "input", "public-fixtures.json")))


def run_case(fx):
    inp = fx["input"]
    awareness = inp["awareness_utc"]
    enc_key = inp["encryption_key_acquired"]

    gdpr = compute_regulator_clock(
        awareness, CONFIG["jurisdictions"]["EU"]["regulator_clock"],
        risk_threshold_met=inp["eu_unique"] > 0, encryption_key_acquired=enc_key,
    )
    ndpa = compute_regulator_clock(
        awareness, CONFIG["jurisdictions"]["Nigeria"]["regulator_clock"],
        risk_threshold_met=inp["nigeria_unique"] > 0, encryption_key_acquired=enc_key,
    )
    ca_consumer = compute_california_consumer_clock(
        awareness, CONFIG["jurisdictions"]["California"]["consumer_clock"],
        statutory_trigger_met=inp["california_unique"] > 0, encryption_key_acquired=enc_key,
    )
    ca_ag = compute_california_ag_clock(
        ca_consumer["deadline_utc"], CONFIG["jurisdictions"]["California"]["ag_sample_clock"],
        california_unique_notified=inp["california_unique"],
    )
    return gdpr, ndpa, ca_consumer, ca_ag


def test_published_fixtures_v1_v6():
    assert len(FIXTURES["fixtures"]) == 6
    for fx in FIXTURES["fixtures"]:
        exp = fx["expected"]
        gdpr, ndpa, ca_consumer, ca_ag = run_case(fx)

        assert gdpr["deadline_utc"] == exp["gdpr_article_33_deadline_utc"], fx["case_id"]
        assert ndpa["deadline_utc"] == exp["ndpa_section_40_deadline_utc"], fx["case_id"]
        assert ca_consumer["deadline_utc"] == exp["california_consumer_deadline_utc"], fx["case_id"]
        assert ca_ag["sample_required"] == exp["california_ag_sample_required"], fx["case_id"]
        assert ca_ag["basis"] == exp["california_ag_deadline_basis"], fx["case_id"]


if __name__ == "__main__":
    test_published_fixtures_v1_v6()
    print("V1-V6 published fixtures: PASS")
