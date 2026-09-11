# Regulator Notification - EU Supervisory Authority

**Rule ID:** GDPR-A33 | **Law:** GDPR Article 33 | **Deadline:** 2026-07-16T07:35:00Z
(2026-07-16 08:35 WAT)

**Controller:** Meridian Care Ltd (Nigeria) | **EU representative:** Meridian Care Ireland Ltd
**Contact:** dpo@example.invalid

## Nature of the breach
On 13 July 2026 at 07:35 UTC, Meridian Care's SOC confirmed unauthorized access
to the patient-support database and exfiltration of one encrypted export. The
actor also obtained the application service credential able to decrypt fields
during normal operation, so the export cannot be treated as protected by
encryption.

## Categories and approximate number of data subjects
Confirmed affected EU data subjects: **620** (source: data-inventory.csv,
overlap group EU-A, rows DI-001/DI-002, deduplicated).

A further **85** EU data subjects (overlap group EU-B, row DI-003) are
**uncertain** pending backup-index reconciliation and are reported as a
separate range (620-705), not folded into the confirmed count.

## Categories of personal data
Account email, mobile number, support case text, and for a subset, diagnosis
category. Password field is an Argon2id hash. No payment-card numbers or full
government identifiers are present in this dataset.

## Likely consequences
Risk of phishing, account-takeover, and unwanted disclosure of support-case
content. **214** of the 620 confirmed EU data subjects (rule ID GDPR-A34) have
a diagnosis category and are assessed as higher risk; this does not mean the
remaining 406 are risk-free, only that evidence supporting a high-risk
determination is stronger for that subset.

## Measures taken or proposed
Containment completed 2026-07-13T13:20:00Z. Compromised service credential
being rotated. Forensic reconciliation of the EU-B backup index is in
progress; this notice will be supplemented once that reconciliation
concludes, per the "phase information rather than delay" instruction.

## Contact point
Data Protection Officer, dpo@example.invalid.

---
*Every figure in this notice traces to breach_engine output (rule ID
GDPR-A33) and data-inventory.csv row IDs cited above. Do not edit these
figures by hand; regenerate from the engine if inputs change.*
