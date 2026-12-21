"""The Tools section: load the research files on process-mining tools and shape them for the pages.

Inputs, all private and git-ignored (see content/TOOLS_SCHEMA.md):
    content/tools/<slug>.json       one tool
    content/tools/<slug>.run.json   what happened when we ran it ourselves
    content/tools-social.json       Reddit, Hacker News and X numbers
    content/tools-features.json     what users value, ranked
    content/tools-looks.json        how the tools look, ranked
    content/tools.json              our own summary of the landscape
    shots/<slug>/*.webp             screenshots

Everything here was written from web pages and reviews we do not control, so the templates
escape every value. This module only checks shapes and fills in blanks, so a template never
meets a missing key.
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

from PIL import Image

GROUPS = [
    ("leader", "Platform leaders", "The products every buyer shortlists."),
    ("suite", "Mining inside a bigger suite", "A process-mining module bought or built by an automation or workflow vendor."),
    ("independent", "Independents", "Smaller vendors that sell process mining and little else."),
    ("work-graph", "Learning from screens and apps", "Task mining and work graphs: they watch what people do, more than they read system logs."),
    ("newcomer", "The AI-native wave", "Start-ups founded since 2023 that map how a company works so that AI agents can be given the work."),
    ("open-source", "Open source", "Libraries and applications anyone can run."),
    ("object-centric", "Object-centric research tools", "Open tools for logs where one event touches several objects. BPI Challenge 2027 is such a log."),
    ("ai-agent", "Agents and language models", "Open projects that put a language model in front of process mining."),
]
GROUP_LABEL = {g: label for g, label, _ in GROUPS}
GRADES = {
    "A": ("Open", "The source is public. Anyone can run it."),
    "B": ("Try it yourself", "A free plan, trial, download or public demo, with no sales call."),
    "C": ("Shown, not touchable", "Real screens are public, but access goes through sales."),
    "D": ("Obscured", "The product itself could not be seen: at most a drawing, a fragment or a side library."),
}
TIERS = {1: "Everyone in the field knows it", 2: "Well known", 3: "Known to specialists", 4: "Barely known"}
KINDS = {
    "our-run": "Our own run",
    "product": "Maker's screenshot",
    "docs": "From the documentation",
    "video": "Video frame",
    "mock-up": "Mock-up, not a real screen",
    "site": "The maker's web page",
}
# The same kinds as they read in a count: "3 from our own run, 2 mock-ups".
KIND_COUNT = {
    "our-run": "from our own run",
    "product": "published by the maker",
    "docs": "from the documentation",
    "video": "from videos",
    "mock-up": "mock-ups, not real screens",
    "site": "of the maker's web page",
}
REAL_KINDS = ("our-run", "product", "docs", "video")
SHOT_BUDGET = 40 * 1024 * 1024  # the Lambda bundle must stay under 50 MB zipped
SHOT_MAX = 4 * 1024 * 1024  # one file; keep equal to SHOT_MAX_BYTES in app/src/lambda.mjs
THUMB_W = 640
RESERVED = {"features", "looks"}  # pages of the section itself
SLUG = re.compile(r"^[a-z0-9][a-z0-9-]{0,48}$")
FILE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,60}\.(webp|png|jpg|jpeg)$")


def is_url(value) -> bool:
    return isinstance(value, str) and re.match(r"^https?://[^\s<>\"']+$", value) is not None


def text(value) -> str | None:
    """A printable string, or None. Lists are joined; numbers are kept."""
    if value is None or value == "":
        return None
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (int, float)):
        return f"{value:,}" if isinstance(value, int) and abs(value) >= 10000 else str(value)
    if isinstance(value, list):
        parts = [text(v) for v in value]
        return "; ".join(p for p in parts if p) or None
    if isinstance(value, dict):
        parts = [f"{k}: {text(v)}" for k, v in value.items() if text(v)]
        return "; ".join(parts) or None
    return str(value).strip() or None


def lst(value) -> list:
    if value is None or value == "":
        return []
    return value if isinstance(value, list) else [value]


def dct(value) -> dict:
    return value if isinstance(value, dict) else {}


def url(value) -> str | None:
    """A web address. A field that holds an address plus a remark gives its first address."""
    if is_url(value):
        return value
    m = re.search(r"https?://[^\s<>\"')]+", value) if isinstance(value, str) else None
    return m.group(0).rstrip(".,;") if m else None


def place(value) -> str | None:
    """A maker's home shortened to the place itself, for lists and tables. The tool's page keeps the full note."""
    value = text(value)
    if not value:
        return None
    if value.lower().startswith("not stated"):
        return "Not stated"
    return re.split(r"\s\(|;|\.\s|,\swith\s|,\sand\s|\sper\sthe\s", value, maxsplit=1)[0].strip()


def host(link) -> str:
    """The site an address leads to, for showing a link as its source."""
    m = re.match(r"^https?://(?:www\.)?([^/:?#]+)", link or "")
    return m.group(1) if m else ""


def handle_of(link) -> str | None:
    m = re.match(r"^https?://(?:www\.)?(?:x|twitter)\.com/([A-Za-z0-9_]{1,15})/?$", link or "")
    return "@" + m.group(1) if m else None


def points(value) -> list[dict]:
    out = []
    for p in lst(value):
        if isinstance(p, dict):
            body = text(p.get("point") or p.get("claim") or p.get("text"))
            if body:
                out.append({"point": body, "source": url(p.get("source"))})
        elif text(p):
            out.append({"point": text(p), "source": None})
    return out


def fact(value) -> dict | None:
    """A single sourced figure such as users or employees."""
    v = dct(value)
    body = text(v.get("claim") or v.get("value") or v.get("summary"))
    if not body:
        return None
    return {"value": body, "as_of": text(v.get("as_of")), "source": url(v.get("source"))}


def signal_value(signals: list[dict], *needles: str) -> str | None:
    for s in signals:
        name = s["metric"].lower()
        if any(n in name for n in needles) and s["value"]:
            return s["value"]
    return None


def load_json(path: Path):
    return json.loads(path.read_text()) if path.exists() else None


def check_tool(path: Path, raw: dict, shots: Path) -> list[str]:
    where = f"tools/{path.name}"
    problems = []
    slug = raw.get("slug")
    if not isinstance(slug, str) or not SLUG.match(slug) or slug != path.stem or slug in RESERVED:
        return [f"{where}: slug must match the file name"]
    for field in ("name", "group", "one_line", "transparency", "popularity", "screens", "sources"):
        if field not in raw:
            problems.append(f"{where}: missing {field}")
    if raw.get("group") not in GROUP_LABEL:
        problems.append(f"{where}: group {raw.get('group')!r} is not one of {list(GROUP_LABEL)}")
    if dct(raw.get("transparency")).get("grade") not in GRADES:
        problems.append(f"{where}: transparency.grade must be A, B, C or D")
    if dct(raw.get("popularity")).get("tier") not in TIERS:
        problems.append(f"{where}: popularity.tier must be 1 to 4")
    tr = dct(raw.get("transparency"))
    links = [("website", raw.get("website")), ("transparency.source_code", tr.get("source_code")),
             ("transparency.try_it.url", dct(tr.get("try_it")).get("url"))]
    for person in lst(raw.get("people")):
        links += [(f"people[].{k}", dct(person).get(k)) for k in ("x", "linkedin")]
    for field, value in links:
        if value not in (None, "") and not is_url(value):
            problems.append(f"{where}: {field} must be one address or null, not {str(value)[:60]!r}")
    problems += check_screens(where, slug, lst(raw.get("screens")), shots)
    return problems


def check_screens(where: str, slug: str, screens: list, shots: Path) -> list[str]:
    problems = []
    for s in screens:
        name = dct(s).get("file")
        if not isinstance(name, str) or not FILE.match(name):
            problems.append(f"{where}: screen file name {name!r} is not allowed")
        elif not (shots / slug / name).is_file():
            problems.append(f"{where}: screen {name} is not in shots/{slug}/")
        elif (shots / slug / name).stat().st_size > SHOT_MAX:
            problems.append(f"{where}: screen {name} is over 4 MB and the site cannot send it")
        source = dct(s).get("source")
        if source not in (None, "") and not is_url(source):
            problems.append(f"{where}: screen {name} source must be one address or null")
        if dct(s).get("kind") not in KINDS:
            problems.append(f"{where}: screen {name} has kind {dct(s).get('kind')!r}")
        if not text(dct(s).get("caption")):
            problems.append(f"{where}: screen {name} has no caption")
    return problems


def screen_views(slug: str, screens: list, shots: Path) -> list[dict]:
    out = []
    for s in screens:
        s = dct(s)
        name = s.get("file")
        path = shots / slug / str(name)
        if not isinstance(name, str) or not FILE.match(name) or not path.is_file() or s.get("kind") not in KINDS:
            continue
        with Image.open(path) as img:
            w, h = img.size
        stem = name.rsplit(".", 1)[0]
        out.append({
            "file": name, "src": f"/shots/{slug}/{name}", "thumb": f"/shots/{slug}/t-{stem}.webp",
            "w": w, "h": h, "tall": h > w * 1.25,
            "caption": text(s.get("caption")), "kind": s["kind"], "kind_label": KINDS[s["kind"]],
            "real": s["kind"] in REAL_KINDS, "source": url(s.get("source")), "captured": text(s.get("captured")),
            "slug": slug,
        })
    return out


def tool_view(raw: dict, run: dict | None, social: dict | None, shots: Path) -> dict:
    slug = raw["slug"]
    maker = dct(raw.get("maker"))
    backing = dct(raw.get("backing"))
    tech = dct(raw.get("technology"))
    pop = dct(raw.get("popularity"))
    tr = dct(raw.get("transparency"))
    try_it = dct(tr.get("try_it"))
    pricing = dct(raw.get("pricing"))

    signals = []
    for s in lst(pop.get("signals")):
        s = dct(s)
        if text(s.get("metric")) and text(s.get("value")):
            signals.append({"metric": text(s["metric"]), "value": text(s["value"]), "as_of": text(s.get("as_of")),
                            "source": url(s.get("source")), "note": text(s.get("note"))})

    people = []
    for p in lst(raw.get("people")):
        p = dct(p)
        if text(p.get("name")):
            people.append({"name": text(p["name"]), "role": text(p.get("role")), "from": text(p.get("from")),
                           "x": url(p.get("x")), "x_handle": handle_of(p.get("x")),
                           "linkedin": url(p.get("linkedin")), "source": url(p.get("source"))})

    rounds = []
    for r in lst(backing.get("rounds")):
        r = dct(r)
        if text(r.get("what")):
            rounds.append({"date": text(r.get("date")), "what": text(r["what"]), "led_by": text(r.get("led_by")),
                           "source": url(r.get("source"))})

    run = dct(run)
    run_screens = screen_views(slug, lst(run.get("screens")), shots)
    own_screens = screen_views(slug, lst(raw.get("screens")), shots)
    # Our own run leads the page when it worked. A run that failed goes after the maker's screens.
    screens = run_screens + own_screens if dct(run).get("ran") is not False else own_screens + run_screens
    run_view = None
    if run:
        run_view = {"attempted": bool(run.get("attempted")), "ran": bool(run.get("ran")), "summary": text(run.get("summary")),
                    "steps": [text(x) for x in lst(run.get("steps")) if text(x)], "log_used": text(run.get("log_used")),
                    "version": text(run.get("version")), "blockers": [text(x) for x in lst(run.get("blockers")) if text(x)],
                    "screens": len(run_screens)}

    social = dct(social)
    reddit, hn, x = dct(social.get("reddit")), dct(social.get("hn")), dct(social.get("x"))

    def top(rows):
        out = []
        for r in lst(rows)[:3]:
            r = dct(r)
            if text(r.get("title")):
                out.append({"title": text(r["title"]), "url": url(r.get("url")), "score": text(r.get("score") or r.get("points")),
                            "where": text(r.get("subreddit")), "date": text(r.get("date"))})
        return out

    social_view = None
    if social:
        social_view = {
            "reddit_posts": reddit.get("posts_last_year") if isinstance(reddit.get("posts_last_year"), int) else None,
            "reddit_read": text(reddit.get("read")), "reddit_top": top(reddit.get("top")), "reddit_query": text(reddit.get("query")),
            "hn_stories": hn.get("stories") if isinstance(hn.get("stories"), int) else None, "hn_top": top(hn.get("top")),
            "x_handle": text(x.get("handle")), "x_followers": x.get("followers") if isinstance(x.get("followers"), int) else None,
            "last30": text(social.get("last30")),
            "last30_sources": [u for u in lst(social.get("last30_sources")) if is_url(u)],
        }

    grade = tr.get("grade") if tr.get("grade") in GRADES else "D"
    tier = pop.get("tier") if pop.get("tier") in TIERS else 4
    kinds: dict[str, int] = {}
    for s in screens:
        kinds[s["kind"]] = kinds.get(s["kind"], 0) + 1
    x_followers = (social_view or {}).get("x_followers")
    return {
        "slug": slug, "name": text(raw.get("name")) or slug, "product": text(raw.get("product")),
        "group": raw.get("group") if raw.get("group") in GROUP_LABEL else "independent",
        "group_label": GROUP_LABEL.get(raw.get("group"), "Independents"),
        "kind": text(raw.get("kind")), "licence": text(raw.get("licence")), "website": url(raw.get("website")),
        "one_line": text(raw.get("one_line")),
        "apart": points(raw.get("what_sets_it_apart")), "weak": points(raw.get("weak_spots")),
        "maker": {"company": text(maker.get("company")), "hq": text(maker.get("hq")), "place": place(maker.get("hq")), "founded": text(maker.get("founded")),
                  "status": text(maker.get("status")), "employees": fact(maker.get("employees")), "source": url(maker.get("source"))},
        "people": people,
        "backing": {"summary": text(backing.get("summary")), "total_raised": text(backing.get("total_raised")),
                    "last_valuation": text(backing.get("last_valuation")),
                    "investors": [text(i) for i in lst(backing.get("investors")) if text(i)],
                    "rounds": rounds, "source": url(backing.get("source"))},
        "users": fact(raw.get("users")),
        "customers": [{"name": text(dct(c).get("name") if isinstance(c, dict) else c),
                       "source": url(dct(c).get("source")) if isinstance(c, dict) else None}
                      for c in lst(raw.get("customers")) if text(dct(c).get("name") if isinstance(c, dict) else c)],
        "conferences": [{"name": text(dct(c).get("name")), "where": text(dct(c).get("where")), "when": text(dct(c).get("when")),
                         "source": url(dct(c).get("source"))} for c in lst(raw.get("conferences")) if text(dct(c).get("name"))],
        "pricing": {"public": pricing.get("public") if isinstance(pricing.get("public"), bool) else None,
                    "summary": text(pricing.get("summary")), "source": url(pricing.get("source"))},
        "technology": {"summary": text(tech.get("summary")), "object_centric": text(tech.get("object_centric")),
                       "ai": text(tech.get("ai")), "deployment": text(tech.get("deployment")), "source": url(tech.get("source"))},
        "analysts": [{"report": text(dct(a).get("report")), "placement": text(dct(a).get("placement")),
                      "basis": text(dct(a).get("basis")), "source": url(dct(a).get("source"))}
                     for a in lst(raw.get("analysts")) if text(dct(a).get("report"))],
        "tier": tier, "tier_label": TIERS[tier], "tier_reason": text(pop.get("tier_reason")), "signals": signals,
        "grade": grade, "grade_label": GRADES[grade][0], "grade_reason": text(tr.get("reason")),
        "source_code": url(tr.get("source_code")),
        "try_it": {"how": text(try_it.get("how")), "url": url(try_it.get("url")),
                   "needs_sales": try_it.get("needs_sales") if isinstance(try_it.get("needs_sales"), bool) else None},
        "docs_public": tr.get("docs_public") if isinstance(tr.get("docs_public"), bool) else None,
        "pricing_public": tr.get("pricing_public") if isinstance(tr.get("pricing_public"), bool) else None,
        "screens": screens, "lead": screens[0] if screens else None,
        "real_screens": sum(1 for s in screens if s["real"]), "screen_kinds": [(KIND_COUNT[k], n) for k, n in kinds.items()],
        "run": run_view, "social": social_view,
        "lessons": [text(x) for x in lst(raw.get("lessons_for_us")) if text(x)],
        "gaps": [text(x) for x in lst(raw.get("open_gaps")) if text(x)],
        "sources": [{"label": text(dct(s).get("label")) or "Source", "url": url(dct(s).get("url"))}
                    for s in lst(raw.get("sources")) if url(dct(s).get("url"))],
        # The columns of the comparison table.
        "col": {
            "stars": signal_value(signals, "github stars"),
            "downloads": signal_value(signals, "pypi downloads", "cran downloads", "npm downloads", "crates.io downloads"),
            "linkedin": signal_value(signals, "linkedin followers"),
            "x": f"{x_followers:,}" if x_followers else signal_value(signals, "x followers"),
            "reviews": signal_value(signals, "g2 "),
            "gartner": signal_value(signals, "gartner peer"),
            "reddit": (social_view or {}).get("reddit_posts"),
            "hn": (social_view or {}).get("hn_stories"),
        },
    }


def load_tools(content: Path, shots: Path) -> tuple[list[dict], list[str]]:
    """Every tool, shaped for the pages, with the problems found on the way."""
    folder = content / "tools"
    if not folder.is_dir():
        return [], []
    tools, problems = [], []
    try:
        social = dct(load_json(content / "tools-social.json"))
    except ValueError as err:
        social = {}
        problems.append(f"tools-social.json: not valid JSON ({err})")
    for path in sorted(folder.glob("*.json")):
        if path.name.endswith(".run.json"):
            continue
        try:
            raw = json.loads(path.read_text())
        except ValueError as err:
            problems.append(f"tools/{path.name}: not valid JSON ({err})")
            continue
        found = check_tool(path, raw, shots)
        problems += found
        if any("slug must match" in p for p in found):
            continue
        run = None
        run_path = folder / f"{raw['slug']}.run.json"
        if run_path.exists():
            try:
                run = json.loads(run_path.read_text())
                problems += check_screens(f"tools/{run_path.name}", raw["slug"], lst(dct(run).get("screens")), shots)
            except ValueError as err:
                problems.append(f"tools/{run_path.name}: not valid JSON ({err})")
        tools.append(tool_view(raw, run, social.get(raw["slug"]), shots))
        listed = {dct(s).get("file") for s in lst(raw.get("screens")) + lst(dct(run).get("screens"))}
        folder_of = shots / raw["slug"]
        for f in sorted(folder_of.iterdir()) if folder_of.is_dir() else []:
            if FILE.match(f.name) and not f.name.startswith("t-") and f.name not in listed:
                problems.append(f"shots/{raw['slug']}/{f.name}: no tool or run file names this screenshot")
    slugs = {t["slug"] for t in tools}
    for path in sorted(folder.glob("*.run.json")):
        if path.name[: -len(".run.json")] not in slugs:
            problems.append(f"tools/{path.name}: no tool file for this run")
    for d in sorted(shots.iterdir()) if shots.is_dir() else []:
        if d.is_dir() and d.name not in slugs:
            problems.append(f"shots/{d.name}/: no tool file for this folder")
    tools.sort(key=lambda t: (t["tier"], t["name"].lower()))
    return tools, problems


def check_section(content: Path, tools: list[dict]) -> list[str]:
    """Problems in the files the index, features and looks pages are built from."""
    screens = {t["slug"]: {s["file"] for s in t["screens"]} for t in tools}
    problems, loaded = [], {}
    for name in ("tools.json", "tools-features.json", "tools-looks.json"):
        path = content / name
        if not path.exists():
            problems.append(f"{name}: no content file")
            continue
        try:
            loaded[name] = json.loads(path.read_text())
        except ValueError as err:
            problems.append(f"{name}: not valid JSON ({err})")
            continue
        if not isinstance(loaded[name], dict):
            problems.append(f"{name}: the root must be an object")
            loaded[name] = {}

    def check_shot(where, slug, file):
        if slug not in screens:
            problems.append(f"{where}: {slug!r} is not a tool")
        elif file not in screens[slug]:
            problems.append(f"{where}: {file!r} is not a screen of {slug}")

    feats = loaded.get("tools-features.json")
    if feats is not None:
        rows = [dct(f) for f in lst(feats.get("features"))]
        if not any(text(f.get("name")) for f in rows):
            problems.append("tools-features.json: no features")
        ids = {f.get("id") for f in rows}
        for f in rows:
            where = f"tools-features.json: feature {f.get('id')!r}"
            if not isinstance(f.get("id"), str) or not re.fullmatch(r"[a-z0-9-]+", f["id"]):
                problems.append(f"{where}: id must be lower-case letters, digits and hyphens")
            for ref in lst(f.get("screens")):
                check_shot(where, dct(ref).get("slug"), dct(ref).get("file"))
        for c in lst(feats.get("complaints")):
            for slug in lst(dct(c).get("which_tools")):
                if slug not in screens:
                    problems.append(f"tools-features.json: complaint {dct(c).get('name')!r}: {slug!r} is not a tool")
        for o in lst(feats.get("build_order")):
            for fid in lst(dct(o).get("features")):
                if fid not in ids:
                    problems.append(f"tools-features.json: build order {dct(o).get('name')!r}: {fid!r} is not a feature")

    looks = loaded.get("tools-looks.json")
    if looks is not None:
        if not lst(looks.get("ranking")):
            problems.append("tools-looks.json: no ranking")
        for row in lst(looks.get("ranking")):
            row = dct(row)
            where = f"tools-looks.json: ranking {row.get('slug')!r}"
            if row.get("slug") not in screens:
                problems.append(f"{where}: not a tool")
                continue
            if isinstance(row.get("score"), bool) or not isinstance(row.get("score"), (int, float)):
                problems.append(f"{where}: score must be a number")
            if row.get("best_screen") is not None:
                check_shot(where, row["slug"], row["best_screen"])
        for n in lst(looks.get("not_judged")):
            if dct(n).get("slug") not in screens:
                problems.append(f"tools-looks.json: not_judged {dct(n).get('slug')!r} is not a tool")
    return problems


def section_view(content: Path, tools: list[dict]) -> dict:
    """The index, the features ranking and the looks ranking, joined to the tools."""
    by_slug = {t["slug"]: t for t in tools}
    ix = dct(load_json(content / "tools.json"))
    social = dct(load_json(content / "tools-social.json"))
    field = dct(social.get("_field"))

    def tool_ref(slug):
        t = by_slug.get(slug)
        return {"slug": t["slug"], "name": t["name"]} if t else None

    def shot_ref(ref):
        ref = dct(ref)
        t = by_slug.get(ref.get("slug"))
        if not t:
            return None
        for s in t["screens"]:
            if s["file"] == ref.get("file"):
                return {**s, "tool": t["name"], "why": text(ref.get("why"))}
        return None

    def quotes(rows):
        out = []
        for q in lst(rows):
            q = dct(q)
            if text(q.get("text")):
                out.append({"text": text(q["text"]), "tool": tool_ref(q.get("tool")), "tool_name": text(q.get("tool")),
                            "site": text(q.get("site")), "url": url(q.get("url")), "date": text(q.get("date"))})
        return out

    feats_raw = dct(load_json(content / "tools-features.json"))
    features = []
    for f in lst(feats_raw.get("features")):
        f = dct(f)
        if not text(f.get("name")):
            continue
        best = []
        for b in lst(f.get("who_does_it_best")):
            b = dct(b)
            best.append({"tool": tool_ref(b.get("slug")), "name": text(b.get("slug")), "why": text(b.get("why")), "source": url(b.get("source"))})
        features.append({
            "rank": len(features) + 1, "id": re.sub(r"[^a-z0-9-]", "", str(f.get("id") or "").lower()) or f"f{len(features) + 1}",
            "name": text(f["name"]), "what": text(f.get("what_it_is")), "why": text(f.get("why_users_value_it")),
            "praise": f.get("praise_mentions") if isinstance(f.get("praise_mentions"), int) else None,
            "complaints": f.get("complaint_mentions") if isinstance(f.get("complaint_mentions"), int) else None,
            "survey": text(f.get("survey_support")), "quotes": quotes(f.get("quotes")), "status": text(f.get("status")),
            "best": best, "advice": text(f.get("advice")),
            "screens": [s for s in (shot_ref(r) for r in lst(f.get("screens"))) if s],
        })
    top_praise = max([f["praise"] or 0 for f in features] or [0])
    for f in features:
        f["share"] = round(100 * (f["praise"] or 0) / top_praise) if top_praise else 0
    complaints = []
    for c in lst(feats_raw.get("complaints")):
        c = dct(c)
        if text(c.get("name")):
            complaints.append({"rank": len(complaints) + 1, "name": text(c["name"]),
                               "mentions": c.get("mentions") if isinstance(c.get("mentions"), int) else None,
                               "say": text(c.get("what_users_say")), "quotes": quotes(c.get("quotes")),
                               "tools": [r for r in (tool_ref(s) for s in lst(c.get("which_tools"))) if r],
                               "opening": text(c.get("opening_for_us"))})
    sample = dct(feats_raw.get("sample"))
    feature_view = {
        "features": features, "complaints": complaints, "method": text(feats_raw.get("method")),
        "reviews_read": sample.get("reviews_read") if isinstance(sample.get("reviews_read"), int) else None,
        "by_site": [(k, v) for k, v in dct(sample.get("by_site")).items() if isinstance(v, int) and v],
        "threads": sample.get("reddit_threads_read") if isinstance(sample.get("reddit_threads_read"), int) else None,
        "surveys": [{"name": text(dct(s).get("name")), "year": text(dct(s).get("year")), "n": text(dct(s).get("n")), "url": url(dct(s).get("url"))}
                    for s in lst(sample.get("surveys")) if text(dct(s).get("name"))],
        "sources": [{"label": text(dct(s).get("label")) or "Source", "url": url(dct(s).get("url"))}
                    for s in lst(feats_raw.get("sources")) if url(dct(s).get("url"))],
        "unreached": [text(x) for x in lst(feats_raw.get("could_not_reach")) if text(x)],
        "order": [{"name": text(dct(o).get("name")), "why": text(dct(o).get("why")),
                   "features": [f for f in features if f["id"] in lst(dct(o).get("features"))]}
                  for o in lst(feats_raw.get("build_order")) if text(dct(o).get("name"))],
    } if features else None

    looks_raw = dct(load_json(content / "tools-looks.json"))
    ranked = []
    for row in lst(looks_raw.get("ranking")):
        row = dct(row)
        t = by_slug.get(row.get("slug"))
        if not t or not isinstance(row.get("score"), (int, float)):
            continue
        ranked.append({
            "tool": t, "score": float(row["score"]), "verdict": text(row.get("verdict")),
            "strengths": [text(x) for x in lst(row.get("strengths")) if text(x)],
            "flaws": [text(x) for x in lst(row.get("flaws")) if text(x)],
            "judges": [{"name": text(dct(j).get("judge")), "score": text(dct(j).get("score")), "note": text(dct(j).get("note"))}
                       for j in lst(row.get("judges")) if text(dct(j).get("judge"))],
            "screen": shot_ref({"slug": t["slug"], "file": row.get("best_screen")}) or t["lead"],
            "basis": text(row.get("basis")),
        })
    ranked.sort(key=lambda r: -r["score"])
    for i, r in enumerate(ranked, 1):
        r["rank"] = i
    looks_view = {
        "ranking": ranked, "method": text(looks_raw.get("method")), "criteria": [
            {"name": text(dct(c).get("name")), "what": text(dct(c).get("what"))} for c in lst(looks_raw.get("criteria")) if text(dct(c).get("name"))],
        "not_judged": [{"tool": tool_ref(dct(n).get("slug")), "why": text(dct(n).get("why"))}
                       for n in lst(looks_raw.get("not_judged")) if tool_ref(dct(n).get("slug"))],
        "lessons": [text(x) for x in lst(looks_raw.get("lessons")) if text(x)],
    } if ranked else None

    groups = []
    for key, label, blurb in GROUPS:
        members = [t for t in tools if t["group"] == key]
        if members:
            groups.append({"key": key, "label": label, "blurb": blurb, "tools": members})
    grades = [{"grade": g, "label": GRADES[g][0], "meaning": GRADES[g][1], "tools": [t for t in tools if t["grade"] == g]} for g in GRADES]

    def claims(rows):
        out = []
        for r in lst(rows):
            r = dct(r)
            if text(r.get("claim")):
                out.append({"claim": text(r["claim"]), "detail": text(r.get("detail") or r.get("evidence")),
                            "tools": [x for x in (tool_ref(s) for s in lst(r.get("tools"))) if x]})
        return out

    return {
        "headline": text(ix.get("headline")) or "The process-mining tools, and what each one lets you see",
        "lede": text(ix.get("lede")),
        "summary": [text(p) for p in lst(ix.get("summary")) if text(p)],
        "findings": claims(ix.get("findings")), "for_us": claims(ix.get("for_us")),
        "left_out": [{"name": text(dct(x).get("name")), "why": text(dct(x).get("why")), "url": url(dct(x).get("url"))}
                     for x in lst(ix.get("left_out")) if text(dct(x).get("name"))],
        "method": [text(p) for p in lst(ix.get("method")) if text(p)],
        "researched": text(ix.get("researched")),
        "groups": groups, "grades": grades, "tools": tools,
        "counts": {"tools": len(tools), "screens": sum(len(t["screens"]) for t in tools),
                   "real": sum(t["real_screens"] for t in tools), "ran": sum(1 for t in tools if t["run"] and t["run"]["ran"]),
                   "none": sum(1 for t in tools if t["real_screens"] == 0)},
        "field": {"subreddit": text(dct(field.get("subreddit")).get("name")),
                  "subscribers": text(dct(field.get("subreddit")).get("subscribers")),
                  "read": text(field.get("read")), "method": text(field.get("method"))} if field else None,
        "features": feature_view, "looks": looks_view,
    }


def copy_shots(tools: list[dict], shots: Path, dist: Path) -> int:
    """Copy every screenshot a page uses into dist/shots, with a small copy for lists. Returns the bytes written."""
    total = 0
    for t in tools:
        for s in t["screens"]:
            src = shots / t["slug"] / s["file"]
            out = dist / "shots" / t["slug"]
            out.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(src, out / s["file"])
            total += src.stat().st_size
            thumb = out / Path(s["thumb"]).name
            with Image.open(src) as img:
                img = img.convert("RGB")
                img = img.resize((THUMB_W, max(1, round(img.height * THUMB_W / img.width))), Image.LANCZOS)
                img = img.crop((0, 0, THUMB_W, min(img.height, round(THUMB_W * 0.75))))
                img.save(thumb, "WEBP", quality=72, method=6)
            total += thumb.stat().st_size
    return total
