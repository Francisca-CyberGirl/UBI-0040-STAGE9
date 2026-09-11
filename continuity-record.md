# Continuity Record

## 1. Previous-stage commit and exact component reused

Stage 8 ("Hardening Compiler and Quantified Risk," evidence marker
UBI-A8-F096E78918B7, GitHub `Francisca-CyberGirl/UBI-stage8-grc`) is the
immediate prior GRC-track stage.


Stage 8's exact frozen commit hash is:
`4c351b8801df56a8a9e437dc8548107e4e5a5503`.

No executable code is reused. What carries forward, per Stage 8's own
`continuity-record.md` section 5 ("Component, schema, evidence, or decision
record handed to Stage 9"):
- The **evidence-index.csv schema** (claim_id, report_section, claim,
  artifact_path, exact_locator, collection_time_utc, sha256, proves,
  does_not_prove, confidence, alternative_considered, disposition) -
  unchanged since Stage 7 introduced it, and this Stage 9 submission's
  `evidence-index.csv` uses the identical column set.
- The **decision-discipline standard** ("name the rejected alternative,
  don't hide it"), applied in Stage 8's `decision-log.md` and continued here
  in `evidence-index.csv`'s `alternative_considered` column (e.g. this
  submission's C-001 through C-005 each name and reject a specific
  alternative).
- Stage 8 also handed forward a **risk-register.csv** (12 findings: 3
  funded, 1 false-positive, 8 deferred) as "the residual-risk state Stage 9
  needs as its starting inventory of known, accepted, and deferred risk."
  The breach-governance engine does not ingest the Stage 8 risk register. It
is treated as out of scope for this brief because Stage 9 addresses breach
notification governance rather than vulnerability treatment decisions. The
EDR-alert-queued-but-not-reviewed gap is carried forward as a new control-gap
recommendation in this stage's `30-60-90-roadmap.csv` rather than modifying
the historical Stage 8 risk register.

## 2. Interface consumed and any backward-compatible extension

No literal interface from Stage 8 is consumed - Stage 8's risk-optimizer and
control-compiler model a different problem (funding decisions, host
hardening) than breach-notification law. This mirrors Stage 5-to-6's own
continuity record, which stated the same thing plainly rather than forcing a
false integration: "No field names, no status vocabulary, and no
Python/Rego source is shared."

What is extended, matching the pattern Stage 6 and Stage 7 both used: a
**typed, config-driven decision model** (Stage 6: `CHECK_REGISTRY` /
`CONDITION_TEMPLATES`; Stage 7: `severity-rules.yaml`; this stage:
`rules/authority-config.json`, where jurisdiction clocks, thresholds, and
the encryption safe-harbor rule are data, not hard-coded branches).

## 3. Evidence that prior raw-to-result provenance remains intact

Not directly checkable across stages - Stage 8's vulnerability-scan/host
data and this stage's breach evidence pack are unrelated raw artifacts, the
same situation Stage 6 described for Stage 5. Provenance *within* this
stage is maintained the way every prior stage maintained its own:
`manifest.sha256` ties every submitted file to one hash generated after the
final edit, and `evidence-index.csv` gives each material claim an exact
locator rather than a paraphrase.

## 4. Migration record for every incompatible change

None performed, because nothing executable was carried over to migrate -
same reasoning as section 1. The incompatible change is the domain itself
(funding/hardening decisions to breach-notification law), not a redesign of
shared logic.

## 5. Component, schema, evidence, or decision record handed off

This is the final stage (Project 5 of 5) - there is no Stage 10. What this
submission hands to the board/operational response, closing the portfolio
loop described in the Advanced Portfolio Continuity Contract ("the typed
control and evidence model flows through vendor assurance, audit, technical
treatment, and breach governance"):

- `rules/authority-config.json` - jurisdiction clocks and the encryption
  safe-harbor rule as data, continuing the config-driven pattern from
  Stage 6/7/8.
- `work-items.json`, `deadline-ledger.csv` - the traceable obligation
  register, playing the same operational role Stage 8's `risk-register.csv`
  played for treatment decisions.
- `evidence-index.csv` - same schema used across Stages 7, 8, and 9
  unchanged.
- One open item surfaced by this stage that belongs in the wider GRC record:
  the EDR alert queued on 11 July 2026 but not reviewed for two days is a
  control gap (see `30-60-90-roadmap.csv`, 90-day items) in the same family
  Stage 8's risk register tracked. It should be logged as a new control-gap
  finding in the wider GRC risk record rather than altering the historical
  Stage 8 register.
