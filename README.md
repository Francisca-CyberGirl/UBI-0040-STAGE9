# Meridian Care Breach Governance Engine - Submission Root

**Candidate:** Francisca Umejesi | **Intern ID:** UBI-2026-0040  
**Evidence marker:** UBI-A9-D815175F7553 | **Variant:** D2 / UBI-2026-0040

This submission applies the assigned D2 private overlay to the shared Stage 9
base artifact. The D2 overlay controls the real-case analysis where it differs
from the shared base, including the controlling awareness time of
2026-07-13T07:05:00Z and 542 confirmed California subjects. Published V1-V6
fixtures remain unchanged.

## Tool and OS versions used to build this

- Python: 3.13.5
- pytest: 9.1.1
- OS: Parrot Security 7.0.13

## Exact reproduction order

1. `python3 -m venv .venv && source .venv/bin/activate`
2. `pip install pytest reportlab`
3. `python3 -m pytest tests/ -q` — expect 36 passed:
   - 6 published V1-V6 deadline fixtures (`test_deadlines_fixtures.py`)
   - 5 negative/malformed/safe-harbor tests (`test_engine_negative.py`)
   - 8 population dedup fixtures, P1-P8 (`test_population_fixtures.py`)
   - 4 processor-clock sensitivity tests (`test_processor_clock.py`)
   - 5 Art 34 / NDPA subject-notice trigger tests (`test_subject_notice_trigger.py`)
   - 4 end-to-end orchestration tests (`test_engine_end_to_end.py`)
   - 4 malformed-config tests (`test_malformed_config.py`)
   - 5 notice/output consistency checks (`test_notice_consistency.py`)
4. `python3 run_engine.py input/incident-facts.json input/data-inventory.csv rules/authority-config.json`
   regenerates `work-items.json`, `population-calculation.csv`, and
   `deadline-ledger.csv` from the frozen inputs.
5. Compare regenerated files against the submitted versions. The engine is
   deterministic, so the generated outputs should be byte-identical.

## What each top-level item is

- `breach-engine/` — Python package implementing population deduplication,
  trigger logic, and deadline calculations
- `rules/authority-config.json` — jurisdiction clocks, thresholds, and the
  encryption safe-harbor rule
- `schemas/` — JSON Schemas for incident facts, data inventory rows, and work items
- `tests/` — published-fixture, negative, malformed, population, and consistency tests
- `variant-snapshots/` — V1-V6 fixture inputs, expected outputs, computed outputs,
  and match flags
- `input/` — frozen incident facts, data inventory, and published fixtures
- `regulator-notifications/`, `subject-notice.md` — notification outputs
- `board-memo.pdf`, `30-60-90-roadmap.csv` — governance outputs
- `deadline-ledger.csv`, `population-calculation.csv`, `work-items.json` —
  machine-generated outputs
- `evidence-index.csv` — claim-to-artifact traceability with collection times
  and SHA-256 hashes
- `assessment-manifest.json`, `integrity-attestation.md`,
  `continuity-record.md` — submission integrity, environment, assistance,
  and continuity records

## Known open items

- EU-B and NG-B backup-index reconciliation remains pending. These uncertain
  groups are carried only in upper-bound analysis and are excluded from the
  confirmed notification population.
- CloudHarbor's exact confirmed customer-data impact timestamp is not stated
  in the supplied evidence pack. The processor contract analysis therefore
  discloses both plausible candidate clock bases rather than hiding the
  assumption. Under either candidate, the processor notification was timely.

## D2 real-case summary

- Controlling awareness: 2026-07-13T07:05:00Z
- Confirmed EU subjects: 620
- Confirmed Nigeria subjects: 1,280
- Confirmed California subjects: 542
- California B archive: 44 subjects excluded based on evidence
- Full automated test suite: 36 passed

## Repository

Repository URL: https://github.com/Francisca-CyberGirl/UBI-0040-STAGE9
