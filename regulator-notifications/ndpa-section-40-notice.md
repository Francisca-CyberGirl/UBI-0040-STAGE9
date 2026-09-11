# Regulator Notification - Nigeria Data Protection Commission

**Rule ID:** NDPA-S40 | **Law:** Nigeria Data Protection Act 2023, section 40
**Deadline:** 2026-07-16T07:35:00Z (2026-07-16 08:35 WAT)

**Controller:** Meridian Care Ltd | **Contact:** dpo@example.invalid

## Nature of the breach
Same controlling awareness event as the EU notice: unauthorized access and
exfiltration confirmed 2026-07-13T07:35:00Z (SOC review of a prior, unreviewed
EDR alert dated 2026-07-11T18:40:00Z, which is not used as the awareness time
since it did not identify personal data or confirmed access).

## Categories and approximate number of data subjects
Confirmed affected Nigeria data subjects: **1,280** (data-inventory.csv,
overlap group NG-A, rows DI-004/DI-005, deduplicated).

A further **140** Nigeria data subjects (overlap group NG-B, row DI-006) are
**uncertain** pending the same backup-index reconciliation noted in the EU
notice, reported as a range (1,280-1,420).

## Categories of personal data
Account email, mobile number, support case text, diagnosis category, and an
identifier suffix for the NG-A and NG-B datasets. Password field is an
Argon2id hash.

## Likely risk to rights and freedoms
**506** of the 1,280 confirmed Nigeria data subjects (rule ID
NDPA-S40-SUBJECT) have both a diagnosis category and an identifier suffix
present, the basis used for the high-risk subject-communication duty.

## Measures taken or proposed
Containment completed 2026-07-13T13:20:00Z (14:20 WAT). Credential rotation
in progress. NG-B reconciliation pending; this notice will be updated rather
than delayed for it.

## Contact point
Data Protection Officer, dpo@example.invalid.

---
*Figures trace to breach_engine output (rule ID NDPA-S40) and the
data-inventory.csv row IDs cited above.*
