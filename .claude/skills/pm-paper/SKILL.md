---
name: pm-paper
description: Write a process-mining analysis report, BPI Challenge report, or research write-up as a web-native paper (TL;DR, stat tiles, claim headings, numbered figures) in the house voice. Use for any report, paper, write-up, or findings page produced from an event log analysis in this repo. For hackathon slide decks, use the deck rules at the end.
---

# Process-mining web paper

The house format comes from "Agent-Native Computer Use" (MIT-MI, 2026). The full measured analysis is in [docs/style/writing_style.md](../../../docs/style/writing_style.md). Read it once per report: §2 covers structure, §3–4 voice and numbers, and §6 figures. This file holds the rules you must not skip.

Two other skills always apply alongside this one:
- **Page build:** the `impeccable` skill (user rule: every web page goes through it). Read its `reference/craft-floor.md` before editing the HTML, then `critique` and `audit` the finished page.
- **Every diagram:** the `pm-diagrams` skill. **Every data chart:** the `dataviz` skill, using the house palette below.

## Skeleton (in this order, no other top-level sections)

1. **Title.** A coined term, a colon, then what it does in plain words: "Approval Drag: Why Loan Offers Wait Four Days".
2. **Byline.** Authors · Published · Code · **Data** (log name, cases, events, period).
3. **TL;DR box.** The first sentence is the thesis, in bold. Then the method in one sentence, then 2–3 numbers, each with its baseline.
4. **Hero figure.** Three stat tiles ("**4.2 d** *vs 11.8 d* median throughput") plus the one process figure that tells the story.
5. **Intro.** Three paragraphs with no heading: the status quo and its cost, then "We show that…" with what was given and what was withheld, then links to code and data.
6. **How it works (H2).** 3–5 numbered steps, each opening with a bold verb (**Extract. Clean. Discover. Check.**), then a pipeline diagram and one worked case.
7. **Results on {log} (H2).** Setup, then **Table 1** of logs (cases, events, activities, variants, period). Each subsection gets an uppercase kicker (`MAIN RESULT`, `SENSITIVITY`, `CONFORMANCE`, `CASE STUDY`) over an H3 written as a full-sentence claim.
8. **Discussion (H2).** Claim H3s that explain the mechanisms behind the numbers.
9. **Next: … (H2).** A forward-looking section. Label any sketch "This is not a result."
10. **Appendix A–E.** Preprocessing decisions, model parameters, one case traced event by event, extra figures, and a prior-work table.

Never use headings named Abstract, Introduction, Conclusion, Related Work or Limitations, and never number section headings.

## Voice

- Sentences of 12–25 words (mean ~20), paragraphs of 3–5 sentences, one idea each. Write "we" for our actions. The process or system is the subject of results ("The median case waited…").
- Plain words. Banned: *novel, significantly, leverage, robust, state-of-the-art, seamless, groundbreaking, delve, crucial*. No chains of em dashes.
- Define each term inline at first use. Name the concept once in **bold**.
- Back every abstract claim with one concrete artefact: an event row, a trace, a `case:concept:name`, or an activity in `code`.
- Hedge with numbers ("about two fifths of cases"), never with words ("may potentially").
- Bold only four things: the TL;DR thesis, the one key result sentence per paragraph, named concepts, and step names.

## Numbers (process-mining rules)

- Give each comparison as a ratio, then raw values, then the baseline and aggregation: "2.8× faster, 4.2 d against 11.8 d median throughput, over 31,509 cases".
- Every log gets n cases, n events, n variants and the period. Durations are a median plus IQR, with units.
- Report fitness, precision and generalization together, never fitness alone. Name the floor, such as the flower model or the unmodified process.
- Filtered views state their coverage: "top 8 variants, 71% of cases"; "edges ≥ 2% of cases".
- Put each caveat in the same paragraph as the claim it limits: open cases at export, filtered noise, resource anonymisation.
- Formatting: `×` for ratios, `–` for ranges, thousands separators, `tabular-nums` in tables and tiles.

## Figures and tables

- Cite each figure in the prose with a link **before** it appears.
- Captions read "**Figure N.**", then what is shown, then how to read it. A title above the figure may state the finding. The finding itself always lives in the prose.
- Chart alt text lists the plotted values.
- One colour means one thing across the whole paper, and the first caption that uses a colour explains it.
- Tables: 12px uppercase header, right-aligned tabular numbers, hairline row rules, no vertical rules, no zebra stripes.

## House visual tokens (shared with pm-diagrams so figures and page match)

Keep the reference's layout metrics: a 760px reading column, h2 with a hairline rule above, the TL;DR card, and the contents rail at ≥1300px (all in docs/style/writing_style.md §9.3). Replace its fonts and colours with the diagram-design skin, so diagrams sit on the page without a seam:

| Role | Value |
|---|---|
| Page bg | `#f5f5f5` paper (dark `#2d3142`); cards and figure panels `#ffffff` with 1px `rgba(45,49,66,.12)` |
| Text | ink `#2d3142`, secondary `#4f5d75` (dark: `#f5f5f5` / `#bfc0c0`) |
| Accent | `#bf4520` (dark `#f08a59`), soft `rgba(191,69,32,.08)`: kicker pills, link underlines, the focal element |
| Data | ours `#2e5aa8`, baseline `#9c6b50`, ablation `#4f5d75`; more series from the diagram-design series palette |
| Type | Title and H2: Instrument Serif 400. Body: Geist 400 at 17px/1.62. Numbers, IDs, activity names in tables: Geist Mono. Never Inter or JetBrains Mono |

The starter HTML in writing_style.md §9.4 has the right structure but old tokens. Swap in the values above, then hand the page to impeccable for craft and audit.

## Hackathon deck variant (ICPM format: ≤10-slide PDF + 3–5 min pitch)

Use the same voice, number rules and figures, compressed:
1. Title + thesis
2. TL;DR with three stat tiles
3. Data and scope (Table 1)
4–7. One finding per slide: the claim headline as a full sentence, one figure, the number with its baseline
8. Recommendations, ranked by impact with expected effect sizes
9. Method and validity, with caveats
10. Next steps / ask

Answer every business question the organisers posed before adding extra ones. The 2025 judges scored comprehensiveness, creativity, actionability and impact, novelty and clarity.
