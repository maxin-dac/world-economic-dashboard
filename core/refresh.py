"""Dataset metadata loader (kept for tests and offline tooling).

Historically this module also rendered a "data freshness" badge and a monthly
pipeline panel in the UI; those technical elements were removed from the app:
a general audience does not need GitHub Actions details. The workflow itself
(update-data.yml, first Monday of each month 06:00 UTC) still refreshes
`data/refresh_meta.json`; refresh_info() simply reads it when tools ask for it.

Local development fallback: when refresh_meta.json is absent (workflow has not
run yet), the metadata is derived from the local CSV so callers stay honest.
"""
import datetime as dt
import json
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
META_PATH = DATA_DIR / "refresh_meta.json"
CSV_PATH = DATA_DIR / "world_economic.csv"
WORKFLOW_PATH = ".github/workflows/update-data.yml"
DEFAULT_REPO_URL = "https://github.com/maxin-dac"

SCHEDULE_HUMAN = {
    "en": "first Monday of the month, 06:00 UTC",
    "fr": "premier lundi du mois, 06 h UTC",
}


def next_first_monday_utc(now: dt.datetime | None = None) -> dt.datetime:
    """Next effective run of update-data.yml (first Monday of a month, 06:00 UTC).

    The cron fires weekly on Mondays but the workflow's gate only lets it run
    during the first 7 days of the month, so the effective schedule is the
    first Monday at 06:00 UTC. If that instant is in the future (relative to
    `now`), it is the next run; otherwise the next month's first Monday.
    """
    now = now or dt.datetime.now(dt.timezone.utc)
    now = now.astimezone(dt.timezone.utc)

    def first_monday_of(year: int, month: int) -> dt.datetime:
        d = dt.date(year, month, 1)
        offset = (7 - d.weekday()) % 7  # Monday == 0
        return dt.datetime(year, month, 1 + offset, 6, 0, tzinfo=dt.timezone.utc)

    candidate = first_monday_of(now.year, now.month)
    if now >= candidate:
        month = now.month + 1
        year = now.year
        if month > 12:
            month, year = 1, year + 1
        candidate = first_monday_of(year, month)
    return candidate


@st.cache_data(show_spinner=False)
def _load_dataset_stats() -> dict:
    if CSV_PATH.exists():
        df = pd.read_csv(CSV_PATH, usecols=lambda c: c in ("country", "year"))
        meta_cols = 8  # iso3, country, region, income_group, capital, lat, lon, year
        n_cols = len(pd.read_csv(CSV_PATH, nrows=0).columns)
        return {
            "countries": int(df["country"].nunique()),
            "latest_year": int(df["year"].max()),
            "indicators": max(n_cols - meta_cols, 0),
            "rows": int(len(df)),
        }
    return {"countries": None, "latest_year": None, "indicators": None, "rows": None}


@st.cache_data(show_spinner=False)
def refresh_info() -> dict:
    """Normalized refresh metadata, always safe to call (never raises)."""
    meta = {}
    if META_PATH.exists():
        try:
            meta = json.loads(META_PATH.read_text(encoding="utf-8"))
        except Exception:
            meta = {}

    source = meta.get("source", "github-actions" if meta else "local")

    def _parse_ts(value) -> dt.datetime | None:
        if not value:
            return None
        try:
            ts = str(value).replace("Z", "+00:00")
            return dt.datetime.fromisoformat(ts).astimezone(dt.timezone.utc)
        except Exception:
            return None

    last = _parse_ts(meta.get("refreshed_at_utc"))
    if last is None and CSV_PATH.exists():
        last = dt.datetime.fromtimestamp(CSV_PATH.stat().st_mtime, dt.timezone.utc)

    nxt = _parse_ts(meta.get("next_scheduled_utc")) or next_first_monday_utc()
    stats = meta.get("dataset") or _load_dataset_stats()

    git = meta.get("git") or {}
    links = meta.get("links") or {}

    return {
        "source": source,                              # "github-actions" | "local"
        "last_refresh": last,
        "next_refresh": nxt,
        "schedule_human": SCHEDULE_HUMAN,
        "latest_year": stats.get("latest_year"),
        "n_countries": stats.get("countries"),
        "n_indicators": stats.get("indicators"),
        "commit": git.get("commit"),
        "branch": git.get("branch"),
        "run_url": links.get("run_url"),
        "repo_url": links.get("repo_url", DEFAULT_REPO_URL),
        "workflow_url": ((links.get("repo_url") or DEFAULT_REPO_URL).rstrip("/") + "/blob/main/" + WORKFLOW_PATH),
    }
