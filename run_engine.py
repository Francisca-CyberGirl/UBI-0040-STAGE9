#!/usr/bin/env python3
"""Entry command for a clean-environment run:
    python3 run_engine.py input/incident-facts.json input/data-inventory.csv rules/authority-config.json
Writes work-items.json, deadline-ledger.csv, population-calculation.csv to the submission root.
"""
import csv
import json
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "breach-engine"))

from breach_engine.population import load_inventory
from breach_engine.engine import run


def main():
    facts_path, inventory_path, config_path = sys.argv[1:4]
    facts = json.load(open(facts_path))
    rows = load_inventory(inventory_path)
    config = json.load(open(config_path))
    result = run(facts, rows, config)

    root = os.path.dirname(__file__)
    with open(os.path.join(root, "work-items.json"), "w") as f:
        json.dump({"work_items": result["work_items"], "source": "breach_engine.engine"}, f, indent=2)

    with open(os.path.join(root, "population-calculation.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["jurisdiction", "overlap_group", "unique_subjects", "high_risk_subset", "inclusion"])
        for jur, data in result["population"].items():
            for g in data["groups"]:
                w.writerow([jur, g["overlap_group"], g["unique_subjects"], g["high_risk_subset"], g["inclusion"]])
        w.writerow([])
        w.writerow(["jurisdiction", "confirmed", "lower", "upper", "high_risk_confirmed", "high_risk_upper"])
        for jur, data in result["population"].items():
            w.writerow([jur, data["confirmed"], data["lower"], data["upper"],
                        data["high_risk_confirmed"], data["high_risk_upper"]])

    print(json.dumps({"triggers": result["triggers"]}, indent=2))


if __name__ == "__main__":
    main()
