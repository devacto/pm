---
title: How to design the agent pipeline for event-log analysis, based on 2024–2026 research and tools
date: 2026-12-09
category: architecture-patterns
module: agent analysis of event logs (BPIC practice runs, ICPM 2027 Hackathon, BPI Challenge 2027)
problem_type: architecture_pattern
component: data_model
severity: high
applies_when:
  - "Building or changing the Claude agent workflow that answers business questions on an event log"
  - "Preparing an object-centric (OCEL) analysis for the BPI Challenge 2027"
  - "Researching what others have done with LLMs on process mining"
tags: [agent-pipeline, code-to-data, verification, ocel, pmax, pm-llm-benchmark, mcp, web-research]
---

# How to design the agent pipeline for event-log analysis

## Context
Before the first timed practice run, we surveyed papers, vendor tools and practitioner posts on LLMs and agents in process mining. The full survey with sources is `docs/research/ai-agents-in-process-mining.md`. This doc keeps only the design rules that came out of it.

## Guidance
1. **Code-to-data, never log-in-prompt.** The agent sees the schema, the profile (`catalog/profiles.json`) and a few sample rows. It writes pandas or pm4py code against `data/interim/*.parquet`, and every number on a slide comes from code that ran. This is the pattern in PMAx (arXiv 2603.15351), pm4py-mcp and every vendor MCP server we found. BPIC logs are too big for a context window, and LLMs make up statistics when they estimate.
2. **Deterministic tools do the computing. The LLM frames and interprets** (AgWf, arXiv 2408.07720). Discovery, conformance and performance analysis are library calls, while the agent chooses the question, maps business terms to activities and explains what the result means.
3. **Code-to-data is not enough. Add a verification pass.** PMAx ran cleanly on BPIC 2017 and still reversed a finding by counting the wrong activity. See `docs/solutions/logic-errors/wrong-activity-and-lifecycle-overcount-in-agent-analysis.md` for the five checks. Recompute key figures independently, and use a different model family as the reviewer, because LLM judges favour their own output (PM-LLM-Benchmark v1, arXiv 2407.13244).
4. **Run every finding through the agent failure-mode checklist** (adapted from the guardrails in Microsoft's Process Mining MCP docs):
   - a missing value is unknown, not zero
   - a sample is not the whole log
   - an object is not a case or process execution (OCEL)
   - correlation is not cause
   - an unfinished query is not evidence of no data
5. **Model choice is not the edge.** On PM-LLM-Benchmark v3.0 (Dec 2026), the top 15 models are within about 2 points. Claude Fable 5.2 ranks 6th and Opus 5.5 12th. Spend effort on question choice, verification and the "do X, save Y" story, which is what the BPIC winners had and PMAx lacked.
6. **For OCEL, start from pm4py.llm summaries, such as the object-centric directly-follows graph.** No published agent work covers object-centric logs, so we have no prior art to copy for BPIC 2027.

## Why This Matters
No one has published accuracy numbers for a coding agent on a real BPIC log. The judges score actionability and clarity, and a single reversed finding on a slide sinks credibility. These rules target the two places agents fail: semantics (wrong activity, wrong unit) and storytelling (accurate but verbose, with no actions).

## When to Apply
Apply these rules whenever the pipeline, prompts or skills for agent analysis change, and before each practice run. One limit to keep in mind when researching this topic: web-research subagents reach X, Reddit, LinkedIn and YouTube poorly. They return arXiv and vendor pages instead, or snippets they cannot fetch. "No community reports found" therefore means "not found by the tool", and needs a manual check before it goes in a deck. Mark snippet-only claims and conflicting facts as unverified. The 2025 ICPM hackathon winner came back three different ways.

## Examples
- Wrong (PMAx, BPIC 2017 Q2): counted `W_Complete application` over all lifecycle rows, which gave "more requests → lower acceptance".
- Right: count `A_Incomplete` once per occurrence. Acceptance is 27.8% at 0 requests and 82–88% at 1 or more. That is survivorship, not a causal effect.

## Related
- `docs/research/ai-agents-in-process-mining.md`
- `docs/solutions/logic-errors/wrong-activity-and-lifecycle-overcount-in-agent-analysis.md`
- `docs/solutions/tooling-decisions/report-and-diagram-style-system.md`
