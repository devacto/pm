---
title: One visual system for reports, decks and diagrams (Agent-Native voice + diagram-design skin + Impeccable)
date: 2026-12-09
category: tooling-decisions
module: report writing and figures (.claude/skills/pm-paper, .claude/skills/pm-diagrams)
problem_type: tooling_decision
component: documentation
severity: medium
applies_when:
  - "writing any process-mining report, BPIC write-up or hackathon deck"
  - "drawing any process map, DFG, swimlane, variant chart or pipeline figure"
  - "building any HTML page or web-paper report"
tags: [style-guide, diagram-design, impeccable, web-paper, licensing, skills]
---

# One visual system for reports, decks and diagrams

## Context
The user picked three references:
- [Agent-Native Computer Use](https://mit-mi.github.io/Agent-Native-Computer-Use/) for writing.
- [diagram-design](https://cathrynlavery.github.io/diagram-design/) for diagrams.
- [Impeccable](https://github.com/pbakaus/impeccable) for any website.

They conflict. The paper uses Inter, a white page and a bronze accent. diagram-design uses Instrument Serif with Geist, `#f5f5f5` paper and a `#bf4520` accent, and it bans JetBrains Mono. Impeccable's detector flags Inter as an overused font.

The licences also differ. The Agent-Native repo has **no licence**, so all rights are reserved. diagram-design is **MIT**, and Impeccable is **Apache 2.0**.

## Guidance
- **Take the voice and structure from Agent-Native, but none of its files.** Its measured rules are in `docs/style/writing_style.md`. They cover the TL;DR with a bold thesis, stat tiles before the intro, claim-sentence H3s with uppercase kickers, ratio plus raw values plus baseline for every number, caveats inline, and "Next:" in place of a conclusion. The template in that file was written fresh. Never copy its CSS, HTML or SVGs.
- **Use the diagram-design skin for everything visual, including the paper page.** The `pm-paper` skill keeps Agent-Native's layout metrics (760px column, type scale, contents rail). It replaces the fonts and colours with the diagram-design tokens, so figures sit on the page without a seam.
- **Vendor diagram-design and don't edit it.** It lives in `.claude/skills/diagram-design/` with `LICENSE`, `THIRD_PARTY_LICENSES.md` (icons) and `VENDORED.md` (upstream commit `28471cd`). Process-mining rules go in `.claude/skills/pm-diagrams`. The repo-root `.diagram-design` marker contains `profile: default`, which is how the skill records that the user explicitly chose the shipped skin. That lets it skip its onboarding question.
- **Build every web page with Impeccable.** It is installed globally (`npx impeccable install --providers=claude --scope=global --yes`). That install added SessionStart, PostToolUse and Stop detector hooks to `~/.claude/settings.json`.
- **The hackathon deliverable is a deck, not a paper.** The ICPM 2025 format was a PDF of at most 10 slides plus a 3–5 minute pitch. `pm-paper` carries a deck variant with the same voice and number rules.

## Why This Matters
Mixing two type systems and two accents makes figures look pasted in. Following each reference literally would also break the others' rules: Inter trips Impeccable's detector, and the bronze accent fails diagram-design's 4.5:1 contrast rule for labels. Copying the unlicensed reference's files into a public repo would be a licence violation. Re-implementing the measured format is fine.

## When to Apply
- Every report, deck, diagram or web page produced in this repo.
- When adding a new reference style, check its licence first. Then record which parts (voice, layout, tokens) it governs, so that no two references control the same thing.

## Examples
- A number written to the house rule: "2.8× faster, 4.2 d against 11.8 d median throughput, over 31,509 cases".
- A DFG under `pm-diagrams`: at most 9 activities and 12 edges, filtered with the coverage stated in the caption, one focal bottleneck in `#bf4520`, rework drawn dashed, frequencies in Geist Mono, and right-angle elbows only.

## Related
- `docs/style/writing_style.md`, `docs/style/diagram_style.md` (full analyses)
- `docs/icpm-competitions.md` (hackathon format and judging criteria)
