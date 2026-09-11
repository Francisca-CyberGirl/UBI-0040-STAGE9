"""Orchestrates population, trigger, and deadline modules into one frozen result.

Usage: python3 -m breach_engine.engine <incident_facts.json> <data_inventory.csv> <authority_config.json>
Prints work-items.json-shaped output to stdout. Every value traces back to a
source row/rule ID - nothing here is a hand-typed date or count.
"""
import json
import sys

from .population import load_inventory, calculate_population
from .deadlines import (
    compute_regulator_clock,
    compute_california_consumer_clock,
    compute_california_ag_clock,
    compute_processor_clock,
)
IN_SCOPE = {"EU", "Nigeria", "California"}


def subject_communication_required(jurisdiction_population):
    """GDPR Art 34 / NDPA subject-communication trigger. Deliberately scoped to
    the CONFIRMED high-risk subset only - an uncertain-only high-risk count
    (pending reconciliation) does not, by itself, start this duty, since it
    would mean writing to individuals before their status is confirmed."""
    return jurisdiction_population.get("high_risk_confirmed", 0) > 0


def run(facts, inventory_rows, config):
    population, row_ledger = calculate_population(inventory_rows, in_scope_jurisdictions=IN_SCOPE)
    awareness = facts["events"]["awareness_utc"]
    enc_key = facts["encryption_key_acquired"]

    work_items = []

    # --- Regulator clocks (GDPR Art 33, NDPA s.40) ---
    eu_conf = population.get("EU", {})
    ndpa_conf = population.get("Nigeria", {})

    gdpr33 = compute_regulator_clock(
        awareness, config["jurisdictions"]["EU"]["regulator_clock"],
        risk_threshold_met=eu_conf.get("confirmed", 0) > 0, encryption_key_acquired=enc_key,
    )
    ndpa40 = compute_regulator_clock(
        awareness, config["jurisdictions"]["Nigeria"]["regulator_clock"],
        risk_threshold_met=ndpa_conf.get("confirmed", 0) > 0, encryption_key_acquired=enc_key,
    )

    # --- California consumer + AG sample clocks ---
    ca_conf = population.get("California", {})
    ca_consumer = compute_california_consumer_clock(
        awareness, config["jurisdictions"]["California"]["consumer_clock"],
        statutory_trigger_met=ca_conf.get("confirmed", 0) > 0, encryption_key_acquired=enc_key,
    )
    ca_ag = compute_california_ag_clock(
        ca_consumer["deadline_utc"], config["jurisdictions"]["California"]["ag_sample_clock"],
        california_unique_notified=ca_conf.get("confirmed", 0),
    )

    # --- GDPR Art 34 / NDPA subject clocks (high-risk subset only) ---
    eu_subject_trigger = subject_communication_required(eu_conf)
    ng_subject_trigger = subject_communication_required(ndpa_conf)

    # --- Processor contract clock (documented two-candidate assumption) ---
    processor_clock = compute_processor_clock(
        facts["events"]["processor_detected_utc"],
        awareness,
        facts["events"]["processor_contract_notice_hours"],
        facts["events"]["processor_notified_controller_utc"],
    )

    def item(rule_id, jurisdiction, obligation_type, population_count, deadline_utc, recipient, owner, dependency=None):
        return {
            "rule_id": rule_id,
            "jurisdiction": jurisdiction,
            "obligation_type": obligation_type,
            "population_affected": population_count,
            "deadline_utc": deadline_utc,
            "recipient": recipient,
            "owner": owner,
            "status": "pending",
            "dependency": dependency,
        }

    if gdpr33["triggered"]:
        work_items.append(item("GDPR-A33", "EU", "regulator_notification",
                                eu_conf.get("confirmed", 0), gdpr33["deadline_utc"],
                                "EU supervisory authority (via Meridian Care Ireland Ltd)", "DPO"))
    if eu_subject_trigger:
        work_items.append(item("GDPR-A34", "EU", "subject_communication",
                                eu_conf.get("high_risk_confirmed", 0), None,
                                "affected EU data subjects (high-risk subset)", "DPO",
                                dependency="without undue delay; coordinate with GDPR-A33 notice"))
    if ndpa40["triggered"]:
        work_items.append(item("NDPA-S40", "Nigeria", "regulator_notification",
                                ndpa_conf.get("confirmed", 0), ndpa40["deadline_utc"],
                                "Nigeria Data Protection Commission", "DPO"))
    if ng_subject_trigger:
        work_items.append(item("NDPA-S40-SUBJECT", "Nigeria", "subject_communication",
                                ndpa_conf.get("high_risk_confirmed", 0), None,
                                "affected Nigeria data subjects (high-risk subset)", "DPO",
                                dependency="without undue delay; coordinate with NDPA-S40 notice"))
    if ca_consumer["triggered"]:
        work_items.append(item("CA-1798.82", "California", "consumer_notification",
                                ca_conf.get("confirmed", 0), ca_consumer["deadline_utc"],
                                "affected California residents", "General Counsel"))
    if ca_ag["sample_required"]:
        work_items.append(item("CA-1798.82(f)", "California", "ag_sample_notice",
                                ca_conf.get("confirmed", 0), ca_ag["deadline_utc"],
                                "California Attorney General", "General Counsel",
                                dependency="depends on CA-1798.82 consumer notice completion"))

    work_items.append({
        "rule_id": "CONTRACT-PROCESSOR",
        "jurisdiction": "N/A",
        "obligation_type": "processor_contract_notice",
        "population_affected": None,
        "deadline_utc": processor_clock["deadline_utc"],
        "actual_utc": processor_clock["notified_utc"],
        "breached": processor_clock["breached"],
        "recipient": "Meridian Care (controller)",
        "owner": "CloudHarbor Inc",
        "status": "late" if processor_clock["breached"] else "met",
        "dependency": None,
        "assumption": processor_clock["assumption"],
        "selected_basis": processor_clock["selected_basis"],
        "sensitivity": processor_clock["sensitivity"],
    })

    return {
        "population": population,
        "triggers": {
            "GDPR-A33": gdpr33, "GDPR-A34": {"triggered": eu_subject_trigger},
            "NDPA-S40": ndpa40, "NDPA-S40-SUBJECT": {"triggered": ng_subject_trigger},
            "CA-1798.82": ca_consumer, "CA-1798.82(f)": ca_ag,
        },
        "work_items": work_items,
        "row_ledger": row_ledger,
    }


def main():
    facts = json.load(open(sys.argv[1]))
    rows = load_inventory(sys.argv[2])
    config = json.load(open(sys.argv[3]))
    result = run(facts, rows, config)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
