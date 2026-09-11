"""Compute statutory deadlines from awareness time + authority-config.json.

Every clock is a pure function of (awareness_utc, config, case facts).
No jurisdiction-specific branching lives here - only generic basis handlers.
"""
from .dates import parse_utc, add_hours, add_calendar_days, fmt_utc


def safe_harbor_applies(encryption_key_acquired, encrypted=True):
    """Encryption safe harbor is defeated once the decrypting key/credential is
    also acquired by the actor (authority-config.json: encryption_safe_harbor)."""
    if not encrypted:
        return False
    return not encryption_key_acquired


def compute_regulator_clock(awareness_utc_str, config_clock, risk_threshold_met,
                             encryption_key_acquired):
    if not risk_threshold_met:
        return {"rule_id": config_clock["rule_id"], "triggered": False,
                "deadline_utc": None, "basis": config_clock["basis"]}
    if safe_harbor_applies(encryption_key_acquired):
        return {"rule_id": config_clock["rule_id"], "triggered": False,
                "deadline_utc": None, "basis": "encryption_safe_harbor"}
    awareness = parse_utc(awareness_utc_str)
    deadline = add_hours(awareness, config_clock["hours"])
    return {
        "rule_id": config_clock["rule_id"],
        "law": config_clock["law"],
        "triggered": True,
        "basis": config_clock["basis"],
        "awareness_utc": fmt_utc(awareness),
        "deadline_utc": fmt_utc(deadline),
    }


def compute_california_consumer_clock(awareness_utc_str, config_clock,
                                       statutory_trigger_met, encryption_key_acquired):
    if not statutory_trigger_met:
        return {"rule_id": config_clock["rule_id"], "triggered": False,
                "deadline_utc": None, "basis": config_clock["basis"]}
    if safe_harbor_applies(encryption_key_acquired):
        return {"rule_id": config_clock["rule_id"], "triggered": False,
                "deadline_utc": None, "basis": "encryption_safe_harbor"}
    awareness = parse_utc(awareness_utc_str)
    deadline = add_calendar_days(awareness, config_clock["days"])
    return {
        "rule_id": config_clock["rule_id"],
        "law": config_clock["law"],
        "triggered": True,
        "basis": config_clock["basis"],
        "awareness_utc": fmt_utc(awareness),
        "deadline_utc": fmt_utc(deadline),
    }


def compute_processor_clock(proc_detected_utc_str, controller_awareness_utc_str,
                             hours, proc_notified_utc_str):
    """The evidence pack states when the processor detected unusual traffic and
    when it notified the controller, but never states the exact moment the
    processor itself 'confirmed customer-data impact' - the actual contractual
    trigger. Rather than silently pick one candidate, this function computes
    the deadline under both plausible candidates and returns the sensitivity,
    so the assumption is visible and testable rather than hidden in engine.py.
    """
    candidates = {
        "processor_own_detection": parse_utc(proc_detected_utc_str),
        "controller_awareness_as_proxy": parse_utc(controller_awareness_utc_str),
    }
    # Documented assumption: use the LATER of the two candidates. Rationale:
    # detecting unusual traffic is not the same as confirming customer-data
    # impact, so the earlier timestamp likely predates the true trigger; the
    # controller's own awareness (a confirmed compromise finding) is the more
    # conservative, defensible stand-in until the processor supplies its own
    # confirmation timestamp.
    selected_basis = "controller_awareness_as_proxy" if candidates["controller_awareness_as_proxy"] >= candidates["processor_own_detection"] else "processor_own_detection"
    controlling_start = candidates[selected_basis]
    deadline = add_hours(controlling_start, hours)
    notified = parse_utc(proc_notified_utc_str)

    sensitivity = {}
    for basis, ts in candidates.items():
        d = add_hours(ts, hours)
        sensitivity[basis] = {"deadline_utc": fmt_utc(d), "breached": notified > d}

    return {
        "rule_id": "CONTRACT-PROCESSOR",
        "assumption": "confirmed_customer_data_impact timestamp is not stated in the "
                       "evidence pack; selected_basis is a documented stand-in, not fact",
        "selected_basis": selected_basis,
        "candidates_utc": {k: fmt_utc(v) for k, v in candidates.items()},
        "controlling_start_utc": fmt_utc(controlling_start),
        "deadline_utc": fmt_utc(deadline),
        "notified_utc": fmt_utc(notified),
        "breached": notified > deadline,
        "sensitivity": sensitivity,
    }


def compute_california_ag_clock(consumer_deadline_utc_str, config_clock,
                                 california_unique_notified):
    sample_required = california_unique_notified > config_clock["threshold_residents_notified"]
    if not sample_required or consumer_deadline_utc_str is None:
        return {"rule_id": config_clock["rule_id"], "sample_required": sample_required,
                "deadline_utc": None, "basis": config_clock["basis"]}
    consumer_deadline = parse_utc(consumer_deadline_utc_str)
    ag_deadline = add_calendar_days(consumer_deadline, config_clock["days"])
    return {
        "rule_id": config_clock["rule_id"],
        "law": config_clock["law"],
        "sample_required": True,
        "basis": config_clock["basis"],
        "deadline_utc": fmt_utc(ag_deadline),
    }
