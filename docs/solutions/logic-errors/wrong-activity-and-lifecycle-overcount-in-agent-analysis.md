---
title: An agent's event-log analysis ran cleanly but counted the wrong activity and every lifecycle transition (PMAx on BPIC 2017)
date: 2026-12-09
category: logic-errors
module: agent analysis of event logs (BPIC 2017 practice runs and the verification step)
problem_type: logic_error
component: data_model
symptoms:
  - "Every one of 31,509 cases shows at least 2 'completion requests', and none shows 0 or 1"
  - "The conclusion 'more completion requests → lower acceptance' (59% → 52%) contradicts all three BPIC 2017 winning reports"
  - "The generated code ran without errors, and the authors described the report as accurate"
root_cause: logic_error
resolution_type: workflow_improvement
severity: high
tags: [bpic-2017, agent-verification, lifecycle-transition, activity-mapping, pmax, ground-truth, completion-requests]
---

# An agent's analysis ran cleanly but counted the wrong thing

## Problem
PMAx (Antonov, Kourani, Berti, Park, van der Aalst, arXiv 2603.15351) is the published agent pipeline closest to ours. It answered BPIC 2017 Q2 ("do more completion requests make applicants less likely to accept?") with "yes, 59% → 52%". When we recomputed it from the raw log, the answer reversed. The error was in what the generated code counted, not in its arithmetic. Code-to-data agents can therefore still produce confident, wrong findings.

## Symptoms
- The table of acceptance by number of requests starts at 2 requests. There are no rows for 0 or 1, and `has_completion_request` is True for all 31,509 cases.
- The direction of the effect disagreed with the winning reports. Povalyaeva found no effect; Blevi (KPMG) found a positive logit coefficient of +0.645.
- Nothing failed. The self-correction loop only fires on runtime exceptions, so it never triggered.

## What Didn't Work
- **Code-to-data with self-correction alone.** PMAx's Engineer agent sees only the schema and samples, writes pandas or pm4py code, and retries on tracebacks. A semantically wrong filter raises no traceback.
- **Manual check of "technical correctness".** The paper says the code was verified manually. The code was correct for the question it actually answered, which was not the business question.
- **Trusting a winning report's chart.** Rodrigues et al. (PUC-Rio, academic winner) say in the text that acceptance "does not alter significantly". Their Fig. 25 shows it falling from 62.8% to 40.4%. Every number needs a recount, including the ones in the benchmarks.

## Solution
Map the business term to the log's own vocabulary, and count each work item once. The generated code (`generated_code/007_engineer_step_4_…py` in github.com/fit-process-mining/PMAx-evaluation) did this:

```python
# Wrong: the bank's own "complete the application" task, present in every case,
# summed over ALL lifecycle rows (schedule, start, suspend, resume, complete, ate_abort, withdraw)
completion_request_activity = "W_Complete application"
log_df.assign(is_completion_request=(log_df["concept:name"] == completion_request_activity).astype(int))
```

The recount (run on `data/interim/bpic2017/bpi-challenge-2017-application-log/BPI Challenge 2017.xes.gz.parquet`):

```python
# Right: the incompleteness signal, one row per occurrence
n = (df[df["concept:name"] == "A_Incomplete"]
       .groupby("case:concept:name").size()
       .reindex(df["case:concept:name"].unique(), fill_value=0))
# Equivalent: W_Call incomplete files with lifecycle:transition == "schedule" (or "start"),
# which gives the same 15,003 cases with ≥1 request.
```

| `A_Incomplete` per case | Cases | Accepted (`O_Accepted`) |
|---|---|---|
| 0 | 16,506 | 27.8% |
| 1 | 9,317 | 82.3% |
| 2 | 3,970 | 87.4% |
| 3 | 1,234 | 88.2% |
| 4+ | 482 | 87.6% |

The hypothesis is not supported. The large jump from 0 to 1 is survivorship: only applications that reach the offer stage are ever checked for completeness. KPMG's report makes exactly this point, which is why its framing won.

`W_Complete application` has 7 lifecycle values in this log: suspend 33,266, schedule 31,532, start 29,918, resume 22,652, complete 19,104, ate_abort 10,565 and withdraw 1,863. Summing all of them counts status changes, not requests.

## Why This Works
BPIC 2017 has three event families. `A_` events change the application state, `O_` events change offer state, and `W_` events are workflow items with a full lifecycle. A business term like "completion request" maps to one specific activity, and a `W_` item must be counted on a single transition. An agent that sees only column names and a few sample rows cannot tell `W_Complete application` (the bank's task) from `W_Call incomplete files` / `A_Incomplete` (the incompleteness signal). Grounding the mapping in the documented semantics, and checking the distribution of the derived count, exposes the error at once.

## Prevention
Add these checks to the verification step that every agent analysis must pass before a number reaches a slide:

1. **Mapping table first.** For each business term the agent must write `term → activity (+ lifecycle filter)`, with a one-line justification from the dataset documentation. A reviewer agent from a different model family reviews the table before any code runs.
2. **Distribution sanity check.** For every derived per-case count, print the value counts. Investigate when every case is ≥ 1, when there is no zero group, or when the share of cases with ≥ 1 is more than 95%, which points to an always-present activity.
3. **Lifecycle check.** If `lifecycle:transition` has more than one value for the chosen activity, require an explicit filter, such as `schedule` or `start` for "requested" and `complete` for "done".
4. **Independent recount.** A second agent recomputes each headline number from scratch with different code. The two must agree before the number is used.
5. **Benchmark direction check.** Compare each conclusion's direction with the winning reports for that year (`benchmarks/reports/`). A disagreement is not automatically an error, but it needs an explanation in the deck.

BPIC 2017 ground truth, verified on our log: 31,509 cases; 42,995 offers; 1,202,267 events; 26 activities; `A_Pending` 17,228; `A_Cancelled` 10,431; `A_Denied` 3,752; `O_Accepted` 17,228; `A_Incomplete` in 15,003 cases; 8,559 cases with 2 or more offers.

## Related Issues
- `docs/research/ai-agents-in-process-mining.md`: the full PMAx against winners comparison.
- `docs/solutions/runtime-errors/pm4py-xes-to-parquet-mixed-types.md`: how the Parquet logs used for the recount were produced.
