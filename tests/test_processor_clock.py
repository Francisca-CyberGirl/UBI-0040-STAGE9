"""Closes the 'processor-clock assumption is untested' gap: proves the
sensitivity analysis is correct under both candidate bases, not just the
selected one."""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "breach-engine"))

from breach_engine.deadlines import compute_processor_clock


def test_selected_basis_is_the_later_candidate():
    out = compute_processor_clock(
        proc_detected_utc_str="2026-07-12T23:50:00Z",
        controller_awareness_utc_str="2026-07-13T07:35:00Z",
        hours=24,
        proc_notified_utc_str="2026-07-13T09:15:00Z",
    )
    assert out["selected_basis"] == "controller_awareness_as_proxy"
    assert out["deadline_utc"] == "2026-07-14T07:35:00Z"
    assert out["breached"] is False


def test_sensitivity_reports_both_candidates_independently():
    out = compute_processor_clock(
        proc_detected_utc_str="2026-07-12T23:50:00Z",
        controller_awareness_utc_str="2026-07-13T07:35:00Z",
        hours=24,
        proc_notified_utc_str="2026-07-13T09:15:00Z",
    )
    assert out["sensitivity"]["processor_own_detection"]["deadline_utc"] == "2026-07-13T23:50:00Z"
    assert out["sensitivity"]["controller_awareness_as_proxy"]["deadline_utc"] == "2026-07-14T07:35:00Z"
    # Notified 09:15 Jul 13 is AFTER the earlier candidate's deadline (23:50 Jul 12 + 24h = 23:50 Jul 13)
    # -> not breached even under that basis in this case, both must agree here
    assert out["sensitivity"]["processor_own_detection"]["breached"] is False


def test_notification_after_both_deadlines_is_breached_under_both_bases():
    out = compute_processor_clock(
        proc_detected_utc_str="2026-07-12T23:50:00Z",
        controller_awareness_utc_str="2026-07-13T07:35:00Z",
        hours=24,
        proc_notified_utc_str="2026-07-15T00:00:00Z",
    )
    assert out["breached"] is True
    assert out["sensitivity"]["processor_own_detection"]["breached"] is True
    assert out["sensitivity"]["controller_awareness_as_proxy"]["breached"] is True


def test_assumption_is_always_disclosed():
    out = compute_processor_clock(
        "2026-07-12T23:50:00Z", "2026-07-13T07:35:00Z", 24, "2026-07-13T09:15:00Z",
    )
    assert "not stated in the evidence pack" in out["assumption"]


if __name__ == "__main__":
    test_selected_basis_is_the_later_candidate()
    test_sensitivity_reports_both_candidates_independently()
    test_notification_after_both_deadlines_is_breached_under_both_bases()
    test_assumption_is_always_disclosed()
    print("Processor clock sensitivity tests: PASS")
