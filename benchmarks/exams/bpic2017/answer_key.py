"""Compute the BPIC 2017 answer key from our own Parquet copy of the logs.

    uv run python benchmarks/exams/bpic2017/answer_key.py <data/interim/bpic2017>

Each key number is computed here, never copied from a report. Where a business term can be
read in more than one defensible way, every accepted reading is listed under "accept".
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent


def main(interim: Path) -> None:
    app = pd.read_parquet(next((interim / "bpi-challenge-2017-application-log").glob("*.parquet")))
    offer = pd.read_parquet(next((interim / "bpi-challenge-2017-offer-log").glob("*.parquet")))
    case = "case:concept:name"
    cases = pd.Index(app[case].unique())

    span = app.groupby(case)["time:timestamp"].agg(["min", "max"])
    days = (span["max"] - span["min"]).dt.total_seconds() / 86400

    accepted_cases = set(app.loc[app["concept:name"] == "O_Accepted", case])
    pending_cases = set(app.loc[app["concept:name"] == "A_Pending", case])
    assert accepted_cases == pending_cases, "O_Accepted and A_Pending should mark the same applications"
    accepted = pd.Series(cases.isin(list(accepted_cases)), index=cases)

    # Completion requests: A_Incomplete, one row per occurrence.
    incomplete = (app[app["concept:name"] == "A_Incomplete"].groupby(case).size()
                  .reindex(cases, fill_value=0))
    # The other defensible reading: the work item "W_Call incomplete files" was scheduled.
    call = set(app.loc[(app["concept:name"] == "W_Call incomplete files"), case])
    has_req = incomplete > 0

    offers_per_app = offer.groupby("case:ApplicationID")["case:concept:name"].nunique().reindex(cases, fill_value=0)
    single, multi = offers_per_app == 1, offers_per_app >= 2

    by_requests = {}
    for label, mask in (("0", incomplete == 0), ("1", incomplete == 1), ("2", incomplete == 2),
                        ("3", incomplete == 3), ("4+", incomplete >= 4)):
        by_requests[label] = {"applications": int(mask.sum()), "accepted_share": round(float(accepted[mask].mean()), 4)}
    by_offers = {}
    for label, mask in (("0", offers_per_app == 0), ("1", single), ("2", offers_per_app == 2), ("3+", offers_per_app >= 3)):
        by_offers[label] = {"applications": int(mask.sum()),
                            "accepted_share": round(float(accepted[mask].mean()), 4) if mask.any() else None}

    key = {
        "n_applications": {"value": int(len(cases)), "tolerance": 0},
        "n_offers": {"value": int(offer["case:concept:name"].nunique()), "tolerance": 0},
        "q1_median_application_duration_days": {"value": round(float(days.median()), 2), "tolerance": 0.5},
        "q1_mean_application_duration_days": {"value": round(float(days.mean()), 2), "tolerance": 0.5},
        "q2_n_applications_with_completion_request": {
            "value": int(has_req.sum()), "tolerance": 0,
            "accept": sorted({int(has_req.sum()), len(call)}),
        },
        "q2_acceptance_rate_no_completion_request": {"value": round(float(accepted[~has_req].mean()), 4), "tolerance": 0.01},
        "q2_acceptance_rate_with_completion_request": {"value": round(float(accepted[has_req].mean()), 4), "tolerance": 0.01},
        "q2_hypothesis_supported": {"value": "no", "accept": ["no"]},
        "q3_n_applications_with_multiple_offers": {"value": int(multi.sum()), "tolerance": 0},
        "q3_share_applications_with_multiple_offers": {"value": round(float(multi.mean()), 4), "tolerance": 0.01},
        "q3_acceptance_rate_single_offer": {"value": round(float(accepted[single].mean()), 4), "tolerance": 0.01},
        "q3_acceptance_rate_multiple_offers": {"value": round(float(accepted[multi].mean()), 4), "tolerance": 0.01},
    }
    context = {
        "events": int(len(app)),
        "accepted_applications": int(accepted.sum()),
        "accepted_share_overall": round(float(accepted.mean()), 4),
        "acceptance_by_completion_requests": by_requests,
        "applications_with_call_incomplete_files_item": len(call),
        "acceptance_by_number_of_offers": by_offers,
    }
    out = {"exam": "bpic2017", "key": key, "context": context}
    (HERE / "answer_key.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
