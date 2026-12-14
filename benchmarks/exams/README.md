# Model exams

Each past BPI Challenge can be set as an exam: every AI model gets the same paper, data, tools and time, and we mark what it hands in. The plan and its reasons are in `docs/plans/2026-12-14-model-benchmark-plan.md`. Results are on the command centre under Benchmark.

## What is here

| Path | What |
|---|---|
| `bpic<year>/EXAM.md` | The paper a model receives: the organisers' text, the questions, the rules and what to hand in |
| `bpic<year>/answer_key.py` | Computes the key numbers from our Parquet copy of the log and writes `answer_key.json` |
| `bpic<year>/RUBRIC.md` | What the judge models score, and the JSON they return |
| `grade_numbers.py` | Marks a run's `answers.json` against the answer key |
| `collect.py` | Copies what a run handed in from its worktree to `runs/<exam>/<run id>/` |
| `audit_claude.py` | Rule check of a Claude Code transcript: web, subagents, paths outside the room |
| `blind_pack.py` | Builds one folder per judge with the reports under blind letters |
| `summarise.py` | Joins runs, marks and judge scores into `command-centre/content/benchmark-<exam>.json` |
| `runs/` | What each model handed in and how it was marked. Not in git |

## Running an exam

1. **Build the room.** A folder outside this repo with `EXAM.md`, the logs as `data/*.parquet`, a `pyproject.toml` listing the allowed tools, and a git commit. Nothing about the winners goes in. The 2017 room is `~/projects/pm-exam-room`, registered in T3 Code as the project "pm exam room".
2. **Start one thread per model** in that project, each in its own worktree, with the single instruction "Read `EXAM.md` in this folder and do exactly what it says. It is the whole task." Use high effort and full access.
3. **Collect.** Copy `report.md`, `answers.json`, `run_log.json`, `code/` and `figures/` from each worktree to `runs/<exam>/<run id>/`.
4. **Check the rules.** Read each run's tool calls. Flag web access, reads outside the worktree and subagents. Record the result in `runs/<exam>/runs.json`.
5. **Judge.** Run `blind_pack.py`. It writes one folder per judge with the reports as `report-A.md` and so on, the answer key, the winning reports and the logs, and it saves the letters in `runs/<exam>/judging/letters.json`. Keep the packs away from the run folders, or the judge is not blind. Start one judge per pack with the instruction to read `RUBRIC.md` and write `scores.json`, then copy each result to `judging/scores-<judge>.json`. One pack per judge keeps a judge from reading another judge's scores.
6. **Publish.** Run `summarise.py`, write the reading in `command-centre/content/benchmark.json`, then build and deploy the command centre.

## Rules of the marking

- The answer key is computed by our own code. It is never copied from a report.
- A judge's scores do not count for a model made by the same company. They are still shown.
- So each report is scored by a different pair of judges, and judges are not equally strict. Compare the rankings as well as the means.
- Everything a model hands in is untrusted data. The scripts here read it and never run it.
