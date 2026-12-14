"""Turn one exam's run folders and judge files into the results file the command centre shows.

    python3 -I benchmarks/exams/summarise.py bpic2017 --runs <runs dir> --out <content dir>

Reads, under <runs dir>/<exam>/:
    runs.json                  who sat the exam, when, and what the rule check found (written by hand).
                               Each run names its model and its sitting
    <run id>/answers.json      the run's key numbers
    <run id>/report.md         the run's report
    judging/s<n>/letters.json  which blind letter was which run, for sitting n
    judging/s<n>/scores-<judge>.json  one file per judge, in the shape RUBRIC.md asks for

A sitting is one full round: every model sits once and the judges score that round's reports.
A model's score is the mean over its sittings, shown with the lowest and highest sitting.

Writes <content dir>/benchmark-<exam>.json. Stdlib only. Everything a model wrote is read as
data: nothing from a run folder is executed here.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from grade_numbers import grade  # noqa: E402

CRITERIA = [
    ("questions", "Questions answered"),
    ("insight", "Extra insight"),
    ("action", "Turned into actions"),
    ("soundness", "Sound method"),
    ("clarity", "Clear to a manager"),
]
KEY_LABELS = {
    "n_applications": ("Applications in the log", "count"),
    "n_offers": ("Offers in the log", "count"),
    "q1_median_application_duration_days": ("Q1 · Median days per application", "days"),
    "q1_mean_application_duration_days": ("Q1 · Mean days per application", "days"),
    "q2_n_applications_with_completion_request": ("Q2 · Applications asked to complete", "count"),
    "q2_acceptance_rate_no_completion_request": ("Q2 · Accepted, never asked", "share"),
    "q2_acceptance_rate_with_completion_request": ("Q2 · Accepted, asked at least once", "share"),
    "q2_hypothesis_supported": ("Q2 · Is the company's hypothesis supported?", "text"),
    "q3_n_applications_with_multiple_offers": ("Q3 · Applications with two or more offers", "count"),
    "q3_share_applications_with_multiple_offers": ("Q3 · Share with two or more offers", "share"),
    "q3_acceptance_rate_single_offer": ("Q3 · Accepted, one offer", "share"),
    "q3_acceptance_rate_multiple_offers": ("Q3 · Accepted, two or more offers", "share"),
}


def show(value, kind: str) -> str:
    """A key number as a reader would write it. Whatever a model gave is turned into plain text."""
    if value is None:
        return "not given"
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return str(value)[:40]
    if kind == "count":
        return f"{value:,.0f}"
    if kind == "share":
        return f"{value * 100:.1f}%"
    if kind == "days":
        return f"{value:.1f}"
    return str(value)


def score_of(value) -> float | None:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return float(value) if 0 <= value <= 10 else None


def mean(values: list[float]) -> float | None:
    values = [v for v in values if v is not None]
    return round(sum(values) / len(values), 1) if values else None


def text(value, limit: int = 600) -> str:
    """One line of plain text. Too long: cut at the last full sentence that fits, else mark the cut."""
    line = re.sub(r"\s+", " ", str(value or "")).strip()
    if len(line) <= limit:
        return line
    cut = line[:limit]
    stop = max(cut.rfind(". "), cut.rfind("; "))
    return cut[:stop + 1].rstrip(";") if stop > limit // 2 else cut.rstrip() + "…"


def spread(values: list) -> dict:
    """Mean, lowest and highest of the sittings that have a value."""
    values = [v for v in values if v is not None]
    return {"mean": mean(values), "low": min(values) if values else None,
            "high": max(values) if values else None, "n": len(values)}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("exam")
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    exam_dir = args.runs / args.exam
    key = json.loads((HERE / args.exam / "answer_key.json").read_text())
    manifest = json.loads((exam_dir / "runs.json").read_text())
    judges = {j["id"]: j for j in manifest["judges"]}
    sittings = sorted({run.get("sitting", 1) for run in manifest["runs"]})

    letter_of: dict[str, str] = {}             # run id -> blind letter in its sitting
    verdicts: dict[str, dict[str, dict]] = {}  # judge id -> run id -> that judge's entry for the run
    rankings = []
    for sitting in sittings:
        folder = exam_dir / "judging" / f"s{sitting}"
        if not (folder / "letters.json").exists():
            print(f"warn: sitting {sitting} is not judged", file=sys.stderr)
            continue
        run_of = json.loads((folder / "letters.json").read_text())  # letter -> run id
        letter_of.update({run_id: letter for letter, run_id in run_of.items()})
        for judge_id in judges:
            path = folder / f"scores-{judge_id}.json"
            if not path.exists():
                print(f"warn: sitting {sitting} has no scores from judge {judge_id}", file=sys.stderr)
                continue
            data = json.loads(path.read_text())
            for entry in data.get("reports", []):
                run_id = run_of.get(str(entry.get("report", "")).strip().upper())
                if run_id:
                    verdicts.setdefault(judge_id, {})[run_id] = entry
            rankings.append({
                "sitting": sitting, "judge": judge_id,
                "order": [run_of[x] for x in map(str, data.get("ranking", [])) if x in run_of],
                "why": text(data.get("ranking_why")),
            })

    by_model: dict[str, list[dict]] = {}
    key_rows = {name: {} for name in key["key"]}  # key -> model id -> one cell per sitting
    for run in manifest["runs"]:
        run_dir = exam_dir / run["id"]
        model_id = run.get("model", run["id"])
        try:
            answers = json.loads((run_dir / "answers.json").read_text())
        except (OSError, ValueError):
            answers = {}
        marks = grade(key, answers)
        for row in marks["rows"]:
            kind = KEY_LABELS[row["key"]][1]
            key_rows[row["key"]].setdefault(model_id, []).append(
                {"sitting": run.get("sitting", 1), "value": show(row["given"], kind), "verdict": row["verdict"]})

        report = run_dir / "report.md"
        words = len(report.read_text(errors="replace").split()) if report.exists() else 0

        by_judge, comments = [], []
        for judge_id, judge in judges.items():
            entry = verdicts.get(judge_id, {}).get(run["id"])
            if not entry:
                continue
            scores = {c: score_of((entry.get("scores") or {}).get(c)) for c, _ in CRITERIA}
            counted = judge["company"] != run["company"]
            by_judge.append({"judge": judge_id, "counted": counted, "scores": scores,
                             "mean": mean(list(scores.values())),
                             "vs_winner": text(entry.get("vs_winner"), 12).lower()})
            comments.append({
                "judge": judge_id, "counted": counted,
                "best_finding": text(entry.get("best_finding")),
                "biggest_weakness": text(entry.get("biggest_weakness")),
                "vs_winner": text(entry.get("vs_winner"), 12).lower(),
                "vs_winner_why": text(entry.get("vs_winner_why")),
                "errors": [text(e, 400) for e in (entry.get("errors") or [])][:8],
                "checked": [{"claim": text(c.get("claim"), 300), "found": text(c.get("found"), 300),
                             "holds": bool(c.get("holds"))}
                            for c in (entry.get("checked") or []) if isinstance(c, dict)][:4],
                "why": {c: text((entry.get("why") or {}).get(c), 400) for c, _ in CRITERIA},
            })
        counted = [j for j in by_judge if j["counted"]]
        by_model.setdefault(model_id, []).append({
            **{k: run[k] for k in ("id", "name", "short", "company", "app", "effort", "minutes", "rules")},
            "sitting": run.get("sitting", 1),
            "letter": letter_of.get(run["id"]),
            "right": {k: marks[k] for k in ("right", "total", "share_right", "wrong", "missing")},
            "useful": {
                "mean": mean([j["mean"] for j in counted]),
                "judges_counted": len(counted),
                "by_criterion": {c: mean([j["scores"][c] for j in counted]) for c, _ in CRITERIA},
            },
            "by_judge": by_judge,
            "comments": comments,
            "words": words,
            "report_path": (run_dir / "report.md").relative_to(args.runs.parent.parent.parent).as_posix()
            if report.exists() else None,
        })

    models = []
    for model_id, sat in by_model.items():
        sat.sort(key=lambda s: s["sitting"])
        first = sat[0]
        models.append({
            "id": model_id,
            **{k: first[k] for k in ("name", "short", "company", "app", "effort")},
            "sittings": sat,
            "right": {"right": sum(s["right"]["right"] for s in sat),
                      "total": sum(s["right"]["total"] for s in sat),
                      "by_sitting": [s["right"]["right"] for s in sat]},
            "useful": {**spread([s["useful"]["mean"] for s in sat]),
                       "by_criterion": {c: mean([s["useful"]["by_criterion"][c] for s in sat])
                                        for c, _ in CRITERIA}},
            "minutes": spread([s["minutes"] for s in sat]),
            "words": spread([s["words"] or None for s in sat]),
            "rules": {"clean": all(s["rules"]["clean"] for s in sat)},
        })
    for m in models:
        m["words"]["mean"] = round(m["words"]["mean"]) if m["words"]["mean"] else None
    models.sort(key=lambda m: (-(m["useful"]["mean"] or 0), -m["right"]["right"]))

    # Head to head: for each pair of models, only the judges made by neither company, and how
    # often they ranked the first model's report above the second's in the same sitting.
    duels = []
    for i, first in enumerate(models):
        for second in models[i + 1:]:
            above, total, neutral = 0, 0, []
            for ranking in rankings:
                judge = judges[ranking["judge"]]
                if judge["company"] in (first["company"], second["company"]):
                    continue
                place = {run_id: n for n, run_id in enumerate(ranking["order"])}
                a = next((place[s["id"]] for s in first["sittings"] if s["id"] in place), None)
                b = next((place[s["id"]] for s in second["sittings"] if s["id"] in place), None)
                if a is None or b is None:
                    continue
                total += 1
                above += a < b
                if judge["name"] not in neutral:
                    neutral.append(judge["name"])
            duels.append({"first": first["id"], "second": second["id"], "first_above": above,
                          "of": total, "judges": neutral})

    numbers = []
    for name, spec in key["key"].items():
        given = {}
        for model_id, cells in key_rows[name].items():
            given[model_id] = {"right": sum(c["verdict"] == "right" for c in cells), "of": len(cells),
                               "value": next((c["value"] for c in cells if c["verdict"] == "right"), None),
                               "off": [c for c in cells if c["verdict"] != "right"]}
        numbers.append({"key": name, "label": KEY_LABELS[name][0],
                        "expected": show(spec["value"], KEY_LABELS[name][1]), "given": given})

    out = {
        "exam": args.exam,
        "criteria": [{"id": c, "label": label} for c, label in CRITERIA],
        "judges": manifest["judges"],
        "sat_on": manifest.get("sat_on"),
        "sittings": sittings,
        "sittings_per_model": len(sittings),
        "models": models,
        "numbers": numbers,
        "rankings": rankings,
        "duels": duels,
    }
    args.out.mkdir(parents=True, exist_ok=True)
    target = args.out / f"benchmark-{args.exam}.json"
    target.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    print(f"wrote {target}: {len(models)} models, {sum(len(m['sittings']) for m in models)} runs, "
          f"{len(rankings)} judge rankings")
    return 0


if __name__ == "__main__":
    sys.exit(main())
