# AI agents in process mining: what others have found

Researched 2026-12-09 with two web-research agents: one on papers, one on practitioners and community. Items marked *unverified* come from search snippets only and were not fetched.

## Bottom line

- **Nobody has published measured results** for a coding agent (Claude Code style) analysing a real BPIC log against ground truth. Nobody has done this for OCEL logs. Nobody has documented using an LLM to win a BPIC or ICPM hackathon.
- Everyone agrees on one pattern. **The agent writes and runs code (pm4py or pandas) against the log. It never reads the log itself or estimates numbers.**
- **On textual process-mining benchmarks, the top models are within about 2 points of each other.** Model choice is not where an edge comes from.

## Papers

| Work | What | Finding | Takeaway for us |
|---|---|---|---|
| PM-LLM-Benchmark v3.0, Berti 2026 — github.com/fit-alessandro-berti/pm-llm-benchmark3 | 56 textual process-mining tasks in 8 categories (including object-centric), graded by an LLM judge (grok-4.7) | The leader, gpt-6-astra-XHIGH, scores 43.2. claude-fable-5-2-high is 6th (41.9) and claude-opus-5-5-high 12th (41.5). The top 15 span about 2 points. | A top Claude tier is fine. The judge model also competes in the ranking, so this is not a measure of agentic accuracy. |
| PMAx, Antonov, Kourani, Berti, Park, van der Aalst 2026 — arxiv.org/abs/2603.15351 | An Engineer agent sees only log metadata and writes local scripts. An Analyst agent writes the report. Run on **BPIC 2017** with 5 business questions using GPT-5.4. | The reports were accurate but verbose. Evaluation was manual, with no numbers. OCEL is future work. | Closest analogue to our pipeline. It validates code-to-data. Our edge has to come from verification, question choice and storytelling. |
| PM-LLM-Benchmark v1, Berti, Kourani, van der Aalst 2024 — arxiv.org/abs/2407.13244 | 52 prompts graded by GPT-4o. Compares direct insight with code generation. | Large models do satisfactorily and tiny models fail. LLM judges are biased. | Don't let the same model judge its own work. |
| AgWf, Berti et al. 2024 — arxiv.org/abs/2408.07720 | Proposes splitting process-mining work into deterministic tools plus LLM steps (CrewAI) | LLMs struggle with complex reasoning (position paper, no experiments) | Put discovery, conformance and performance analysis in tools. The LLM frames the question and interprets the results. |
| Semantics-aware PM tasks 2024 — arxiv.org/abs/2407.02310 | Semantic anomaly detection and next-activity prediction | Fails out of the box and with in-context examples. Fine-tuned models do well. | Don't rely on the LLM's judgment alone for "this looks wrong" findings. Back them with data. |
| text-2-SQL-4-PM 2025 — arxiv.org/abs/2509.09684 | Text-to-SQL over event logs (1,655 utterances) | Only a GPT-3.5 baseline. Wide event tables are hard. | Not tested on modern agents. |
| pm4py.llm — arxiv.org/pdf/2404.06035 | Textual summaries of logs and models, including the object-centric directly-follows graph (OCDFG) | Tooling | The starting point for summarising OCEL logs for the agent. |

## Practitioners and vendors

| Source | What | Finding |
|---|---|---|
| pm4py-mcp (Ketata, Apr 2026) — pypi.org/project/pm4py-mcp | MCP server: about 67 pm4py tools for Claude, covering XES, CSV, Parquet and OCEL 2.0 | Logs stay on the server behind handles, because of a ~1 MB response cap. Its prompts summarise first and then reason. It is pre-alpha with no benchmarks. Alignments on big logs take more than 5 minutes. |
| Microsoft Power Automate Process Mining MCP (docs updated 30 Nov 2026) — learn.microsoft.com/en-us/power-automate/process-mining-mcp-server-reference | About 30 tools, including object-centric ones | Its guardrails list agent failure modes, which we can reuse as a checklist (below) |
| Celonis Agent Tools MCP (Nov 2025) — developer.celonis.com/mcp-server-asset/overview | MCP server for Celonis process intelligence. Claude Desktop is a named client. | Marketing. No published results. *Unverified* |
| matteo-went/process-mining-assistant, JohannesKuh/invoice-to-payment-process-optimization (GitHub) | Student repos using Claude on BPIC 2017 and BPIC 2019 | No findings about the AI itself. *Unverified* |
| Wil van der Aalst, LinkedIn, Dec 2023 | Opinion | Compute, don't estimate. Use structured object-centric data to avoid hallucination. |

No Reddit, X, Hacker News or YouTube post with a hands-on experiment turned up. The search tools index those sites poorly, so this is not proof that none exist.

## Failure modes to guard against

1. Made-up or estimated numbers. Every figure must come from code that ran.
2. Treating a missing value as zero, or a sample as the whole log.
3. Confusing an object with a case or process execution in OCEL.
4. Presenting correlation as cause.
5. Slow alignments on large logs. Use token replay or sampling first.

## PMAx against the BPIC 2017 winners (checked 2026-12-09)

PMAx publishes its generated code and result tables at github.com/fit-process-mining/PMAx-evaluation. We recomputed each answer from our own Parquet copy of the log (`data/interim/bpic2017/`) and compared it with the three winning reports.

| Question | PMAx (GPT-5.4) | 2017 winners | Our recount |
|---|---|---|---|
| Throughput time | Median 19.1 days, mean 21.9 days | Mean 21.8–22 days. KPMG splits it: about half is waiting on the customer. | Agrees, 31,509 cases |
| Do completion requests lower acceptance? | "Yes", 59% → 52% | Povalyaeva: no effect. KPMG: positive (logit +0.645). Rodrigues: text says no effect, but Fig. 25 falls from 62.8% to 40.4%. | **No.** With no `A_Incomplete`, 27.8% are accepted. With 1, 2, 3 or 4+, it is 82.3%, 87.4%, 88.2% and 87.6%. |
| More than one offer | 8,559 apps (27.2%). Success is 53.1% with 1 offer and 57.4% with 2. | About 27% in all three. Success rises with the number of offers. | Agrees. 8,559 apps. 53.1% with 1 offer, 57.4% with 2, 64.4% with 3+. |
| Extra insights and recommendations | None | 3 each, with concrete actions | — |

**Why PMAx got it backwards:** it counted `W_Complete application`, which is the bank's own work item and appears in every case. It also counted every lifecycle transition (schedule, start, suspend, resume and so on) instead of each work item once. The code ran cleanly and the paper describes the result as accurate. The full learning is in `docs/solutions/logic-errors/wrong-activity-and-lifecycle-overcount-in-agent-analysis.md`.

**What the winners did that PMAx didn't:**
1. Turned each finding into an action, such as "call on day 15 and day 30", "offer within 4 days" or "call 2–3 times before cancelling".
2. Explained the cause. KPMG noted that completion calls happen after the customer has decided, so they can't drive the outcome.
3. Split waiting into bank time and customer time, which is what Q1 actually asks.
4. Stated their definitions: what counts as success, and whether they count per application or per offer.
5. Used more methods: classifiers, dashboards and Petri nets with fitness and precision.

**BPIC 2017 ground truth, verified on our log:**
- 31,509 applications, 42,995 offers, 1,202,267 events and 26 activities.
- Outcomes: `A_Pending` 17,228 (55%), `A_Cancelled` 10,431 (33%), `A_Denied` 3,752 (12%).
- `O_Accepted` 17,228. `A_Incomplete` appears in 15,003 cases (47.6%).
- 8,559 applications (27.2%) have 2 or more offers.

## Open questions

- **ICPM 2025 hackathon winner:** our earlier research says RWTH Aachen, including Kourani. Another snippet says ExOAR (Beerepoot, Stein Dani, Lu) won a GenAI4PM track, and a third names Kalenkova et al. Unresolved, so check https://icpmconference.org/2025/awards/ directly.
- Whether any winner used LLMs is unknown.
