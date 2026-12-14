"""Mark a run's answers.json against an exam's answer key ("Right?").

    python3 -I benchmarks/exams/grade_numbers.py benchmarks/exams/bpic2017/answer_key.json <run>/answers.json

Prints one JSON object: the share of key numbers that are right, and the verdict for each key.
A key is right when the value is within the key's tolerance, or is one of its accepted readings.
Stdlib only. The answers file comes from a model, so it is read as data and never executed.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path


def number(value):
    """A finite real number, or None. Booleans and number-like strings do not count."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return None
    return value if value == value and abs(value) != float("inf") else None


def verdict(spec: dict, given) -> str:
    if given is None:
        return "missing"
    want = spec["value"]
    if isinstance(want, str):
        text = str(given).strip().lower()
        return "right" if text in [a.lower() for a in spec.get("accept", [want])] else "wrong"
    got = number(given)
    if got is None:
        return "wrong"
    for target in spec.get("accept", [want]):
        if abs(got - target) <= spec.get("tolerance", 0):
            return "right"
    return "wrong"


def grade(key: dict, answers: dict) -> dict:
    rows = []
    for name, spec in key["key"].items():
        given = answers.get(name) if isinstance(answers, dict) else None
        rows.append({"key": name, "expected": spec["value"], "given": given, "verdict": verdict(spec, given)})
    right = sum(r["verdict"] == "right" for r in rows)
    return {
        "right": right,
        "total": len(rows),
        "share_right": round(right / len(rows), 4),
        "wrong": [r["key"] for r in rows if r["verdict"] == "wrong"],
        "missing": [r["key"] for r in rows if r["verdict"] == "missing"],
        "rows": rows,
    }


def main() -> int:
    key = json.loads(Path(sys.argv[1]).read_text())
    path = Path(sys.argv[2])
    try:
        answers = json.loads(path.read_text())
    except (OSError, ValueError) as err:
        answers = {}
        print(f"warn: could not read {path}: {err}", file=sys.stderr)
    print(json.dumps(grade(key, answers), indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
