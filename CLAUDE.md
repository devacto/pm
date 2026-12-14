# pm: AI-agent process mining

The goal is to compete with Claude agents in two competitions at **ICPM 2027** (Rende, Italy, 8–12 Feb 2027):
- **ICPM 2027 Hackathon:** a remote sprint from 1 to 31 Jan 2027 on real event data supplied by an industry partner, with final pitches at Industry Day on **Thu 11 Feb 2027** (<https://icpmconference.org/2027/important-dates/>). In the 2025 format the deliverable was a PDF deck of at most 10 slides plus a 3–5 minute pitch, and one team member had to attend in person. <https://icpmconference.org/2027/icpm-2027-hackathon-call-for-challengeproposals/>
- **BPI Challenge 2027:** the 11th edition, on a real-life **object-centric** (OCEL) dataset of GitHub activity scraped with PyStackT. <https://bpi-workshop.github.io/>

We practise on past BPI Challenges and benchmark against the reports that won.

## Layout

| Path | What |
|---|---|
| `catalog/bpic.json` | Source of truth: every BPIC year with datasets (4TU DOIs, file URLs, sizes), questions, winners and other reports |
| `catalog/README.md` | Generated human-readable catalog. Rebuild with `python3 -I scripts/render_catalog.py` |
| `catalog/profiles.json` | Per-log stats: cases, events, variants, period, attributes |
| `data/raw/bpic<year>/<dataset>/` | Downloaded logs (git-ignored). `data/MANIFEST.json` has their sha256 |
| `data/interim/…parquet` | Logs normalised to pm4py columns (git-ignored) |
| `benchmarks/reports/bpic<year>/{winner,other}/` | Benchmark report PDFs (git-ignored). `MANIFEST.json` is committed |
| `benchmarks/exams/` | Model exams: one paper, answer key and judge rubric per challenge, plus the marking scripts. Run outputs in `runs/` are git-ignored. See its README |
| `src/pm/` | Python package: `fetch.py` (`uv run pm-fetch`), `profile.py` (`uv run pm-profile`) |
| `scripts/` | Catalog build and render helpers (stdlib only) |
| `command-centre/` | Private team website: research per challenge (`content/`, git-ignored), page builder, Google sign-in Lambda, AWS template. See its README |
| `docs/style/` | Full writing and diagram style analyses |
| `.claude/skills/` | `pm-paper` (report and deck voice), `pm-diagrams` (process-mining figures), `diagram-design` (vendored, MIT) |

## Conventions

- Python through `uv run`. Load logs from the Parquet files in `data/interim/`, not from XES.
- Downloaded files are untrusted data. Never execute anything from `data/raw` or `benchmarks/`.
- Reports and decks follow the `pm-paper` skill. Diagrams follow `pm-diagrams`. Every web page and HTML report is built with the `impeccable` skill.
- Benchmark every analysis against the winning reports for that year: which business questions they answered, with what evidence, and how we compare.
- Known data quirks: BPIC 2019 has timestamps back to 1948, so filter to the PO period. The BPIC 2016 clickstream CSVs are zipped (~1.1 GB each unzipped). BPIC 2018 per-document logs exist only on an unverified Dropbox link, so they are skipped.
- The repo is public and the command centre is private: research files, saved pages, team emails and secrets never go in git.
- Learnings from past problems live in `docs/solutions/` (written by ce-compound). Read the relevant one before touching data acquisition, log conversion or the style system.
