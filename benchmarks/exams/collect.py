"""Copy what a run handed in from its exam-room worktree into the runs folder.

    python3 -I benchmarks/exams/collect.py <worktree> <runs dir>/<exam>/<run id>

Copies report.md, answers.json, run_log.json, code/ and figures/. Nothing is executed.
Symbolic links are skipped, so a run cannot pull in a file from outside its worktree.
"""

from __future__ import annotations

import shutil
import sys
from pathlib import Path

FILES = ("report.md", "answers.json", "run_log.json")
FOLDERS = ("code", "figures")
# Cached data is left behind: it can be rebuilt from the code, and a pickle is not safe to open.
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", ".venv", ".DS_Store", "*.parquet", "*.pkl", "*.pickle", "*.joblib")


def main() -> int:
    src, dst = Path(sys.argv[1]), Path(sys.argv[2])
    dst.mkdir(parents=True, exist_ok=True)
    for name in FILES:
        f = src / name
        if f.is_file() and not f.is_symlink():
            shutil.copy2(f, dst / name)
    for name in FOLDERS:
        d = src / name
        if d.is_dir() and not d.is_symlink():
            if (dst / name).exists():
                shutil.rmtree(dst / name)
            shutil.copytree(d, dst / name, symlinks=True, ignore=SKIP)
            for p in list((dst / name).rglob("*")):
                if p.is_symlink():
                    p.unlink()
    got = sorted(p.name for p in dst.iterdir())
    missing = [n for n in FILES if n not in got]
    print(f"{dst.name}: {', '.join(got)}" + (f" | MISSING {', '.join(missing)}" if missing else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
