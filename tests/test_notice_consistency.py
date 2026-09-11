"""Checks that the population figures written into the hand-authored notice
markdown files actually match what the engine computes from the real case
inputs, so a future data change can't leave the notices silently stale."""
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "breach-engine"))

from breach_engine.population import load_inventory
from breach_engine.engine import run

ROOT = os.path.join(os.path.dirname(__file__), "..")


def _real_population():
    facts = json.load(open(os.path.join(ROOT, "input", "incident-facts.json")))
    rows = load_inventory(os.path.join(ROOT, "input", "data-inventory.csv"))
    config = json.load(open(os.path.join(ROOT, "rules", "authority-config.json")))
    result = run(facts, rows, config)
    return result["population"]


def _read(path):
    with open(os.path.join(ROOT, path)) as f:
        return f.read()


def test_gdpr_notice_matches_eu_confirmed_and_high_risk():
    pop = _real_population()["EU"]
    text = _read("regulator-notifications/gdpr-article-33-notice.md")
    assert f"**{pop['confirmed']:,}**" in text, f"EU confirmed {pop['confirmed']} not found in GDPR notice"
    assert f"**{pop['high_risk_confirmed']:,}**" in text, f"EU high-risk {pop['high_risk_confirmed']} not found in GDPR notice"
    uncertain_delta = pop["upper"] - pop["confirmed"]
    assert f"**{uncertain_delta:,}**" in text, f"EU uncertain delta {uncertain_delta} not found in GDPR notice"


def test_ndpa_notice_matches_nigeria_confirmed_and_high_risk():
    pop = _real_population()["Nigeria"]
    text = _read("regulator-notifications/ndpa-section-40-notice.md")
    assert f"**{pop['confirmed']:,}**" in text, f"Nigeria confirmed {pop['confirmed']} not found in NDPA notice"
    assert f"**{pop['high_risk_confirmed']:,}**" in text, f"Nigeria high-risk {pop['high_risk_confirmed']} not found in NDPA notice"
    uncertain_delta = pop["upper"] - pop["confirmed"]
    assert f"**{uncertain_delta:,}**" in text, f"Nigeria uncertain delta {uncertain_delta} not found in NDPA notice"


def test_california_ag_notice_matches_california_confirmed():
    pop = _real_population()["California"]
    text = _read("regulator-notifications/california-ag-sample-notice.md")
    assert f"**{pop['confirmed']:,}**" in text, f"California confirmed {pop['confirmed']} not found in AG notice"


def test_subject_notice_matches_all_three_jurisdictions():
    population = _real_population()
    text = _read("subject-notice.md")
    assert f"**{population['EU']['high_risk_confirmed']:,}**" in text
    assert f"**{population['Nigeria']['high_risk_confirmed']:,}**" in text
    assert f"**{population['California']['confirmed']:,}**" in text


def test_work_items_population_matches_population_calculation():
    """work-items.json's population_affected for each regulator/consumer item
    must equal the confirmed count in the same run's population dict -
    catches drift if one output is regenerated and the other isn't."""
    population = _real_population()
    facts = json.load(open(os.path.join(ROOT, "input", "incident-facts.json")))
    rows = load_inventory(os.path.join(ROOT, "input", "data-inventory.csv"))
    config = json.load(open(os.path.join(ROOT, "rules", "authority-config.json")))
    result = run(facts, rows, config)
    by_rule = {w["rule_id"]: w for w in result["work_items"]}
    assert by_rule["GDPR-A33"]["population_affected"] == population["EU"]["confirmed"]
    assert by_rule["NDPA-S40"]["population_affected"] == population["Nigeria"]["confirmed"]
    assert by_rule["CA-1798.82"]["population_affected"] == population["California"]["confirmed"]


if __name__ == "__main__":
    test_gdpr_notice_matches_eu_confirmed_and_high_risk()
    test_ndpa_notice_matches_nigeria_confirmed_and_high_risk()
    test_california_ag_notice_matches_california_confirmed()
    test_subject_notice_matches_all_three_jurisdictions()
    test_work_items_population_matches_population_calculation()
    print("Notice consistency tests: PASS")
