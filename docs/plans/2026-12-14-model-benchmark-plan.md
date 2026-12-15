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
| Repeats | Pilot: one sitting per model. Full round: three sittings each, because the same model has good and bad days. All three exams have had their three. Sittings 2 and 3 of 2012 and 2019 ran on 15 Dec 2026 without Gemini 4 Neon, as entrant or as judge, because its credit had run out. |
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

## What the repeat sittings taught us about the method

Two more sittings per model ran on 14 Dec 2026, so BPIC 2017 now has three. These lessons are about the method. The scores are on the command centre.

1. **Three sittings were enough here.** No model's score moved more than 0.5 of 10 between sittings, and the order of the models barely changed. One sitting would have given the same order. Three showed it was not luck.
2. **Run one sitting at a time.** All models sit side by side, and nothing else runs until they hand in. The judges start only after the last exam ends. Then every sitting has the same load on the machine and the times can be compared.
3. **Judge each sitting on its own.** Fresh judges get that sitting's reports under new letters. `blind_pack.py --sitting <n>` builds the packs and refuses to overwrite letters that already have scores.
4. **Compare pairs with neutral judges.** For two models, use only the judges made by neither company. `summarise.py` builds this head-to-head table. It avoids the problem that each report has a different pair of counted judges.
5. **The judges' bias is stable too.** Each judge favoured its own company in every sitting. It is a property of the judge, not noise.
6. **One rule check for all three apps.** `audit.py` finds a run's transcript from its worktree and lists web tools, subagents, package installs and paths outside the room, with the run's time and tokens. A flag is a line to read, not a verdict.
7. **Keep model names away from the judges' folder.** A build of the command centre or a results file in the same checkout names every model. Remove them before a judge starts.
8. **A second run of the same model finds different things.** In January, run the analyst more than once and pool the findings.

## What the 2012 and 2019 exams taught us about the method

One sitting of each ran on 14 Dec 2026, with thirteen harder key numbers per paper. These lessons are about the method. The scores are on the command centre.

1. **Harder key numbers still did not separate the models.** Every model matched all thirteen on both papers. With a precise definition, a careful model gets the number. The judging is what tells the models apart.
2. **A precise definition can still measure the wrong thing.** Two of our key numbers were right by their definition and misleading in practice. In 2012, about half of the hours between a work item's start and its release are sessions left open overnight. In 2019, 234 of the 3,693 vendor invoices dated before their order carry dates before 2018. The entrants and the judges found both. Have a checker test our own definitions, not only the reports.
3. **Compute every key number twice.** Each one was computed with pandas and again with SQL before the paper went out. That caught the edge cases, such as ties and an amount exactly on a threshold, so the definitions could name them.
4. **A bigger log changes the times.** On the 1.6 million events of 2019 the runs took from 11 to 61 minutes, against 10 to 18 on 2012. A fast report skipped the process models. Compare time next to what was handed in.
5. **Do not collect cached data.** A run left 229 MB of pickled results in its `code/` folder. `collect.py` now skips pickles as well as Parquet files: they can be rebuilt from the code, and a pickle is not safe to open.
6. **One room, one branch per exam.** Each exam is a branch of the exam room with no shared history, so a model cannot see another exam's paper or data. Labels for the key numbers live with the exam in `labels.json`.

## What the 2012 and 2019 repeats taught us about the method

Two more sittings of each exam ran on 15 Dec 2026, with three models and two judges. These lessons are about the method. The scores are on the command centre.

1. **One sitting is not a result.** Lesson 1 of the 2017 repeats said one sitting would have given the same order. That held for 2017 only. On 2012 and 2019 the model that was first in sitting 1 was last in both later sittings, with the same judges. Three sittings is the least we should trust.
2. **How much a model swings depends on the process.** The same model was steady on one log and moved by 3 points of 10 on another. Do not carry a model's spread from one exam to the next.
3. **A panel needs a third company.** With two judges, each report has one counted judge, and no judge is neutral between the two companies. The head-to-head table then rests on sitting 1 alone for those pairs. Mark such sittings as provisional and add a third judge when one is free.
4. **Packs can be rebuilt.** `blind_pack.py --sitting <n> --reuse-letters` rebuilds a sitting's packs with the saved letters, byte for byte. So a judge can be added later without sitting the exam again, and spare packs need not be kept.
5. **Plan the judges around the usage window.** Four judges started together ran into the Codex five-hour limit and all failed. One judge used about 8% of a window and one 2019 exam run about 28%. Read the window from the Codex logs first, and start one judge alone before the rest.
6. **Clean up after a failed judge.** A failed judge leaves half-written notes in its pack. Compare the pack with a fresh build before the next judge starts, so the new judge sees nothing from the old one.
7. **The rule check counted some calls twice.** Claude Code can log one tool call twice. `audit.py` now counts each call once by its id. The earlier counts for the Claude Code runs were corrected. No finding changed.
8. **Keep the judging folders small.** A judge left a 670 MB Python environment in its notes. Everything under `runs/` is uploaded with the command centre, so remove environments and caches before the build.
9. **A fast, confident report can be wrong up front.** The reports that lost most had a wrong number in the summary, and a judge found it by recomputing. Both judges found it, the one from the author's own company included. Keep the recompute step, and in January have a second model recompute every headline number before a report goes out.
