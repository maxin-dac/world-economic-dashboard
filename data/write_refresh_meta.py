"""Write data/refresh_meta.json - the freshness metadata consumed by the app.

Run by .github/workflows/update-data.yml right after the dataset fetch, so the
dashboard pages (refresh badge on every page + pipeline panel on the Data page)
can display when the data was last refreshed and when the next run is due.

The workflow commits this file together with the refreshed CSV. Env vars set by
GitHub Actions (GITHUB_SHA, GITHUB_RUN_ID, GITHUB_REPOSITORY, GITHUB_SERVER_URL)
are used to build deep links; locally the file degrades gracefully.
"""
import datetime as dt
import json
import os
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.refresh import next_first_monday_utc  # noqa: E402

CSV_PATH = Path(__file__).resolve().parent / "world_economic.csv"
OUT_PATH = Path(__file__).resolve().parent / "refresh_meta.json"
META_COLS = {"iso3", "country", "region", "income_group", "capital",
             "latitude", "longitude", "year"}


def main() -> None:
    if not CSV_PATH.exists():
        raise SystemExit(f"Dataset not found at {CSV_PATH} - run fetch_data.py first.")

    df = pd.read_csv(CSV_PATH)
    num_cols = [c for c in df.columns if c not in META_COLS]
    null_pct = float(df[num_cols].isna().mean().mean() * 100) if num_cols else 0.0

    now = dt.datetime.now(dt.timezone.utc)
    sha = os.environ.get("GITHUB_SHA", "")
    run_id = os.environ.get("GITHUB_RUN_ID", "")
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    server = os.environ.get("GITHUB_SERVER_URL", "https://github.com")

    run_url = f"{server}/{repo}/actions/runs/{run_id}" if (repo and run_id) else None
    repo_url = f"{server}/{repo}" if repo else None

    meta = {
        "schema_version": 1,
        "refreshed_at_utc": now.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "github-actions" if run_url else "local",
        "schedule": {
            "cron": "0 6 * * 1",
            "gate": "first Monday of the month (day <= 7)",
            "human_en": "first Monday of the month, 06:00 UTC",
            "human_fr": "premier lundi du mois, 06 h UTC",
        },
        "next_scheduled_utc": next_first_monday_utc(now).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "dataset": {
            "rows": int(len(df)),
            "countries": int(df["country"].nunique()),
            "indicators": len(num_cols),
            "latest_year": int(df["year"].max()),
            "null_rate_pct": round(null_pct, 1),
        },
        "pipeline": {
            "tests": "pass",
            "steps": ["tests", "fetch_worldbank_owid", "changelog_entry",
                      "powerbi_star_schema", "refresh_meta"],
        },
        "git": {
            "commit": sha[:10] if sha else None,
            "branch": os.environ.get("GITHUB_REF_NAME", None),
        },
        "links": {
            "run_url": run_url,
            "repo_url": repo_url,
        },
    }

    OUT_PATH.write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Refresh metadata written to {OUT_PATH}")
    print(json.dumps(meta, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
