# Subject and Consumer Notice

This notice has three variants below, one per jurisdiction. Each traces to
its own rule ID, population figure, and deadline. Do not merge them into one
generic notice; the triggering law and the population scoped are different in
each case.

---

## EU data subjects (GDPR Article 34)
**Rule ID:** GDPR-A34 | **Scope:** high-risk subset only, **214** of the 620
confirmed EU data subjects (data-inventory.csv row DI-001, high_risk_subset
field) | **Timing:** without undue delay; coordinated with the GDPR-A33
regulator notice, not delayed to wait for it.

> Meridian Care is writing to let you know that on 13 July 2026 we confirmed
> unauthorized access to our patient-support system, and that your diagnosis
> category on file was included in the affected data. We have contained the
> incident and rotated the credential used to access it. We recommend you
> watch for phishing attempts referencing your support case and contact
> dpo@example.invalid with any questions. We are still reconciling one backup
> index and will follow up if that changes what we know about your data.

---

## Nigeria data subjects (NDPA section 40 / NDPC guidance)
**Rule ID:** NDPA-S40-SUBJECT | **Scope:** high-risk subset only, **506** of
the 1,280 confirmed Nigeria data subjects (row DI-004, both diagnosis category
and identifier suffix present) | **Timing:** without undue delay.

> Meridian Care is writing to inform you of a confirmed unauthorized access
> incident on 13 July 2026 involving support records that include your
> diagnosis category and identifier information. We have contained the
> incident. Please watch for phishing attempts and contact
> dpo@example.invalid with questions. Some archived records are still being
> reconciled and this notice will be updated if that changes.

---

## California residents (California Civil Code section 1798.82)
**Rule ID:** CA-1798.82 | **Scope:** **542** confirmed California residents
(rows DI-007/DI-008; row DI-009's 44 people are excluded, network evidence
disproves exfiltration for that archived dataset) | **Deadline:**
2026-08-12T07:35:00Z. Not a 72-hour rule; do not label it one.

> Meridian Care is writing to notify you, as required by California law, that
> on 13 July 2026 we confirmed unauthorized access to a database containing
> your account email and password hash, and in some cases medical
> information related to your support case. We recommend you change your
> password and monitor your accounts for unusual activity. We have contained
> the incident and rotated the affected credential. Contact
> dpo@example.invalid with questions. No law-enforcement delay applies to
> this notice.

---
*Every population figure above traces to breach_engine output and the cited
data-inventory.csv row IDs. Regenerate this file's figures from the engine if
inputs change; do not hand-edit the numbers.*
