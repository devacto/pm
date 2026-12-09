"""Fetch BPI Challenge event logs and benchmark reports listed in the catalog.

The catalog (catalog/bpic.json) is the single source of truth. Each run:
  * downloads every dataset file to data/raw/bpic<year>/<name>
  * downloads every report PDF to benchmarks/reports/bpic<year>/<slug>.pdf
  * skips files that already exist with the expected size
  * writes data/MANIFEST.json and benchmarks/reports/MANIFEST.json (sha256, size, status)

Usage:
  uv run pm-fetch                 # everything
  uv run pm-fetch --years 2017 2019
  uv run pm-fetch --only data     # or --only reports
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
CATALOG = ROOT / "catalog" / "bpic.json"
DATA_DIR = ROOT / "data" / "raw"
REPORT_DIR = ROOT / "benchmarks" / "reports"
UA = {"User-Agent": "pm-research-fetcher/0.1 (academic process mining research)"}


def slugify(text: str, maxlen: int = 60) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s[:maxlen].rstrip("-") or "report"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def download(url: str, dest: Path, expected_size: int | None = None, want_pdf: bool = False) -> dict:
    rec = {"url": url, "path": str(dest.relative_to(ROOT))}
    if dest.exists() and (expected_size is None or dest.stat().st_size == expected_size):
        rec.update(status="cached", size_bytes=dest.stat().st_size, sha256=sha256(dest))
        return rec
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(dest.suffix + ".part")
    try:
        for attempt in range(7):
            with requests.get(url, headers=UA, stream=True, timeout=60, allow_redirects=True) as r:
                if r.status_code in (429, 502, 503, 504) and attempt < 6:
                    retry_after = r.headers.get("Retry-After", "")
                    time.sleep(int(retry_after) if retry_after.isdigit() else min(10 * 2**attempt, 300))
                    continue
                r.raise_for_status()
                with tmp.open("wb") as f:
                    for chunk in r.iter_content(1 << 20):
                        f.write(chunk)
                break
        if want_pdf and not tmp.read_bytes()[:5].startswith(b"%PDF"):
            tmp.unlink()
            rec.update(status="error", error="response is not a PDF")
            return rec
        size = tmp.stat().st_size
        if expected_size is not None and size != expected_size:
            tmp.unlink()
            rec.update(status="error", error=f"size mismatch: got {size}, expected {expected_size}")
            return rec
        tmp.rename(dest)
        rec.update(status="downloaded", size_bytes=size, sha256=sha256(dest))
    except Exception as e:  # noqa: BLE001 - record and continue; one bad link must not stop the batch
        if tmp.exists():
            tmp.unlink()
        rec.update(status="error", error=f"{type(e).__name__}: {e}")
    return rec


def jobs(catalog: dict, years: set[int] | None, only: str | None):
    for y in catalog["years"]:
        year = y["year"]
        if years and year not in years:
            continue
        if only in (None, "data"):
            for ds in y.get("datasets", []):
                for f in ds.get("files", []):
                    if f.get("skip"):
                        continue
                    dest = DATA_DIR / f"bpic{year}" / ds.get("slug", "") / f["name"]
                    yield ("data", year, f["url"], dest, f.get("size_bytes"), False)
        if only in (None, "reports"):
            reports = [dict(r, kind="winner") for r in y.get("winners", [])]
            reports += [dict(r, kind="other") for r in y.get("other_reports", [])]
            for r in reports:
                if not r.get("pdf_url"):
                    continue
                stem = r.get("slug") or slugify(f"{r.get('category', r['kind'])}-{r.get('title', '')}")
                dest = REPORT_DIR / f"bpic{year}" / r["kind"] / f"{stem}.pdf"
                yield ("reports", year, r["pdf_url"], dest, None, True)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--years", type=int, nargs="*")
    ap.add_argument("--only", choices=["data", "reports"])
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args(argv)

    catalog = json.loads(CATALOG.read_text())
    todo = list(jobs(catalog, set(args.years or []) or None, args.only))
    results: dict[str, list] = {"data": [], "reports": []}
    with ThreadPoolExecutor(args.workers) as ex:
        futs = {ex.submit(download, url, dest, size, pdf): (kind, year) for kind, year, url, dest, size, pdf in todo}
        for fut in as_completed(futs):
            kind, year = futs[fut]
            rec = fut.result() | {"year": year}
            results[kind].append(rec)
            mark = {"downloaded": "+", "cached": "=", "error": "!"}[rec["status"]]
            print(f"[{mark}] {rec['path']}" + (f"  ({rec['error']})" if rec["status"] == "error" else ""), flush=True)

    for kind, manifest in (("data", ROOT / "data" / "MANIFEST.json"), ("reports", REPORT_DIR / "MANIFEST.json")):
        if not results[kind]:
            continue
        old = {r["path"]: r for r in json.loads(manifest.read_text())} if manifest.exists() else {}
        old.update({r["path"]: r for r in results[kind]})
        manifest.parent.mkdir(parents=True, exist_ok=True)
        manifest.write_text(json.dumps(sorted(old.values(), key=lambda r: r["path"]), indent=2) + "\n")

    errors = sum(r["status"] == "error" for v in results.values() for r in v)
    print(f"\n{len(todo)} files, {errors} errors")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
