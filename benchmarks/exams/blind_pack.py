"""Build the folder one judge model works in: the reports under blind letters, and nothing else.

    python3 -I benchmarks/exams/blind_pack.py bpic2017 --sitting 2 --runs <runs dir> --room <exam room> \
        --winners <folder of winning PDFs> --out <packs dir> --judges claude gpt gemini

Packs the reports of one sitting. Writes <packs dir>/pack-<judge>/ for each judge, all with the
same letters, and <runs dir>/<exam>/judging/s<sitting>/letters.json (letter -> run id). It stops
if that file exists: new letters would detach the scores already given. To add a judge to a
sitting that is already packed, pass --reuse-letters: the packs are built again with the saved
letters. Keep <packs dir> away from the run folders: a judge that can see `opus-r1/report.md`
next to `report-A.md` is not blind.

Stdlib only. Run folders are read as data. Symlinks are skipped.
"""

from __future__ import annotations

import argparse
import json
import random
import re
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Words that would tell a judge who wrote a report.
GIVEAWAY = re.compile(
    r"claude|anthropic|openai|\bgpt|codex|gemini|google|antigravity|fable|opus|astra|neon"
    r"|language model|\bllm\b", re.I)
TEXT = {".py", ".md", ".txt", ".json", ".sh", ".sql"}


def copy_tree(src: Path, dst: Path) -> None:
    for path in sorted(src.rglob("*")):
        if path.is_symlink() or not path.is_file() or "__pycache__" in path.parts:
            continue
        target = dst / path.relative_to(src)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, target)


def giveaways(folder: Path) -> list[str]:
    hits = []
    for path in sorted(folder.rglob("*")):
        handed_in = path.relative_to(folder).parts[0].startswith(("report-", "code-"))
        if handed_in and path.is_file() and path.suffix in TEXT:
            for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
                if GIVEAWAY.search(line):
                    hits.append(f"{path.relative_to(folder)}:{n}: {line.strip()[:100]}")
    return hits


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("exam")
    parser.add_argument("--sitting", type=int, required=True)
    parser.add_argument("--runs", type=Path, required=True)
    parser.add_argument("--room", type=Path, required=True, help="exam room: data/, pyproject.toml, uv.lock")
    parser.add_argument("--winners", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--judges", nargs="+", required=True)
    parser.add_argument("--reuse-letters", action="store_true",
                        help="build the packs again with the letters already saved for this sitting")
    args = parser.parse_args()

    exam_dir = args.runs / args.exam
    judging = exam_dir / "judging" / f"s{args.sitting}"
    saved = judging / "letters.json"
    if saved.exists() != args.reuse_letters:
        print(f"{saved} exists: sitting {args.sitting} is already packed" if saved.exists()
              else f"{saved} is missing: nothing to reuse", file=sys.stderr)
        return 2
    if args.reuse_letters:
        mapping = json.loads(saved.read_text())
    else:
        run_ids = [r["id"] for r in json.loads((exam_dir / "runs.json").read_text())["runs"]
                   if r.get("sitting", 1) == args.sitting]
        if not run_ids:
            print(f"no runs for sitting {args.sitting} in runs.json", file=sys.stderr)
            return 2
        letters = [chr(ord("A") + i) for i in range(len(run_ids))]
        random.SystemRandom().shuffle(run_ids)
        mapping = dict(zip(letters, run_ids))

    master = args.out / "_master"
    if master.exists():
        shutil.rmtree(master)
    master.mkdir(parents=True)
    for letter, run_id in mapping.items():
        run = exam_dir / run_id
        report = (run / "report.md").read_text(errors="replace")
        report = (report.replace("](figures/", f"](figures-{letter}/")
                  .replace("`figures/", f"`figures-{letter}/").replace("`code/", f"`code-{letter}/"))
        (master / f"report-{letter}.md").write_text(report)
        for part in ("figures", "code"):
            if (run / part).is_dir():
                copy_tree(run / part, master / f"{part}-{letter}")
    for name in ("EXAM.md", "RUBRIC.md", "answer_key.json"):
        shutil.copy2(HERE / args.exam / name, master / name)
    notes = exam_dir / "judging" / "winners.json"
    if notes.exists():
        shutil.copy2(notes, master / "winners.json")
    for pdf in sorted(args.winners.glob("*.pdf")):
        shutil.copy2(pdf, master / f"winner-{pdf.name.split('-')[0]}.pdf")
    copy_tree(args.room / "data", master / "data")
    for name in ("pyproject.toml", "uv.lock"):
        shutil.copy2(args.room / name, master / name)

    hits = giveaways(master)
    for hit in hits:
        print(f"giveaway: {hit}", file=sys.stderr)
    for judge in args.judges:
        pack = args.out / f"pack-{judge}"
        if pack.exists():
            shutil.rmtree(pack)
        shutil.copytree(master, pack)
    shutil.rmtree(master)

    if not args.reuse_letters:
        judging.mkdir(parents=True, exist_ok=True)
        saved.write_text(json.dumps(mapping, indent=1) + "\n")
    print(f"packs for {len(args.judges)} judges in {args.out}; {len(hits)} giveaway lines to remove by hand")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main())
