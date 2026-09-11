"""Deterministic UTC/WAT date helpers. No hidden local-clock or system-timezone use."""
from datetime import datetime, timedelta, timezone

WAT = timezone(timedelta(hours=1))


def parse_utc(iso_str):
    """Parse an ISO-8601 UTC timestamp ending in 'Z' into an aware datetime."""
    if iso_str.endswith("Z"):
        iso_str = iso_str[:-1] + "+00:00"
    dt = datetime.fromisoformat(iso_str)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def to_wat(dt_utc):
    return dt_utc.astimezone(WAT)


def fmt_utc(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def fmt_wat(dt):
    return dt.astimezone(WAT).strftime("%Y-%m-%dT%H:%M:%S+01:00")


def add_hours(dt_utc, hours):
    return dt_utc + timedelta(hours=hours)


def add_calendar_days(dt_utc, days):
    return dt_utc + timedelta(days=days)
