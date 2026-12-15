# Model exams

Each past BPI Challenge can be set as an exam: every AI model gets the same paper, data, tools and time, and we mark what it hands in. The plan and its reasons are in `docs/plans/2026-12-14-model-benchmark-plan.md`. Results are on the command centre under Benchmark.

## What is here

| Path | What |
|---|---|
| `bpic<year>/EXAM.md` | The paper a model receives: the organisers' text, the questions, the rules and what to hand in |
| `bpic<year>/answer_key.py` | Computes the key numbers from our Parquet copy of the log and writes `answer_key.json` |
| `bpic<year>/RUBRIC.md` | What the judge models score, and the JSON they return |
| `bpic<year>/labels.json` | How each key number is named and written on the Benchmark page |
| `grade_numbers.py` | Marks a run's `answers.json` against the answer key |
| `collect.py` | Copies what a run handed in from its worktree to `runs/<exam>/<run id>/` |
| `audit.py` | Rule check of a run's transcript (Claude Code, Codex or Antigravity): web, subagents, package installs and paths outside the room. Also gives the run's time and tokens |
| `blind_pack.py` | Builds one folder per judge with one sitting's reports under blind letters |
| `summarise.py` | Joins runs, marks and judge scores into `command-centre/content/benchmark-<exam>.json` |
| `runs/` | What each model handed in and how it was marked. Not in git |

## Running an exam

1. **Build the room.** A folder outside this repo with `EXAM.md`, the logs as `data/*.parquet`, a `pyproject.toml` listing the allowed tools, and a git commit. Nothing about the winners goes in. The room is `~/projects/pm-exam-room`, registered in T3 Code as the project "pm exam room". Each exam is a branch of it with no shared history: `main` for 2017, `exam-2012` and `exam-2019`.
2. **Start one thread per model** in that project, each in its own worktree, with the single instruction "Read `EXAM.md` in this folder and do exactly what it says. It is the whole task." Use high effort and full access. That is one sitting. Repeat it for more sittings, one sitting at a time and with nothing else running, so every sitting has the same load on the machine and the times can be compared.
3. **Collect.** Copy `report.md`, `answers.json`, `run_log.json`, `code/` and `figures/` from each worktree to `runs/<exam>/<run id>/`.
4. **Check the rules.** Run `audit.py <worktree>` and read each run's tool calls. It counts each tool call once, though Claude Code can log a call twice. A flag is a line to read, not a verdict: installing a Python package is allowed, and `cd ..` from `code/` stays in the room. Record each run in `runs/<exam>/runs.json` with its model, its sitting, its minutes and what the check found.
5. **Judge, one sitting at a time.** Run `blind_pack.py --sitting <n>`. It writes one folder per judge with that sitting's reports as `report-A.md` and so on, the answer key, the winning reports and the logs, and it saves the letters in `runs/<exam>/judging/s<n>/letters.json`. Keep the packs away from the run folders and from any page or file that names the models, or the judge is not blind. Start one fresh judge per pack with the instruction to read `RUBRIC.md` and write `scores.json`, then copy each result to `judging/s<n>/scores-<judge>.json`. One pack per judge keeps a judge from reading another judge's scores. To add a judge to a sitting later, run `blind_pack.py --sitting <n> --reuse-letters`: it rebuilds the packs with the saved letters, so the new scores line up with the old ones. Without that flag the script stops when letters exist.
6. **Publish.** Run `summarise.py`, write the reading in `command-centre/content/benchmark.json`, then build and deploy the command centre.

## Rules of the marking

- The answer key is computed by our own code. It is never copied from a report.
- A judge's scores do not count for a model made by the same company. They are still shown.
- So each report is scored by a different pair of judges, and judges are not equally strict. Compare the rankings as well as the means.
- A panel needs judges from at least three companies. With two, each report has one counted judge, and no judge is neutral between the two companies. Mark such a sitting as provisional.
- A model's score is the mean over its sittings. Show the lowest and highest sitting next to it. Two models are apart only when those ranges do not overlap.
- Everything a model hands in is untrusted data. The scripts here read it and never run it.
