"""Merge research JSON files into catalog/bpic.json (the fetcher's source of truth).

Normalisation:
  * each dataset gets a `slug`, and its files are stored under data/raw/bpic<year>/<slug>/
  * mirror links, unverified third-party links and uncompressed copies of a zipped file get `skip: true`
    (kept in the catalog for provenance)
  * reports get a stable `slug` (category or author + title)

Usage: python3 -I scripts/build_catalog.py catalog/sources/*.json
(extras.json must come last: its extra_datasets are appended to years from the other files)
"""

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def slugify(text, maxlen=48):
    s = re.sub(r"[^a-z0-9]+", "-", (text or "").lower()).strip("-")
    return s[:maxlen].rstrip("-") or "x"


def normalise_year(y):
    for ds in y.get("datasets", []):
        ds["slug"] = ds.get("slug") or slugify(ds.get("name") or ds.get("doi"))
        names = {f.get("name") for f in ds.get("files", [])}
        for f in ds.get("files", []):
            url, name = f.get("url") or "", f.get("name") or ""
            reasons = []
            if "mirror" in name.lower() or (url and "data.4tu.nl" not in url and not url.endswith((".zip", ".gz", ".xes", ".csv", ".pdf", ".txt", ".xml"))):
                reasons.append("mirror or non-4TU link")
            if "mirror" in name.lower():
                reasons.append("mirror")
            if "dropbox.com" in url:
                reasons.append("third-party host, unverified")
            if name + ".zip" in names:
                reasons.append("uncompressed copy of a zipped file")
            if not url:
                reasons.append("no url")
            same_size = [g for g in ds.get("files", []) if g is not f and g.get("size_bytes") == f.get("size_bytes") and f.get("size_bytes")]
            if name.upper().startswith("DATA") and name.endswith(".xml") and same_size:
                reasons.append(f"duplicate of {same_size[0].get('name')} (4TU packaging quirk)")
            if reasons:
                f["skip"] = True
                f["skip_reason"] = "; ".join(dict.fromkeys(reasons))
            f["name"] = re.sub(r"\s*\(.*\)$", "", name).strip() or slugify(url)
    for kind in ("winners", "other_reports"):
        seen = set()
        for i, r in enumerate(y.get(kind, [])):
            authors = r.get("authors")
            first = (authors[0] if isinstance(authors, list) and authors else authors or r.get("team") or "")
            first = first.split(",")[0].split()[-1] if first.strip() else f"r{i}"
            base = slugify(f"{r.get('category', '') if kind == 'winners' else ''}-{first}-{r.get('title', '')}", 64)
            slug = base
            while slug in seen:
                slug = f"{base}-{i}"
            slug = r.get("slug") or slug  # a source may pin the file name already on disk
            seen.add(slug)
            r["slug"] = slug
    return y


def main(paths):
    years, extras = {}, {}
    for p in paths:
        d = json.loads(Path(p).read_text())
        for y in d.get("years", []):
            years[y["year"]] = normalise_year(y)
        for year, dss in d.get("extra_datasets", {}).items():
            years.setdefault(int(year), {"year": int(year), "datasets": []})["datasets"].extend(dss)
        for k, v in d.items():
            if k not in ("years", "extra_datasets"):
                extras[k] = v
    years = {k: normalise_year(v) for k, v in years.items()}
    out = {
        "about": "BPI Challenge datasets and benchmark reports. Built by scripts/build_catalog.py; fetched by `uv run pm-fetch`.",
        "years": [years[k] for k in sorted(years)],
        **extras,
    }
    dest = ROOT / "catalog" / "bpic.json"
    dest.parent.mkdir(exist_ok=True)
    dest.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(f"wrote {dest.relative_to(ROOT)}: {len(out['years'])} years")


if __name__ == "__main__":
    main(sys.argv[1:])
