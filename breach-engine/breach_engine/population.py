"""Population calculation from data-inventory.csv.

Rule (from brief.md / evidence-pack.md):
  - Each row is an aggregate of unique subjects, not individual people.
  - overlap_group identifies people represented in more than one dataset;
    count that group once per jurisdiction (max unique_subjects in the group,
    since duplicate rows describe the same subjects, not additional ones).
  - confirmed_exfiltrated == "no": network evidence disproves exfiltration for
    that dataset -> excluded entirely (not even in the upper bound).
  - confirmed_exfiltrated == "yes": counted in confirmed and lower bound.
  - confirmed_exfiltrated == "uncertain": excluded from confirmed/lower,
    included only in the upper bound (reconciliation pending).
"""
import csv
from collections import defaultdict


def load_inventory(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def calculate_population(rows, in_scope_jurisdictions=None):
    """Return per-jurisdiction confirmed/lower/upper unique-subject counts and
    high-risk subset counts, with row-level inclusion/exclusion reasons."""
    groups = defaultdict(list)
    for row in rows:
        groups[(row["jurisdiction"], row["overlap_group"])].append(row)

    result = {}
    row_ledger = []

    for (jurisdiction, overlap_group), group_rows in groups.items():
        if in_scope_jurisdictions and jurisdiction not in in_scope_jurisdictions:
            for r in group_rows:
                row_ledger.append({**r, "inclusion": "out_of_scope_jurisdiction",
                                    "reason": "outside this exercise's jurisdiction set"})
            continue

        statuses = {r["confirmed_exfiltrated"] for r in group_rows}
        unique_subjects = max(int(r["unique_subjects"]) for r in group_rows)
        high_risk = max(int(r["high_risk_subset"]) for r in group_rows)

        if statuses == {"no"} or ("no" in statuses and "yes" not in statuses and "uncertain" not in statuses):
            inclusion = "excluded_network_disproved"
        elif "yes" in statuses:
            inclusion = "confirmed"
        elif "uncertain" in statuses:
            inclusion = "uncertain_upper_only"
        else:
            inclusion = "excluded_network_disproved"

        for r in group_rows:
            row_ledger.append({**r, "inclusion": inclusion,
                                "reason": f"overlap_group {overlap_group} status={sorted(statuses)}"})

        j = result.setdefault(jurisdiction, {
            "confirmed": 0, "lower": 0, "upper": 0, "high_risk_confirmed": 0,
            "high_risk_upper": 0, "groups": []
        })
        j["groups"].append({"overlap_group": overlap_group, "unique_subjects": unique_subjects,
                             "high_risk_subset": high_risk, "inclusion": inclusion})

        if inclusion == "confirmed":
            j["confirmed"] += unique_subjects
            j["lower"] += unique_subjects
            j["upper"] += unique_subjects
            j["high_risk_confirmed"] += high_risk
            j["high_risk_upper"] += high_risk
        elif inclusion == "uncertain_upper_only":
            j["upper"] += unique_subjects
            j["high_risk_upper"] += high_risk
        # excluded_network_disproved contributes nothing

    return result, row_ledger
