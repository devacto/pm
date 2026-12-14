# Future Idea: Benchmark AI Agents on BPI Challenges (2011–2020) with AgentEnv

> Superseded on 14 Dec 2026 by `2026-12-14-model-benchmark-plan.md`, which says why AgentEnv was set aside. Kept for the record.

Saved from our 2026-12-13/14 discussion to pick up in a separate thread once the command centre is finished.

## Goal

Turn the 10 past BPI Challenges (2011–2020) into a reproducible benchmark suite to test, compare, and improve AI agents before the **ICPM 2027 Hackathon** and **BPI Challenge 2027** (OCEL 2.0).

## Proposed Architecture

- **Harness:** [Scale AI AgentEnv Framework](https://www.agentenvframework.com/) (`scaleapi/agentenv-framework`, installed via `uv tool install agentenv-framework`).
- **Artifacts:** Versioned BPIC 2011–2020 datasets (using the normalized Parquet files from `data/interim/` and/or private S3 copies) mounted read-only into each task environment.
- **Sandbox Container (Docker):**
  - Python + `pm4py` (DFGs, Inductive/Heuristics Miner, conformance/alignments, OCEL 2.0)
  - `duckdb` / `polars` / `pandas` / `scikit-learn` (fast querying + ML)
  - **ProM headless CLI** (`org.processmining.contexts.cli.CLI -f script.txt`) for ProM-only plug-ins (e.g., Concept Drift, ActiTraC, LTL Checker, Trace Alignment)
  - Optional local MCP server exposing high-level `pm4py` + ProM CLI tools
- **Tasks & Grading:**
  - One AgentEnv task per BPIC year (starting with 2–3 representative years, e.g. 2012, 2017, 2019).
  - Prompts use the original challenge questions from `catalog/bpic.json`.
  - Rubric compares agent outputs against the winning reports (business questions answered, quantitative accuracy/baselines, evidence quality, and actionable recommendations).

## Why Not GUI Driving (Disco / ProM GUI)?

- ProM has a headless CLI and `pm4py` covers most ProM/Disco algorithms natively in Python, making CLI/code execution far faster, cheaper, and more reproducible than Computer-Use GUI clicking.
- Keep Fluxicon Disco for human visual exploration; only add a Computer-Use (CUA / Lume) environment if we specifically want to test GUI-based agent workflows later.

## Starting Point for the New Thread

1. Pick 1 pilot challenge (e.g., BPIC 2012 or BPIC 2017) and build the base Docker image (`pm4py` + `duckdb` + `polars` + ProM CLI).
2. Wire it into an AgentEnv environment + artifact definition.
3. Run 2–3 models/agents on the pilot task and compare outputs against the winning report.
