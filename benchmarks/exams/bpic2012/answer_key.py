"""Compute the BPIC 2012 answer key from our own Parquet copy of the log.

    uv run python benchmarks/exams/bpic2012/answer_key.py <data/interim/bpic2012>

Each key number is computed here, never copied from a report. Where a business term can be
read in more than one defensible way, every accepted reading is listed under "accept".
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CASE, ACT, TIME, LIFE, RES = "case:concept:name", "concept:name", "time:timestamp", "lifecycle:transition", "org:resource"
MIN_HANDLED = 200


def main(interim: Path) -> None:
    log = pd.read_parquet(next((interim / "bpi-challenge-2012").glob("*.parquet")))
    log["row"] = np.arange(len(log))
    log = log.sort_values([CASE, TIME, "row"], kind="stable")
    cases = pd.Index(log[CASE].unique())

    def having(activity: str) -> set:
        return set(log.loc[log[ACT] == activity, CASE])

    activated, approved, registered = having("A_ACTIVATED"), having("A_APPROVED"), having("A_REGISTERED")
    assert activated == approved == registered, "the three approval states should mark the same applications"
    declined, cancelled = having("A_DECLINED"), having("A_CANCELLED")
    assert not (activated & declined) and not (activated & cancelled) and not (declined & cancelled)
    is_activated = pd.Series(cases.isin(list(activated)), index=cases)
    undecided = len(cases) - len(activated) - len(declined) - len(cancelled)

    span = log.groupby(CASE)[TIME].agg(["min", "max"])
    days = (span["max"] - span["min"]).dt.total_seconds() / 86400
    to_approval = (log[log[ACT] == "A_APPROVED"].groupby(CASE)[TIME].min() - span["min"]).dropna().dt.total_seconds() / 86400

    # Hands-on time: each START of a work item to the next COMPLETE of the same work item type in the application.
    work = log[log[ACT].str.startswith("W_") & log[LIFE].isin(["START", "COMPLETE"])].copy()
    grouped = work.groupby([CASE, ACT])
    work["next_life"], work["next_time"] = grouped[LIFE].shift(-1), grouped[TIME].shift(-1)
    pairs = work[(work[LIFE] == "START") & (work["next_life"] == "COMPLETE")]
    hands_on = (pairs["next_time"] - pairs[TIME]).dt.total_seconds() / 3600

    # Q2: resources by the share of the applications they handled that were activated.
    by_res = log[log[RES].notna()]
    handled = by_res.groupby(RES)[CASE].nunique()
    won = by_res[by_res[CASE].isin(list(activated))].groupby(RES)[CASE].nunique().reindex(handled.index, fill_value=0)
    table = pd.DataFrame({"handled": handled, "rate": won / handled})
    ranked = table[table["handled"] >= MIN_HANDLED].sort_values("rate", ascending=False)
    top = ranked.index[0]

    with_work = set(log.loc[log[ACT].str.startswith("W_"), CASE])
    declined_untouched = len(declined - with_work)
    paths = log.groupby(CASE)[ACT].agg(tuple)
    most_common = paths.value_counts()

    submitted = log[log[ACT] == "A_SUBMITTED"].set_index(CASE)[TIME]
    assert len(submitted) == len(cases)
    weekend_local = int((submitted.dt.tz_convert("Europe/Amsterdam").dt.day_of_week >= 5).sum())
    weekend_utc = int((submitted.dt.day_of_week >= 5).sum())

    offers = log[log[ACT] == "O_CREATED"].groupby(CASE).size().reindex(cases, fill_value=0)
    sent = log[log[ACT] == "O_SENT"].groupby(CASE)[TIME].min()
    back = log[log[ACT] == "O_SENT_BACK"].groupby(CASE)[TIME].min()
    sent_to_back = (back - sent.reindex(back.index)).dt.total_seconds() / 86400

    amount = log.groupby(CASE)["case:AMOUNT_REQ"].first().astype(float)
    small = amount < 5000

    key = {
        "n_applications": {"value": int(len(cases)), "tolerance": 0},
        "n_applications_activated": {"value": len(activated), "tolerance": 0},
        "n_applications_undecided": {"value": int(undecided), "tolerance": 0},
        "q1_median_cycle_days_all": {"value": round(float(days.median()), 2), "tolerance": 0.05},
        "q1_median_cycle_days_activated": {
            "value": round(float(days[is_activated].median()), 2), "tolerance": 0.25,
            "accept": [round(float(days[is_activated].median()), 2), round(float(to_approval.median()), 2)],
        },
        "q1_hands_on_hours_total": {"value": round(float(hands_on.sum())), "tolerance": round(float(hands_on.sum()) * 0.03)},
        "q2_top_resource": {"value": str(top), "accept": [str(top)]},
        "q2_top_resource_activation_rate": {"value": round(float(ranked["rate"].iloc[0]), 4), "tolerance": 0.005},
        "q3_n_declined_without_work_item": {"value": int(declined_untouched), "tolerance": 0},
        "q4_n_weekend_submissions": {"value": weekend_local, "tolerance": 0},
        "q4_n_applications_with_multiple_offers": {"value": int((offers >= 2).sum()), "tolerance": 0},
        "q4_median_days_offer_sent_to_returned": {"value": round(float(sent_to_back.median()), 2), "tolerance": 0.25},
        "q4_activation_rate_requests_under_5000": {"value": round(float(is_activated[small.reindex(cases)].mean()), 4), "tolerance": 0.005},
    }
    by_amount = {}
    for label, lo, hi in (("under 5,000", 0, 5000), ("5,000 to 9,999", 5000, 10000), ("10,000 to 19,999", 10000, 20000),
                          ("20,000 to 34,999", 20000, 35000), ("35,000 and over", 35000, 1e12)):
        mask = ((amount >= lo) & (amount < hi)).reindex(cases)
        by_amount[label] = {"applications": int(mask.sum()), "activated_share": round(float(is_activated[mask].mean()), 4)}
    context = {
        "events": int(len(log)),
        "outcomes": {"activated": len(activated), "declined": len(declined), "cancelled": len(cancelled), "undecided": int(undecided)},
        "activated_share_of_all": round(len(activated) / len(cases), 4),
        "activated_share_of_decided": round(len(activated) / (len(cases) - undecided), 4),
        "median_cycle_days": {
            "activated": round(float(days[is_activated].median()), 2),
            "declined": round(float(days[days.index.isin(list(declined))].median()), 3),
            "cancelled": round(float(days[days.index.isin(list(cancelled))].median()), 2),
        },
        "median_days_submission_to_approval": round(float(to_approval.median()), 2),
        "hands_on_hours_by_work_item": {k: round(float(v)) for k, v in hands_on.groupby(pairs[ACT]).sum().items()},
        "work_item_starts": int((work[LIFE] == "START").sum()),
        "work_item_starts_paired": int(len(pairs)),
        "resources_ranked_by_activation_rate": [
            {"resource": str(r), "handled": int(row.handled), "activation_rate": round(float(row.rate), 4)}
            for r, row in ranked.head(5).iterrows()
        ],
        "resource_112": {"handled": int(table.loc["112", "handled"]), "activation_rate": round(float(table.loc["112", "rate"]), 4),
                         "note": "112 records the automatic steps of every application, so its rate is the overall rate"},
        "events_without_resource": int(log[RES].isna().sum()),
        "most_common_path": {"path": list(most_common.index[0]), "applications": int(most_common.iloc[0]),
                             "share": round(float(most_common.iloc[0] / len(cases)), 4)},
        "distinct_paths_activity_names_all_rows": int(len(most_common)),
        "weekend_submissions_if_read_in_utc": weekend_utc,
        "applications_with_an_offer": int((offers >= 1).sum()),
        "activation_rate_one_offer": round(float(is_activated[offers == 1].mean()), 4),
        "activation_rate_multiple_offers": round(float(is_activated[offers >= 2].mean()), 4),
        "applications_with_offer_returned": int(len(sent_to_back)),
        "activation_by_requested_amount": by_amount,
    }
    out = {"exam": "bpic2012", "key": key, "context": context}
    (HERE / "answer_key.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
