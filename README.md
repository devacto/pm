# pm: process mining with AI agents

This repo is a training ground for using Claude agents in process mining competitions, aimed at the ICPM 2027 Hackathon and the BPI Challenge 2027.

```bash
uv sync
uv run pm-fetch      # download all BPI Challenge 2011-2020 logs and benchmark reports (~1.6 GB)
uv run pm-profile    # convert logs to Parquet and compute per-log statistics
```

- [catalog/README.md](catalog/README.md) lists every challenge with its questions, its logs and the reports that won.
- [CLAUDE.md](CLAUDE.md) covers layout, conventions and deadlines.

Third-party material:
- The `diagram-design` skill is vendored under MIT, © 2025 Cathryn Lavery.
- The datasets come from 4TU.ResearchData, under each dataset's own license.
- Benchmark reports belong to their authors. They are downloaded locally and are never committed.
