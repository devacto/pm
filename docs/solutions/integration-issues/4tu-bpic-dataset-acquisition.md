---
title: Downloading BPI Challenge logs and reports from 4TU.ResearchData and the old BPI site
date: 2026-12-09
category: integration-issues
module: data acquisition (src/pm/fetch.py, scripts/build_catalog.py)
problem_type: integration_issue
component: tooling
symptoms:
  - "4TU API search `v2/articles?search_for=BPI Challenge` returns [] for every query"
  - "parallel downloads from data.4tu.nl fail with HTTP 429 Too Many Requests"
  - "several files named README.txt or DATA.xml in one year would overwrite each other"
  - "www.win.tue.nl/bpi challenge pages and report PDFs return HTTP 500 or 404"
root_cause: wrong_api
resolution_type: code_fix
severity: medium
tags: [4tu, bpi-challenge, datasets, rate-limit, wayback-machine, doi, event-logs]
---

# Downloading BPI Challenge logs and reports from 4TU.ResearchData and the old BPI site

## Problem
To benchmark agents we need every BPI Challenge log (2011–2020) and the reports that won. The data lives on 4TU.ResearchData and the reports on a mix of old university sites. A naive scrape-and-download loses files, gets rate-limited, or overwrites files with the same name.

## Symptoms
- `curl "https://data.4tu.nl/v2/articles?search_for=..."` returns `[]`. The POST search is flaky.
- 9 of 69 files failed with `429 Too Many Requests` when 4 threads downloaded at once.
- Each BPIC 2020 sub-log ships its own `README.txt`, and each 2017/2018 dataset its own `DATA.xml`, so files would collide.
- BPIC 2015 datasets list `DATA1.xml` with exactly the same byte size as the `.xes`. It is a duplicate, and downloading it doubles ~200 MB.
- `www.win.tue.nl/bpi/doku.php?id=YYYY:challenge` returns 500, and `_media` PDF paths return 404.

## What Didn't Work
- Searching 4TU by title (`search_for`) never returns anything.
- Trusting PDF links from a single listing. The tf-pm.org BPIC 2019 page swaps the student and non-student winner PDFs. Reading the first pages showed that the ICPM 2019 page has the correct mapping.

## Solution
1. **Find 4TU records by DOI, not by search.** `curl -sL -o /dev/null -w '%{url_effective}' https://doi.org/<doi>` resolves to `data.4tu.nl/datasets/<uuid>/<version>`. Then `GET https://data.4tu.nl/v2/articles/<uuid>/files` returns `name`, `size` and `download_url` for each file.
2. **Back off on 429 and honour `Retry-After`.** Use 2 workers by default (`src/pm/fetch.py`):
   ```python
   for attempt in range(7):
       with requests.get(url, headers=UA, stream=True, timeout=60) as r:
           if r.status_code in (429, 502, 503, 504) and attempt < 6:
               ra = r.headers.get("Retry-After", "")
               time.sleep(int(ra) if ra.isdigit() else min(10 * 2**attempt, 300))
               continue
           ...
   ```
3. **Store each dataset in its own folder:** `data/raw/bpic<year>/<dataset-slug>/<file>`.
4. **Mark files to skip in the catalog instead of deleting them** (`scripts/build_catalog.py`). Each skipped file carries a `skip_reason`, so provenance is kept. Skipped: mirrors, unverified third-party hosts (the BPIC 2018 Dropbox document logs), uncompressed copies of a `.zip`, and `DATA*.xml` whose size equals a sibling file.
5. **Verify every download.** The size must match 4TU's `size`, a report must start with `%PDF`, and the sha256 is recorded in `data/MANIFEST.json` and `benchmarks/reports/MANIFEST.json`.
6. **Old challenge pages:** use `ais.win.tue.nl/bpi/<year>/challenge.html` (2017, 2018) or `web.archive.org` copies of `win.tue.nl/bpi` (2011–2016). Wayback is slow (~10 min for ~40 PDFs), so run that fetch in the background.

## Why This Works
4TU's DOI resolver and `/v2/articles/<uuid>/files` are stable, while its search index is not. The 429s come from bursts, not from total volume, so serial retries with backoff finish everything. Because the catalog keeps skipped files and their reasons, a later rebuild does not silently drop a file that once looked like a duplicate.

## Prevention
- `catalog/sources/*.json` holds the source records, and `catalog/bpic.json` is built from them and never hand-edited. Add new data (for example `catalog/sources/extras.json`, which adds the BPIC 2017 OCEL log) and rebuild with `python3 -I scripts/build_catalog.py catalog/sources/bpic_2011_2015.json catalog/sources/bpic_2016_2020.json catalog/sources/extras.json`.
- Re-running `uv run pm-fetch` is idempotent: cached files with the right size are skipped. Use it to resume after failures.
- Known gaps, so nobody searches again: the 2011 3rd-place report is a ZIP, not a PDF. Two gaps recorded here earlier were closed on 13 Dec 2026: the BPIC 2020 winning reports are on the ICPM 2020 site (`icpmconference.org/2020/wp-content/uploads/sites/4/2020/10/ICPM_2020_paper_148.pdf` and `..._paper_44.pdf`, linked from the awards page), and the 2016 winners (Van der Ham; Dadashnia et al.) are named in the IEEE Task Force press release of 30 Sep 2016, which survives only on the Wayback Machine and assigns no categories. The DFKI 2020 report returns 403.

## Related Issues
- [pm4py XES to Parquet conversion pitfalls](../runtime-errors/pm4py-xes-to-parquet-mixed-types.md)
