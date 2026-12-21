# /// script
# requires-python = ">=3.12"
# dependencies = ["jinja2>=3.1", "pillow>=11"]
# ///
"""Build the command centre site.

    uv run command-centre/build.py            # inventory + pages into command-centre/dist/
    uv run command-centre/build.py --check    # validate the content files only
    uv run command-centre/build.py --release  # as the first, but stop if a challenge page copy is missing

Inputs: catalog/bpic.json, command-centre/content/*.json, the two manifests, the screenshots in
command-centre/shots/, and the files on disk.
Outputs: command-centre/inventory.json (every file that goes to S3) and command-centre/dist/.

Researched text comes from PDFs and web pages we do not control, so every value is HTML-escaped
by Jinja2 autoescape and no template marks content as safe.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import mimetypes
import re
import shutil
import sys
from datetime import date
from pathlib import Path

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

import tools_view

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
DIST = HERE / "dist"
CONTENT = HERE / "content"
BASES = ("jury", "report", "reported", "our-reading")
BASIS_LABEL = {"jury": "Jury's words", "report": "In the report", "reported": "Reported elsewhere", "our-reading": "Our reading"}

# Local folder -> S3 prefix. Everything under these folders is copied to the bucket.
SOURCES = [
    (REPO / "data" / "raw", "data/raw", True),
    (REPO / "data" / "interim", "data/interim", True),
    (REPO / "benchmarks" / "reports", "reports", True),
    (HERE / "archive", "archive", True),
    (REPO / "benchmarks" / "exams" / "runs", "exams", True),  # what each model handed in, and its marks
    (CONTENT, "content", False),  # backup only: not offered as a download
    (HERE / "shots", "shots", False),  # backup only: pages show them through the app, behind the sign-in
]
SHOTS = HERE / "shots"
SKIP_NAMES = {".DS_Store", "MANIFEST.json", "SCHEMA.md", "RESEARCH_BRIEF.md", "TOOLS_SCHEMA.md", "TOOLS_BRIEF.md"}
# The list that says which saved page belongs to which source. Backed up with the research so
# the archive can be put back together from the bucket alone.
ARCHIVE_MANIFEST = HERE / "archive" / "MANIFEST.json"
ARCHIVE_MANIFEST_KEY = "content/archive-manifest.json"
# Where the app writes the signed-in address. Must match WHO_SLOT in app/src/app.mjs.
WHO_SLOT = '<span class="who" title="Signed in">__USER_EMAIL__</span>'


# ---------------------------------------------------------------- inventory

def sha256_of(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def content_type(path: Path) -> str:
    if path.suffix == ".parquet":
        return "application/vnd.apache.parquet"
    if path.suffix in {".xes", ".mxml"}:
        return "application/xml"
    if path.suffix in {".html", ".htm"}:
        return "text/html"  # always sent as an attachment, never rendered from our origin
    return mimetypes.guess_type(path.name)[0] or "application/octet-stream"


def build_inventory() -> list[dict]:
    """List every file that belongs in the bucket, with size and sha256.

    The sha256 is always of the bytes on disk now. A file is only skipped when its size and
    its modification time (to the nanosecond) are the same as when it was last hashed.
    """
    cache_path = HERE / "inventory.json"
    cache = {}
    if cache_path.exists():
        cache = {r["local"]: r for r in json.loads(cache_path.read_text())["files"]}

    files = []

    def add(path: Path, key: str, downloadable: bool) -> None:
        local = path.relative_to(REPO).as_posix()
        stat = path.stat()
        old = cache.get(local)
        if old and old["size"] == stat.st_size and old.get("mtime_ns") == stat.st_mtime_ns:
            digest = old["sha256"]
        else:
            digest = sha256_of(path)
        files.append({
            "local": local,
            "key": key,
            "size": stat.st_size,
            "mtime_ns": stat.st_mtime_ns,
            "sha256": digest,
            "type": content_type(path),
            "download": downloadable,
        })

    for root, prefix, downloadable in SOURCES:
        if not root.exists():
            continue
        for path in sorted(p for p in root.rglob("*") if p.is_file()):
            if path.name in SKIP_NAMES or path.name.startswith("."):
                continue
            add(path, f"{prefix}/{path.relative_to(root).as_posix()}", downloadable)
    if ARCHIVE_MANIFEST.exists():
        add(ARCHIVE_MANIFEST, ARCHIVE_MANIFEST_KEY, False)
    cache_path.write_text(json.dumps({"generated": date.today().isoformat(), "files": files}, indent=1) + "\n")
    return files


# ---------------------------------------------------------------- content

def load_content() -> dict[int, dict]:
    out = {}
    for path in sorted(CONTENT.glob("bpic*.json")):
        data = json.loads(path.read_text())
        out[int(data["year"])] = data
    return out


def check_content(content: dict[int, dict], catalog_years: list[int]) -> list[str]:
    problems = []
    for year in catalog_years:
        if year not in content:
            problems.append(f"{year}: no content file")
    for year, c in content.items():
        where = f"bpic{year}.json"
        for field in ("name", "headline", "why_won_headline", "challenge", "winners", "context", "sources"):
            if field not in c:
                problems.append(f"{where}: missing {field}")
        if c.get("winners") and c.get("why_won_basis") not in BASES:
            problems.append(f"{where}: why_won_basis must be one of {BASES}")
        for q in (c.get("challenge") or {}).get("questions", []):
            if not q.get("verbatim"):
                problems.append(f"{where}: question {q.get('id')} has no verbatim text")
        for w in c.get("winners", []):
            who = f"{where}: {w.get('title', '?')[:40]}"
            path = w.get("report_path")
            if path and not (REPO / path).is_file():
                problems.append(f"{who}: report_path does not exist: {path}")
            for reason in w.get("why_won", []):
                if reason.get("basis") not in BASES:
                    problems.append(f"{who}: why_won basis {reason.get('basis')!r}")
                if reason.get("basis") == "jury" and not (reason.get("quote") and reason.get("source")):
                    problems.append(f"{who}: a jury reason needs a quote and a source")
                if reason.get("basis") == "reported" and not is_url(reason.get("source")):
                    problems.append(f"{who}: a reported reason needs the URL of whoever reported it")
        for other in (c.get("context") or {}).get("other_notable", []):
            path = other.get("report_path")
            if path and not (REPO / path).is_file():
                problems.append(f"{where}: other_notable report_path does not exist: {path}")
    return problems


# ---------------------------------------------------------------- benchmark

def benchmark_view(files: list[dict], years: list[dict]) -> dict | None:
    """The model exam page: our own write-up (benchmark.json) joined with each exam's marks.

    The marks files are written by benchmarks/exams/summarise.py. Reports and judge comments
    in them were written by models, so they are shown as escaped text like everything else.
    """
    path = CONTENT / "benchmark.json"
    if not path.exists():
        return None
    view = json.loads(path.read_text())
    by_local = {f["local"]: f for f in files}
    year_names = {f"bpic{y['year']}": y for y in years}
    exams = []
    for note in view.get("exams", []):
        marks_path = CONTENT / f"benchmark-{note['id']}.json"
        if not marks_path.exists():
            continue
        marks = json.loads(marks_path.read_text())
        judges = {j["id"]: j for j in marks["judges"]}
        about = note.get("models", {})
        run_names = {}
        for m in marks["models"]:
            m["verdict"] = about.get(m["id"], {}).get("verdict")
            for sat in m["sittings"]:
                f = by_local.get(sat.get("report_path") or "")
                sat["report"] = {"key": f["key"], "size": human_size(f["size"]), "name": Path(f["local"]).name,
                                 "pdf": False} if f else None
                run_names[sat["id"]] = m["short"] or m["name"]
                for row in sat["by_judge"] + sat["comments"]:
                    row["judge_name"] = judges[row["judge"]]["name"]
        shorts = {m["id"]: m["short"] or m["name"] for m in marks["models"]}
        for d in marks.get("duels", []):
            d["first_name"], d["second_name"] = shorts[d["first"]], shorts[d["second"]]
        for r in marks.get("rankings", []):
            r["judge_name"] = judges[r["judge"]]["name"]
            r["order_names"] = [run_names[i] for i in r["order"] if i in run_names]
        # A model can have sat fewer times than the others, and a sitting can have fewer judges.
        full = marks["sittings_per_model"]
        marks["sat_fewer"] = [{"name": m["name"], "n": len(m["sittings"])}
                              for m in marks["models"] if len(m["sittings"]) < full]
        marks["judges_by_sitting"] = {
            n: [j["name"] for j in marks["judges"]
                if any(r["judge"] == j["id"] and r["sitting"] == n for r in marks.get("rankings", []))]
            for n in marks["sittings"]}
        year = year_names.get(note["id"])
        exams.append({**marks, **{k: v for k, v in note.items() if k != "models"},
                      "year": year["year"] if year else None,
                      "name": year["name"] if year else note["id"],
                      "process": year["process"] if year else None})
    if not exams:
        return None
    view["exams"] = exams
    # One row per model across the exams, best mean first.
    board: dict[str, dict] = {}
    for e in exams:
        for m in e["models"]:
            row = board.setdefault(m["id"], {"id": m["id"], "name": m["name"], "app": m["app"], "cells": {}})
            row["cells"][e["exam"]] = {"useful": m["useful"]["mean"], "minutes": m["minutes"]["mean"],
                                       "sat": len(m["sittings"]), "of": e["sittings_per_model"]}
    for row in board.values():
        scores = [c["useful"] for c in row["cells"].values() if c["useful"] is not None]
        row["mean"] = sum(scores) / len(scores) if scores else None
    view["overall"] = sorted(board.values(), key=lambda r: -(r["mean"] or 0))
    return view


# ---------------------------------------------------------------- view models

def human_size(n: int) -> str:
    for unit, step in (("GB", 1 << 30), ("MB", 1 << 20), ("kB", 1 << 10)):
        if n >= step:
            value = n / step
            return f"{value:.1f} {unit}" if value < 100 else f"{value:.0f} {unit}"
    return f"{n} B"


def as_list(value) -> list:
    if value is None or value == "":
        return []
    return value if isinstance(value, list) else [value]


def is_url(value) -> bool:
    return isinstance(value, str) and re.match(r"^https?://[^\s<>\"']+$", value) is not None


def surname(author: str) -> str:
    return author.replace(",", " ").split()[-1] if author.strip() else author


def short_authors(authors: list[str]) -> str:
    authors = [a for a in authors if a]
    if not authors:
        return ""
    if len(authors) == 1:
        return authors[0]
    if len(authors) == 2:
        return f"{surname(authors[0])} and {surname(authors[1])}"
    return f"{surname(authors[0])} et al."


def year_view(cat: dict, c: dict | None, files: list[dict], reports_manifest: list[dict],
              archive_manifest: list[dict]) -> dict:
    year = cat["year"]
    by_local = {f["local"]: f for f in files}

    def link(local: str | None) -> dict | None:
        f = by_local.get(local or "")
        if not f:
            return None
        return {"key": f["key"], "size": human_size(f["size"]), "pdf": f["type"] == "application/pdf",
                "name": Path(f["local"]).name}

    # Datasets: group the files on disk by dataset folder, labelled from the catalog.
    cat_by_slug = {d.get("slug"): d for d in cat.get("datasets", [])}
    datasets: dict[str, dict] = {}
    for f in files:
        m = re.match(rf"^data/(raw|interim)/bpic{year}/([^/]+)/(.+)$", f["local"])
        if not m:
            continue
        kind, slug, name = m.groups()
        meta = cat_by_slug.get(slug, {})
        ds = datasets.setdefault(slug, {
            "name": meta.get("name") or slug,
            "doi": (meta.get("doi_new_form") or meta.get("doi") or "").split(" ")[0],
            "landing": meta.get("landing") if is_url(meta.get("landing")) else None,
            "stats": meta.get("stats"),
            "files": [],
        })
        ds["files"].append({
            "name": name, "key": f["key"], "size": human_size(f["size"]), "bytes": f["size"],
            "sha256": f["sha256"],
            "kind": "Parquet, pm4py columns" if kind == "interim" else "Original",
        })
    for ds in datasets.values():
        ds["files"].sort(key=lambda r: (r["kind"] != "Original", r["name"]))

    # Reports we hold, titled from the catalog where the manifest URL matches.
    titles = {}
    for group, label in (("winners", "Winner"), ("other_reports", "Other entry")):
        for r in cat.get(group, []):
            authors = r.get("authors")
            titles[r.get("pdf_url")] = {
                "title": r.get("title"),
                "authors": ", ".join(authors) if isinstance(authors, list) else (authors or ""),
                "group": label,
            }
    url_by_path = {r["path"]: r.get("url") for r in reports_manifest if r.get("path")}
    reports = []
    for f in files:
        if not f["local"].startswith(f"benchmarks/reports/bpic{year}/"):
            continue
        meta = titles.get(url_by_path.get(f["local"]), {})
        reports.append({
            "title": meta.get("title") or Path(f["local"]).stem.replace("-", " "),
            "authors": meta.get("authors", ""),
            "group": "Winner" if "/winner/" in f["local"] else "Other entry",
            **link(f["local"]),
        })
    reports.sort(key=lambda r: (r["group"] != "Winner", r["title"].lower()))

    archive = []
    for row in archive_manifest:
        if row.get("year") == year and row.get("status") == "saved" and link(row.get("file")):
            archive.append({**link(row["file"]), "label": row.get("label") or "Page",
                            "url": row.get("url"), "retrieved": row.get("retrieved")})

    winners = []
    for w in (c or {}).get("winners", []):
        winners.append({
            **w,
            "authors": as_list(w.get("authors")),
            "short": short_authors(as_list(w.get("authors"))),
            "tools": as_list(w.get("tools")),
            "approach": as_list(w.get("approach")),
            "answers": as_list(w.get("answers")),
            "key_findings": as_list(w.get("key_findings")),
            "recommendations": as_list(w.get("recommendations")),
            "why_won": as_list(w.get("why_won")),
            "jury_statement": w.get("jury_statement") or {},
            "report": link(w.get("report_path")),
            "is_winner": str(w.get("place", "")).lower().startswith("winner"),
            "short_category": str(w.get("category") or "").split(" (")[0],
        })
        # Do not print the jury statement twice when a reason already quotes it.
        said = (winners[-1]["jury_statement"].get("quote") or "").strip()
        quoted = [(r.get("quote") or "").strip() for r in winners[-1]["why_won"]]
        winners[-1]["show_jury"] = bool(said) and not any(q and (said in q or q in said) for q in quoted)
    context = dict((c or {}).get("context") or {})
    context["jury"] = as_list(context.get("jury"))
    context["surrounding"] = as_list(context.get("surrounding"))
    context["other_notable"] = [
        {**o, "report": link(o.get("report_path"))} for o in as_list(context.get("other_notable"))
    ]
    challenge = dict((c or {}).get("challenge") or {})
    for key in ("summary", "log_facts", "background_verbatim", "questions", "rules"):
        challenge[key] = as_list(challenge.get(key))

    top = [w for w in winners if w["is_winner"]]
    return {
        "year": year,
        "name": (c or {}).get("name") or f"BPI Challenge {year}",
        "edition": (c or {}).get("edition"),
        "venue": (c or {}).get("venue"),
        "data_owner": (c or {}).get("data_owner") or cat.get("domain"),
        "process": (c or {}).get("process") or cat.get("domain"),
        "headline": (c or {}).get("headline"),
        "why_won_headline": (c or {}).get("why_won_headline"),
        "why_won_basis": (c or {}).get("why_won_basis"),
        "challenge": challenge,
        "winners": winners,
        "top_winners": top,
        "context": context,
        "lessons": as_list((c or {}).get("lessons_for_us")),
        "sources": as_list((c or {}).get("sources")),
        "open_gaps": as_list((c or {}).get("open_gaps")),
        "datasets": list(datasets.values()),
        "reports": reports,
        "archive": archive,
        "has_content": c is not None,
        "data_bytes": sum(f["bytes"] for d in datasets.values() for f in d["files"]),
    }


# ---------------------------------------------------------------- build

def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true", help="validate content and stop")
    parser.add_argument("--allow-missing", action="store_true", help="build even if a year has no content yet")
    parser.add_argument("--release", action="store_true",
                        help="stop unless every year has our own saved copy of its challenge page")
    args = parser.parse_args()

    catalog = json.loads((REPO / "catalog" / "bpic.json").read_text())
    content = load_content()
    problems = check_content(content, [y["year"] for y in catalog["years"]])
    tools, tool_problems = tools_view.load_tools(CONTENT, SHOTS)
    problems += tool_problems
    # A release without the Tools section is a mistake, so a checkout that lacks the private
    # tool files stops here, like a year without its content file.
    problems += tools_view.check_section(CONTENT, tools) if tools else ["tools: no content file"]
    blocking = [p for p in problems if not (args.allow_missing and p.endswith("no content file"))]
    for p in problems:
        print(("warn: " if p not in blocking else "error: ") + p, file=sys.stderr)
    if args.check:
        print(f"{len(content)} content files, {len(tools)} tool files, {len(problems)} problems")
        return 1 if problems else 0
    if blocking:
        return 1

    files = build_inventory()
    reports_manifest = json.loads((REPO / "benchmarks" / "reports" / "MANIFEST.json").read_text())
    archive_manifest = json.loads(ARCHIVE_MANIFEST.read_text()) if ARCHIVE_MANIFEST.exists() else []
    years = [year_view(y, content.get(y["year"]), files, reports_manifest, archive_manifest) for y in catalog["years"]]
    years.sort(key=lambda y: -y["year"])
    overview_path = CONTENT / "overview.json"
    overview = json.loads(overview_path.read_text()) if overview_path.exists() else {}

    env = Environment(
        loader=FileSystemLoader(HERE / "templates"),
        autoescape=select_autoescape(default=True, default_for_string=True),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )
    env.tests["url"] = is_url
    env.filters["host"] = tools_view.host

    # Every outside address we hold our own copy of. Pages link to the copy first, so they keep
    # working if the original disappears. A copy saved for the same year wins.
    copies: dict[str, list[dict]] = {}
    by_local = {f["local"]: f for f in files}
    for row in archive_manifest:
        f = by_local.get(row.get("file") or "")
        if row.get("status") == "saved" and f and f["download"]:
            copies.setdefault(row["url"], []).append(
                {"key": f["key"], "pdf": f["type"] == "application/pdf", "year": row.get("year"),
                 "retrieved": row.get("retrieved")})

    def copy_of(url, year=None):
        found = copies.get(url) or []
        return next((c for c in found if c["year"] == year), found[0] if found else None)

    benchmark = benchmark_view(files, years)
    section = tools_view.section_view(CONTENT, tools) if tools else None

    env.globals["copy_of"] = copy_of
    env.globals.update(
        has_benchmark=benchmark is not None,
        has_tools=section is not None,
        basis_label=BASIS_LABEL,
        nav_years=sorted(y["year"] for y in years),
        built=date.today().strftime("%-d %b %Y"),
        asset_version=hashlib.sha256((HERE / "static" / "site.css").read_bytes()).hexdigest()[:10],
    )

    if DIST.exists():
        shutil.rmtree(DIST)
    (DIST / "pages").mkdir(parents=True)
    (DIST / "templates").mkdir()
    shutil.copytree(HERE / "static", DIST / "static")

    if args.release:
        without = [y["year"] for y in years
                   if not any(a["label"].startswith("Challenge page") for a in y["archive"])]
        if without:
            print("error: no saved copy of the challenge page for " + ", ".join(map(str, sorted(without)))
                  + ". Run: python3 -I command-centre/snapshot_pages.py", file=sys.stderr)
            return 1

    def write(rel: str, template: str, **ctx) -> None:
        out = DIST / rel
        out.parent.mkdir(parents=True, exist_ok=True)
        text = env.get_template(template).render(**ctx)
        if rel.startswith("pages/") and (text.count(WHO_SLOT) != 1 or text.count("__USER_EMAIL__") != 1):
            # The app fills in the signed-in address in one fixed place. If researched text ever
            # carried the same marker, a link in it could leak that address to another site.
            raise SystemExit(f"error: {rel} must contain the signed-in slot exactly once and the marker nowhere else")
        out.write_text(text)

    downloadable = [f for f in files if f["download"]]
    totals = {
        "files": len(downloadable),
        "size": human_size(sum(f["size"] for f in downloadable)),
        "data_size": human_size(sum(f["size"] for f in downloadable if f["key"].startswith("data/"))),
        "reports": sum(1 for f in downloadable if f["key"].startswith("reports/")),
    }
    write("pages/index.html", "home.html", years=years, overview=overview, totals=totals, current=None)
    write("pages/data/index.html", "data.html", years=sorted(years, key=lambda y: y["year"]), totals=totals, current="data")
    for y in years:
        write(f"pages/bpic/{y['year']}/index.html", "challenge.html", y=y, current=y["year"])
    if benchmark:
        write("pages/benchmark/index.html", "benchmark.html", b=benchmark, current="benchmark")
    shot_bytes = 0
    if section:
        write("pages/tools/index.html", "tools.html", s=section, current="tools")
        for t in tools:
            write(f"pages/tools/{t['slug']}/index.html", "tool.html", t=t, s=section, current="tools")
        if section["features"]:
            write("pages/tools/features/index.html", "tool_features.html", s=section, f=section["features"], current="tools")
        if section["looks"]:
            write("pages/tools/looks/index.html", "tool_looks.html", s=section, k=section["looks"], current="tools")
        shot_bytes = tools_view.copy_shots(tools, SHOTS, DIST)
        if shot_bytes > tools_view.SHOT_BUDGET:
            print(f"error: screenshots take {human_size(shot_bytes)}; the Lambda bundle allows {human_size(tools_view.SHOT_BUDGET)}",
                  file=sys.stderr)
            return 1
    for name in ("signin", "denied", "error", "404"):
        write(f"templates/{name}.html", f"{name}.html", current=None)

    (DIST / "downloads.json").write_text(json.dumps(
        {f["key"]: {"type": f["type"], "name": Path(f["key"]).name} for f in downloadable}, indent=0) + "\n")

    print(f"built {len(years)} challenge pages, {len(tools)} tool pages with {human_size(shot_bytes)} of screenshots, "
          f"{len(downloadable)} downloadable files ({totals['size']}) -> {DIST.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
