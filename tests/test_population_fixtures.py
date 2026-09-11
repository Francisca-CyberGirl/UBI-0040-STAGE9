"""Closes the 'population dedup logic has no published fixture' gap.
Auto-generates one test per fixture in fixtures/population-fixtures.json -
no case IDs are hardcoded here, so adding a fixture needs no source edit."""
import json
import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "breach-engine"))

from breach_engine.population import calculate_population

HERE = os.path.dirname(__file__)
FIXTURES = json.load(open(os.path.join(HERE, "fixtures", "population-fixtures.json")))


class PopulationFixtureTests(unittest.TestCase):
    pass


def make_test(fixture):
    def test(self):
        result, ledger = calculate_population(fixture["rows"], in_scope_jurisdictions=set(fixture["in_scope"]))
        expected = fixture["expected"]

        if not expected:
            self.assertEqual(
                {j: d for j, d in result.items() if d["confirmed"] or d["upper"]}, {},
                f"{fixture['case_id']}: expected no contribution to any jurisdiction, got {result}",
            )
            return

        for jurisdiction, exp in expected.items():
            self.assertIn(jurisdiction, result, f"{fixture['case_id']}: missing jurisdiction {jurisdiction}")
            got = result[jurisdiction]
            for key in ("confirmed", "lower", "upper", "high_risk_confirmed", "high_risk_upper"):
                self.assertEqual(
                    got[key], exp[key],
                    f"{fixture['case_id']} [{jurisdiction}.{key}]: expected {exp[key]}, got {got[key]}",
                )
    return test


for fx in FIXTURES["fixtures"]:
    setattr(PopulationFixtureTests, f"test_{fx['case_id']}_{fx['description'][:30].replace(' ', '_')}", make_test(fx))


if __name__ == "__main__":
    unittest.main(verbosity=2)
