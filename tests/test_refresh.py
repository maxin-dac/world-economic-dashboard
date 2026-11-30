"""Tests for the GitHub Actions refresh bridge (core/refresh.py)."""
import datetime as dt

from core.refresh import next_first_monday_utc, refresh_info


def test_next_first_monday_is_monday_and_future():
    now = dt.datetime(2026, 11, 30, 12, 0, tzinfo=dt.timezone.utc)  # a Monday
    nxt = next_first_monday_utc(now)
    assert nxt.weekday() == 0                       # Monday
    assert nxt.hour == 6 and nxt.minute == 0        # 06:00 UTC
    assert nxt > now                                # strictly in the future
    assert nxt.day <= 7                             # first Monday gate


def test_next_first_monday_rolls_to_next_month():
    # Dec 10 -> first Monday of December (Dec 7) is past -> next is January
    now = dt.datetime(2026, 12, 10, tzinfo=dt.timezone.utc)
    nxt = next_first_monday_utc(now)
    assert nxt.year == 2027 and nxt.month == 1

    # Nov 3 (before the 06:00 run? no - after) -> next is December
    now2 = dt.datetime(2026, 11, 3, 7, 0, tzinfo=dt.timezone.utc)
    nxt2 = next_first_monday_utc(now2)
    assert nxt2.year == 2026 and nxt2.month == 12


def test_next_first_monday_same_day_before_run_time():
    # If today IS the first Monday and it is not yet 06:00, today is the run.
    now = dt.datetime(2026, 12, 7, 2, 0, tzinfo=dt.timezone.utc)  # first Monday of Dec 2026
    nxt = next_first_monday_utc(now)
    assert nxt.date() == now.date()


def test_refresh_info_has_required_fields():
    info = refresh_info()
    for key in ("source", "last_refresh", "next_refresh", "latest_year",
                "n_countries", "run_url", "workflow_url", "schedule_human"):
        assert key in info
    assert info["schedule_human"]["en"] and info["schedule_human"]["fr"]
    assert info["next_refresh"] > info["last_refresh"]
