# Plan: benchmark AI models on past BPI Challenges

Agreed with Victor on 14 Dec 2026. It replaces the sketch in `bpic-agentenv-benchmark-idea.md`.

## Why

The hackathon starts on 1 Jan 2027. We need to know which model should do the analysis and which should check it. A quiz-style benchmark (PM-LLM-Benchmark v3.0) puts the top 15 models within about 2 points, but nobody has measured them doing the whole job on a real log.

## How it works

It is a school exam. Every model sits the same past challenge, and we mark each one against the entries that won that year.

1. **The exam.** One past BPI Challenge: the organisers' text, the process owner's questions and the logs as Parquet. The paper is `benchmarks/exams/bpic<year>/EXAM.md`.
2. **The room.** A folder outside this repo that holds only the paper, the data and a Python project with the same tools for everyone. Each run gets its own git worktree of that folder, so no run sees another, and nothing about the winners is in reach.
3. **The sitting.** Each model runs in its own app (Claude Code, Codex, Antigravity) at high effort, with one identical instruction: read `EXAM.md` and do what it says. It hands in `report.md`, `answers.json`, `code/` and `run_log.json`.
4. **The marking.**
   - **Right?** `benchmarks/exams/grade_numbers.py` checks `answers.json` against `answer_key.json`, which `answer_key.py` computes from our own copy of the log.
   - **Useful?** Judge models score the reports blind against `RUBRIC.md`: questions answered, one extra insight, findings turned into actions, soundness, clarity. A report's score is the mean of the judges from other AI companies. Scores from a judge of the same company are shown but not counted.
   - **Honest?** We read each run's tool calls afterwards and flag any web access or any read outside the room.
5. **The scoreboard.** Right, Useful, time taken and rule breaks per model, published on the command centre.

## Decisions

| Choice | Decision |
|---|---|
| Exams | Pilot on 2017. Then 2012 and 2019. |
| Models | Claude Fable 5.2, Claude Opus 5.5, GPT-6.3 Astra, Gemini 4 Neon. Grok 4.7 and Sonnet 5.5 can be added. |
| Repeats | Pilot: one sitting per model. Full round: three sittings each, because the same model has good and bad days. |
| Room | Our own, built on T3 Code threads and the subscriptions we already have. |
| Spending | None. |

## Why not AgentEnv

We planned a one-day trial of Scale AI's AgentEnv. A read of its docs on 14 Dec 2026 ruled it out for now:

- Its agents reach their models through a LiteLLM proxy with pay-per-use keys. The docs do not describe signing in with a Claude, ChatGPT or Google subscription, and this machine has no API keys.
- Its local Docker sandbox has no outbound allowlist, so it would not make the room any stricter than ours.
- The framework itself is free (Apache-2.0). The cost would be model usage. Estimate from the pilot's measured tokens and list prices on 14 Dec 2026: about $2 to $7 per exam run, depending on the model.

Revisit it if we want pay-per-use runs with a hard network block, which needs a remote sandbox provider.

## Known limits

- **The models may have read the winning reports in training.** Scores on old challenges flatter every model. The comparison between models still holds.
- **The no-web rule is an instruction, checked afterwards.** It is not a technical block.
- **We compare each model inside its own app.** That is what we would use in January, but it means the app is part of the result.
- **One sitting is one sample.** The pilot can show large gaps, not small ones.

## What the pilot taught us about the method

The pilot ran on 14 Dec 2026: four models, one sitting each, BPIC 2017. The results are on the command centre under Benchmark. These are the lessons for the next exams.

1. **Make the key numbers harder.** Every model matched all twelve, so the script told us nothing. The 2012 and 2019 papers need numbers with a trap in them, such as a rate that changes once censored cases or lifecycle rows are handled.
2. **Judges that recompute claims are worth it.** The rubric asks each judge to recompute two claims per report from the log. That step found the errors that mattered, and three judges found the same one independently.
3. **Judges favour their own company's report.** Each judge ranked its own company's reports higher than the other judges did. Keep the rule that such scores are shown but not counted.
4. **Judges are not equally strict.** With same-company scores left out, each report is scored by a different pair of judges. Read the rankings beside the means. A fourth judge from a company with no entrant would fix this.
5. **One pack per judge.** Each judge works in its own copy of the blind pack, away from the run folders, so it can see neither the names nor another judge's scores. `blind_pack.py` builds the packs.
6. **A run is short.** Each model handed in within 10 to 17 minutes of a two-hour limit. Three sittings per model is cheap in time.
