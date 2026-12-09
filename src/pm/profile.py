"""Normalise downloaded event logs to Parquet and profile them.

For every XES / XES.GZ file under data/raw/ this writes:
  data/interim/<same relative path>.parquet   (pm4py column names: case:concept:name, concept:name, time:timestamp, ...)
and appends a profile row to catalog/profiles.json: cases, events, activities, variants, period, attributes.

CSV logs (e.g. BPIC 2016) are profiled by columns and row count only, because their case notion is a modelling choice.

Usage:
  uv run pm-profile                  # all logs, skip ones already converted
  uv run pm-profile --force --years 2017
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
INTERIM = ROOT / "data" / "interim"
PROFILES = ROOT / "catalog" / "profiles.json"

CASE, ACT, TS = "case:concept:name", "concept:name", "time:timestamp"


def read_xes(path: Path) -> pd.DataFrame:
    import pm4py

    return pm4py.read_xes(str(path))


def profile_eventlog(df: pd.DataFrame) -> dict:
    df = df.sort_values([CASE, TS], kind="stable")
    variants = df.groupby(CASE, sort=False)[ACT].agg(tuple)
    vc = variants.value_counts()
    case_len = df.groupby(CASE, sort=False).size()
    dur = df.groupby(CASE, sort=False)[TS].agg(lambda s: (s.max() - s.min()).total_seconds() / 86400)
    top10 = vc.head(10).sum() / len(variants)
    case_attrs = sorted(c for c in df.columns if c.startswith("case:") and c != CASE)
    event_attrs = sorted(c for c in df.columns if not c.startswith("case:") and c not in (ACT, TS))
    return {
        "cases": int(df[CASE].nunique()),
        "events": int(len(df)),
        "activities": int(df[ACT].nunique()),
        "variants": int(len(vc)),
        "top10_variant_coverage": round(float(top10), 4),
        "events_per_case_median": float(case_len.median()),
        "events_per_case_max": int(case_len.max()),
        "throughput_days_median": round(float(dur.median()), 3),
        "throughput_days_p90": round(float(dur.quantile(0.9)), 3),
        "period_start": str(df[TS].min()),
        "period_end": str(df[TS].max()),
        "case_attributes": case_attrs,
        "event_attributes": event_attrs,
        "top_activities": df[ACT].value_counts().head(15).to_dict(),
    }


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--years", type=int, nargs="*")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args(argv)

    profiles = {p["path"]: p for p in json.loads(PROFILES.read_text())} if PROFILES.exists() else {}
    files = sorted(p for p in RAW.rglob("*") if p.is_file() and p.name.lower().endswith((".xes", ".xes.gz", ".csv")))
    if args.years:
        files = [p for p in files if any(f"bpic{y}" in p.parts for y in args.years)]

    for path in files:
        rel = str(path.relative_to(ROOT))
        out = INTERIM / path.relative_to(RAW)
        out = out.with_name(out.name + ".parquet")
        if rel in profiles and out.exists() and not args.force:
            print(f"[=] {rel}")
            continue
        t0 = time.time()
        try:
            if path.name.lower().endswith(".csv"):
                df = pd.read_csv(path, sep=None, engine="python", nrows=200_000, encoding_errors="replace")
                rows = sum(1 for _ in path.open("rb")) - 1
                prof = {"kind": "csv", "rows": rows, "columns": list(df.columns), "sample": df.head(3).astype(str).to_dict("records")}
            else:
                df = read_xes(path)
                prof = {"kind": "xes", **profile_eventlog(df)}
                out.parent.mkdir(parents=True, exist_ok=True)
                for col in df.columns[df.dtypes == object]:
                    kinds = df[col].dropna().map(type).unique()
                    if len(kinds) > 1:  # XES attributes can mix types across traces; store as text
                        df[col] = df[col].map(lambda v: None if pd.isna(v) else str(v))
                df.to_parquet(out, index=False)
                prof["parquet"] = str(out.relative_to(ROOT))
        except Exception as e:  # noqa: BLE001
            print(f"[!] {rel}: {type(e).__name__}: {e}", flush=True)
            continue
        year = next((int(p[4:]) for p in path.parts if p.startswith("bpic") and p[4:].isdigit()), None)
        profiles[rel] = {"path": rel, "year": year, "log": path.name, "seconds": round(time.time() - t0, 1), **prof}
        summary = f"{prof.get('cases', prof.get('rows'))} cases/rows, {prof.get('events', '-')} events"
        print(f"[+] {rel}: {summary} ({profiles[rel]['seconds']} s)", flush=True)
        PROFILES.write_text(json.dumps(sorted(profiles.values(), key=lambda p: p["path"]), indent=2, default=str) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
