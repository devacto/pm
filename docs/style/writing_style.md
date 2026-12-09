# Writing style guide: web-paper research reports (process mining)

Derived from **"Agent-Native Computer Use: When Agents Reshape the Environment for Their Own Use"**
(MIT-MI, November 2026), https://mit-mi.github.io/Agent-Native-Computer-Use/ — source repo
https://github.com/mit-mi/Agent-Native-Computer-Use (cloned at commit `d0ee88a`, 2026-11-26).
Source files analysed: `index.html` (57 KB, the whole post), `css/style.css` (27 KB), `js/toc.js`,
`media/chart-*.svg` (matplotlib result charts).

> **License note.** The reference repo has **no LICENSE file** and GitHub reports `license: null`, so by
> default all rights are reserved. Do **not** copy its CSS, HTML, SVGs, or media verbatim into our repo.
> The values below are measured facts used to re-implement the same *format* with our own code; the
> template in §8 is written fresh.

---

## 1. What makes this format different from an academic PDF

| Academic PDF habit | This web paper instead |
|---|---|
| Abstract of 150–250 words, hedged | A boxed **TL;DR** whose first sentence is the thesis in bold, followed by the method in one sentence and the headline numbers |
| Results appear on page 6 | **Headline numbers + a demo figure sit directly under the TL;DR**, before the introduction (3 big stat tiles per demo: "44 s *vs 40 min*") |
| Separate Related Work section after the intro | Prior work is cited **inline** in the intro (2 citations), and the full comparison is a **table in the appendix** ("E. How this relates to prior work") |
| Numbered section headings (1, 2.1, …) | Unnumbered, plain-language headings; H3 headings are often **full-sentence claims** |
| Conclusion section restating the abstract | A forward-looking **"Next: …"** section with a clearly labelled sketch ("This is not a result."), then one closing stance sentence |
| Separate Limitations section at the end | Caveats placed **in the same paragraph as the claim they qualify** |
| Bibliography with numbered refs | Inline hyperlinks styled `(Author et al., Year)` pointing to arXiv |
| Figures float, captions above/below inconsistently | Every figure is referenced (with a link) *before* it appears; caption below, centered, starts with bold "**Figure N.**" |
| Dense two-column layout | One 760px reading column, generous vertical rhythm, sticky contents rail on wide screens |
| Static images only | Interactive figures where useful (clickable pipeline steps, timeline, video tabs) — but each still reads as a static figure |

---

## 2. Structure template (section order)

Mirror this order. Section names in *italics* are the reference's; the right column is the
process-mining adaptation.

| # | Block | Reference (what it contains) | Process-mining report adaptation |
|---|---|---|---|
| 0 | **Title band** | Two-part title: highlighted coined term + colon + subtitle phrase ("*Agent-Native* Computer Use: When Agents Reshape the Environment for Their Own Use") | "**Coined term**: what it does, in plain words" e.g. "Object-Centric Bottleneck Mining: Finding Where Orders Wait Across Teams" |
| 1 | **Byline grid** | Authors (with affiliation superscripts, equal-contribution `*`, project-lead `†`), Published (month year), Code (repo link) | Authors · Published · Code · **Data** (event log source, n cases, n events, date range) |
| 2 | **TL;DR box** | 1 bold thesis sentence → 1–2 sentences of method → 2 sentences of quantified results, incl. one vivid contrast | Same: bold thesis → method in one sentence → 2–3 numbers with baselines |
| 3 | **Demo figures with stat tiles** | 2 demos, each: 3 stat tiles (big number + small "vs baseline" + label) + video + caption | 1–2 hero figures: 3 stat tiles ("**4.2 d** *vs 11.8 d* median throughput time") + the key process map/variant chart |
| 4 | **Intro (3 short paragraphs, no heading)** | ¶1 status quo + its cost + 2 inline citations; ¶2 "We show that…" + what was given/withheld + the named concept in bold; ¶3 where code/artifacts are | ¶1 how the process is analysed today and what that costs; ¶2 "We show that…" + data and constraints + **named approach**; ¶3 links to code, notebooks, log |
| 5 | **How it works (H2)** | One intro sentence → **numbered list of 4 steps**, each starting with a bold one-word verb ("**Analyze.**", "**Test.**", "**Build.**", "**Check.**") → Figure 1 (pipeline) → a paragraph with one concrete worked example → H3 sub-claim + Figure 2 | Pipeline: **Extract. Clean. Discover. Check.** (or similar) → pipeline diagram → one concrete case walked through |
| 6 | **Results (H2 per dataset/setting)** | Setup paragraph → **Table 1 of tasks** → kicker-labelled subsections ("MAIN RESULT", "ABLATION") each with a claim H3 → Figures 3–5 → interpretation paragraph | Setup + **Table 1: event logs** (name, cases, events, activities, variants, period) → "MAIN RESULT" → "ABLATION" / "SENSITIVITY" → "CONFORMANCE" etc. |
| 7 | **Second setting (H2)** | "Results on Fruit Ninja, a closed-source real-time game" — opens by stating why the first setting was not enough | Second log/domain, opened by the gap it closes ("The P2P log has no rework; to test a process with heavy rework we use…") |
| 8 | **Discussion (H2)** with claim H3s | "What the reverse-engineering tools add", "Tool calls and screenshots" — mechanism explanations + one comparison table + one paragraph comparing with prior numbers | "Why the bottleneck sits in approval", "What object-centric views add over a flat case notion" |
| 9 | **Next (H2)** | "Next: the agent keeps reshaping its link to the environment" + sketch figure captioned "This is not a result." + 1 closing stance paragraph | "Next: …" + optional sketch, explicitly labelled as not a result |
| 10 | **Contributors** | Plain list of names | Same |
| 11 | **Appendix** (label "APPENDIX" in accent, then H2 "A. …", "B. …") | A. inside one run (timeline); B. the artifacts built; C. one run call-by-call (table); D. side-by-side media; E. prior work (table) | A. log preprocessing decisions; B. discovered models / parameters; C. one case trace event-by-event; D. extra variants/figures; E. prior work table |

Rules for the skeleton:

- **No "Abstract", "Introduction", "Conclusion", "Related Work" headings.** The TL;DR replaces the abstract; the intro has no heading; Next replaces the conclusion; prior work goes inline + appendix table.
- **H2 = topic in plain words** ("Results on FreeCAD", "Discussion"). **H3 = a full-sentence claim** whenever the subsection has a finding ("Without reverse-engineering tools, the server the agent builds is much less useful"; "A build changes both the harness and the environment").
- **Kicker labels** above result H3s name the experiment type in uppercase pill: `MAIN RESULT`, `ABLATION`. Use the same for `SENSITIVITY`, `CONFORMANCE`, `CASE STUDY`.
- Every H2/H3 has an `id` and appears in the contents rail (max 2 levels).
- The main body is ~2,800 words; the appendix carries the detail. Put anything that only some readers need (full traces, parameters, per-variant tables) in the appendix and link to it from the body ("Appendix C lists every call of one run").

---

## 3. Voice and sentence rules

Measured on the body text (110 sentences):

- **Mean sentence length 20 words, median 20, 59% ≤ 20 words, 15% > 30 words, max 48.** Aim for the same: mostly 12–25 words, occasional long sentence only when it carries a list of numbers.
- **Paragraphs average 71 words (max ~170).** 3–5 sentences each. One idea per paragraph.
- **Active voice, first person plural for the authors' actions**: "We use…", "we repeat the build without REA", "We show that…". **The system under study is the grammatical subject of results**: "the agent completed all five tasks…", "The MCP runs were also far cheaper."
- **Plain verbs and everyday words.** Zero instances of *novel, significantly, leverage, robust, state-of-the-art, however*. "Substantially" appears once. Prefer "about 40× less", "far fewer", "much less useful".
- **Define every term at first use, in-line, with what it does**: "REA, a reverse-engineering toolkit that inspects binaries and instruments running processes". Then name the concept once in bold: "We call this **agent-native computer use**."
- **Say what was withheld, not just what was given** (scope as a list of negatives): "with no source code, documentation or internet access"; Figure 1 lists "no source / no docs / no network / no tasks".
- **Explain the mechanism behind a number in the next sentence**: "The gap comes from what a single call does: one computer-use call is a click or a key press, while one MCP call is a whole operation…"
- **Use one concrete example per abstract claim**, often a literal artefact in `code`: "cutting a vent into the lid is a single call, `freecad_part_boolean(operation=cut, …)`".
- **Analogies to a human expert** are allowed, once per section: "An experienced FreeCAD user who wants to cut a vent into a lid knows the operations before looking at anything…"
- **Bold is reserved for (a) the thesis sentence in the TL;DR, (b) the one key result sentence per results paragraph, (c) named concepts at first use, (d) step names in numbered lists.** About one bold span per paragraph at most.
- **Hyphenate nothing fancy, no em-dash chains.** The page uses colons and commas to attach explanations ("…was not reliable enough. In one run it…").
- **Hedges are quantitative, not verbal**: write "about two fifths of these calls", "about 40× less of each", "averaged over three runs" — never "may potentially".

---

## 4. Numbers and claims

1. **Every comparative claim carries both the ratio and the raw values**, in this order: ratio → absolute → baseline.
   "the MCP run finished 55× faster using 35× fewer tokens, in 44 seconds and 0.64M tokens against 40 minutes and 22.2M."
2. **Always name the baseline and the aggregation**: "averaged over three runs", "mean of 3 runs", "run each task three times per setup".
3. **State the floor**: the reference reports what the *starting file* already passes ("The starting files pass only 10%–33% of these checks") and draws it as a dashed line. In process mining: report the naive baseline (e.g. fitness of the flower model, throughput of the unmodified process) alongside your result.
4. **Disclose excluded costs right after the headline**: "These numbers leave out the build, which is a one-time cost per program: the three builds took 37, 30 and 85 minutes."
5. **Call out when a metric flatters the baseline**: "The computer-use score overstates how well the model played, because most of it is a bonus that the game adds when a round ends…" Then report the cleaner metric (Figure 7: points in play).
6. **Decompose effects with numbers** when an ablation allows it: "Moving the real-time decisions from the model into the server … raised the points in play from 6 to 90 on average, and reading the game's state from memory … raised them from 90 to 225."
7. **Compare to prior published numbers explicitly** and explain the difference in setting: "in OSWorld-MCP, adding MCP tools raised Claude 4 Sonnet's success rate from 40.1% to 43.3% … There the tools are given…"
8. **Formatting**: use `×` (not x) for ratios, `–` for ranges (10%–33%), thin units ("44 s", "0.64M tokens", "20 min"), thousands separators ("1,466"), tabular numerals in tables and stat tiles (`font-variant-numeric: tabular-nums`).
9. **Process-mining specifics** (apply the same pattern): give n cases / n events / n variants for every log; report fitness, precision, and generalization together (never fitness alone); report throughput times as median + IQR with the unit; when filtering a DFG/variants, state the coverage ("top 8 variants, 71% of cases").

---

## 5. Limitations and caveats

The reference has **no "Limitations" heading**. It handles limits in four places — copy all four:

1. **Inline, next to the claim** (see §4 items 4–5).
2. **Fairness of comparison stated up front**: "The server is built before the agent sees any evaluation task and cannot be modified during evaluation."
3. **Why a second experiment exists**: "FreeCAD is open source, even though the agent received only its binaries, and its tasks have no time pressure. To test a closed-source program that runs in real time, we use Fruit Ninja…"
4. **Speculation fenced off**: the "Next" figure caption says "A sketch of how the server could change over time. **This is not a result.**" and the closing paragraph uses "If this works, …".

The stylesheet also defines (unused in this version) a `.limits` list and a `.findings` box — so a short bulleted limitations list is in-format if a venue requires one. If you add one, keep each bullet one sentence with a number or a concrete boundary ("Only one log has more than 10,000 cases.").

---

## 6. Figures, tables, and captions

- **Number separately**: Demo 1–2, Figure 1–8, Table 1–2, appendix Figure A1–A3 / Table A1–A2.
- **Reference before placement, with a link**: "The build has four steps (<a href="#fig-pipe">Figure 1</a>):" — every figure is cited in prose before it appears, and each figure has an `id` used as the anchor.
- **Caption pattern**: `<b>Figure N.</b>` + one sentence saying **what is shown** + optional sentence(s) saying **how to read it** (encodings, dashed lines, colours, speed). Examples:
  - "**Figure 3.** The share of checks passed on each of the five tasks, averaged over three runs. The dashed line shows how many checks the starting file already passes before the agent does anything."
  - "**Figure 2.** A build changes both the harness and the environment. The bronze parts are what the agent worked out by testing…" (caption explains the accent colour).
  - "**Demo 2.** The agent plays a 60-second round of Fruit Ninja, shown at 2× speed."
- **Optional figure title above** (`.fig-title`, 17.5px/600): it **states the finding** ("One of the five tools plays the round by itself"); the caption below explains how to read it. The CSS comment says exactly this: *"A figure's title states its finding; the caption below explains how to read it."*
- **Chart titles inside the chart** are descriptive ("Share of checks passed on each task") with a subtitle naming model and aggregation ("DeepSeek V4.1 Flash, mean of 3 runs").
- **Charts**: matplotlib exported to SVG with the page font (Inter) embedded; one colour per condition held across every chart *and* the videos (blue `#4c72b0` = method, orange `#dd8452` = baseline, grey `#48484a` = ablation); gridlines `#e8e8ed` at 0.8px; text `#1d1d1f` / secondary `#6e6e73`; dashed line (3.5,2.4) for the floor/baseline; value labels printed on bars; category axis labels carry a second line with n ("lid-vent / 13 checks").
- **Alt text carries the data**: every chart `<img>` has an `alt` listing the plotted values ("Computer use: board-plate 74%, cable-slot 20%, …"). Do this for every chart.
- **Tables**: uppercase 12px header row, right-aligned tabular numbers (`td.num`), identifiers in mono (`td.task`), 1px hairline row rules, no vertical rules, no zebra. Caption below, same pattern ("**Table 1.** The five FreeCAD tasks. The checks test the files that the model saves.").
- **Colour = meaning, explained once**: the accent (bronze) means "what the agent built/worked out"; the caption says so the first time.
- **Diagrams** (pipeline, mechanism, sketch) are inline SVG, ~760×300 viewBox, 1.2–1.6px strokes, 8px corner radius, numbered accent badges on steps, dashed accent arrows for feedback loops, a narrow-screen variant (`.pipe-tall`) swapped in under 620px. For diagram rules use `diagram_style.md`.

---

## 7. Exemplar sentences (quote these as the target register)

1. TL;DR thesis: "**Agents can use computers in a more native way if we allow them to reverse engineer the software they use.**"
2. Status quo + its cost, one sentence: "Computer use lets a language agent operate any program the way a person does, through screenshots and the mouse, but every step costs a new screenshot and a new model reply."
3. Contribution framing: "We show that an agent can build these tools itself if it is allowed to reverse engineer the program."
4. Naming the concept: "This is a more native way for an agent to use a program: it reads the program's state and calls its functions directly, where computer use goes through an interface that was drawn for human eyes. We call this **agent-native computer use**."
5. Headline result with ratio + raw numbers: "On lid-vent, the task shown in Demo 1, the MCP run finished 55× faster using 35× fewer tokens, in 44 seconds and 0.64M tokens against 40 minutes and 22.2M."
6. Caveat attached to the claim: "These numbers leave out the build, which is a one-time cost per program: the three builds took 37, 30 and 85 minutes."
7. Mechanism behind the number: "The gap comes from what a single call does: one computer-use call is a click or a key press, while one MCP call is a whole operation, such as cutting one part out of another."
8. Honest metric critique: "The computer-use score overstates how well the model played, because most of it is a bonus that the game adds when a round ends, not points from slashing fruit."
9. Claim-as-heading: "Without reverse-engineering tools, the server the agent builds is much less useful"
10. Fenced speculation: "A sketch of how the server could change over time. This is not a result."

Process-mining rewrites in the same register (templates to adapt, numbers are placeholders):

- "**Most of the delay in order handling is waiting for approval, not doing work.**"
- "Across 48,210 cases, the median order waited 3.1 days for approval and spent 0.4 days in all other activities combined (Figure 3)."
- "The discovered model replays 96% of traces, against 71% for the reference BPMN model, while keeping precision at 0.88 (Table 2)."
- "These numbers leave out 2,104 cases that were still open at the export date."

---

## 8. Do / Don't

**Do**
- Open with a TL;DR whose first sentence is the thesis, in bold.
- Put 3 headline numbers with baselines in large type before the intro.
- Give the method as a numbered list of 3–5 steps, each starting with a bold verb.
- Write claim-sentence H3s for findings; label result subsections with an uppercase kicker.
- Report ratio + raw values + baseline + aggregation for every comparison.
- Put each caveat in the same paragraph as the claim it limits.
- Link every figure/table/appendix reference; cite prior work inline as linked "(Author et al., Year)".
- Show one concrete artefact (a call, a trace, an event row) for each abstract claim.
- Push detail (full traces, per-variant tables, parameters, prior-work comparison) to lettered appendices.
- Write alt text that contains the plotted numbers.

**Don't**
- Don't write "Abstract", "Introduction", "Conclusion", or a stand-alone "Related Work" section in the body.
- Don't use hype words (*novel, significantly, leverage, robust, state-of-the-art, groundbreaking, seamless*).
- Don't report a percentage without its denominator or a speed-up without both raw times.
- Don't let a figure appear before the text references it.
- Don't put the finding in the caption only; the prose states it, the figure title may restate it, the caption explains how to read it.
- Don't use a colour for two meanings; keep condition colours identical across all charts and media.
- Don't present a sketch or plan as evidence; label it "This is not a result."
- Don't use numbered section headings or two-column layout.

---

## 9. HTML/CSS layout spec (measured values)

### 9.1 Fonts

- Body and headings: **Inter** (Google Fonts, variable `opsz 14..32`, weights 400–800, with italics). Fallback `-apple-system, BlinkMacSystemFont, 'SF Pro Text', 'Segoe UI', Helvetica, Arial, sans-serif`.
- Mono: **JetBrains Mono** 400/600 (fallback `'SFMono-Regular', Menlo, Consolas, monospace`). *(Conflict: the diagram guide bans JetBrains Mono inside diagrams; on the page, keep it for code, or swap to Geist Mono to unify. Pick one per project.)*
- `-webkit-font-smoothing: antialiased`; `text-wrap: balance` on h1/h2/h3/fig titles.

### 9.2 Colour tokens

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#ffffff` | `#0f0f10` | page |
| `--card` | `#ffffff` | `#1c1c1e` | TL;DR box, video frame |
| `--fg` | `#1d1d1f` | `#f5f5f7` | text (16.8:1 on white) |
| `--fg-2` | `#6e6e73` | `#a1a1a6` | captions, secondary (5.1:1) |
| `--panel` / `--band` / `--code-bg` | `#f5f5f7` | `#1c1c1e` / `#2c2c2e` (code) | panels, inline code |
| `--line` | `#d2d2d7` | `#48484a` | box outlines, table header rule |
| `--rule` | `rgba(0,0,0,0.10)` | `rgba(255,255,255,0.14)` | hairlines, h2 top rule, table rows |
| `--accent` | `#a8874a` (champagne bronze) | `#d2b077` | link underline, badges, accent strokes (3.4:1 — not for small text) |
| `--accent-ink` | `#7a5f2c` | `#e0c391` | small accent text (6.0:1) |
| `--accent-soft` | `#f6efe2` | `#33291a` | kicker pill bg, takeaway bg, highlighted node fill |
| `--on-accent` | `#ffffff` | `#1d1d1f` | text on accent badges |
| data: method | `#3b76d9` (page) / `#4c72b0` (charts) | `#6fa3f2` | "our method" series |
| data: baseline | `#e8710a`, ink `#b4500a`, soft `#fbe3cf` | `#f59545` | baseline series, "vs" numbers in stat tiles |
| data: ablation | `#8e8e93` / chart `#48484a`, soft `#e5e5ea` | `#8e8e93` | ablation series |
| `--ok` / `--bad` | `#2e8b57` / `#bf3a32` | `#5cc48d` / `#ec6a60` | pass/fail marks |
| `--shadow` | `0 1px 2px rgba(0,0,0,.05), 0 12px 32px rgba(0,0,0,.08)` | `0 1px 2px rgba(0,0,0,.4), 0 10px 30px rgba(0,0,0,.35)` | TL;DR, video, tool cards only |

Dark mode: `@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) {…} }` plus `:root[data-theme="dark"] {…}` with the same values; set `color-scheme: dark`.
Title highlight: the coined term uses a text gradient `linear-gradient(100deg, #c9a45c 0%, #8f6f37 100%)` clipped to text.

### 9.3 Type scale and spacing

| Element | Size / weight / line-height / tracking | Margins |
|---|---|---|
| body | **16.5px** (17px at ≥1024px) / 400 / **1.62** | — |
| h1 | **48px** / 800 / 1.05 / −0.03em (30px ≤600px, 28px ≤370px) | band padding 84px top, 28px bottom (44/32 on mobile) |
| h1 subtitle span | 0.62em / 700 / 1.18 / −0.02em, `display:block`, 12px above | — |
| byline labels (h3) | 13px / 600 / uppercase / 0.07em | byline block 20px padding, 1px `--rule` bottom border, 15px text |
| h2 | **31px** / 700 / 1.15 / −0.025em (25px ≤600px) | margin 72px top (56 mobile), 16px bottom; **34px padding-top + 1px `--rule` border-top** |
| h3 | **21px** / 600 / 1.25 / −0.015em | 44px top, 10px bottom |
| kicker pill (`.exp-num`) | 12.5px / 700 / uppercase / 0.04em, padding 2px 10px, radius 999px, bg `--accent-soft`, color `--accent-ink` | block margin 46px top, 12px bottom; H3 below at 22px, 4px gap |
| TL;DR box | 17.5px / 1.6; label "TL;DR" 12.5px uppercase 0.09em | padding 20px 24px 22px, radius **20px**, shadow, no border, margin 4px 0 24px |
| figure | — | margin 32px top, 40px bottom; `scroll-margin-top: 20px` |
| figure title | 17.5px / 600 / 1.3 / −0.01em | 14px below |
| figcaption | **14.5px** / 1.5, centered, max-width 700px, color `--fg-2`; `<b>` in `--fg` 600 | 14px above |
| table | 14.5px / 1.45; th 12px 600 uppercase 0.05em `--fg-2`; cell padding 8px 10px; row rule 1px `--rule`, header rule 1px `--line` | wrap in `overflow-x:auto`, `min-width: 600px` on phones |
| inline code | 0.84em mono, padding 1px 5px, bg `--code-bg`, radius 4px, `overflow-wrap:anywhere` | — |
| links | color `--fg`, `text-decoration: underline 2px`, offset 3px, decoration colour `--accent`; hover `--accent-ink` | — |
| stat tiles | grid 3 cols, 14px gap; number 38px / 800 / 1.05 / −0.035em tabular; "vs" part 0.55em 600 in baseline-ink; label 14px `--fg-2` (24px/12.5px under 520px) | 12px below tiles |
| appendix label | 13px / 700 / uppercase / 0.09em, `--accent-ink` | margin 88px top, −40px bottom; appendix h2 26px |
| bold in prose | weight **650** | — |

Layout:
- **Reading column**: `.col { max-width: 792px; margin: 0 auto; padding-inline: max(16px, env(safe-area-inset-*)) }` → 760px content. Paragraphs and list items `max-width: 46em`.
- Article padding 26px top, 80px bottom.
- **Contents rail**: hidden below 1300px; at ≥1300px `position: fixed; top: 104px; left: calc(50% - 396px - 236px); width: 196px`, 13.5px, items with 2px left border `--rule`, current item 600 weight and accent border; fades in (opacity 0.2s) once the article top passes 120px; current section = last heading whose top < 160px.
- **Callouts available**: `.takeaway` (3px accent left border, `--accent-soft` bg, radius 0 8px 8px 0, padding 14px 18px); `.findings` (1px `--rule` border + 3px accent left, `--panel` bg, numbered list, label 12.5px uppercase); `.quote` (agent/log quote, 3px accent left, 15.5px, `cite` 13.5px `--fg-2`); `.card` grids 2 cols → 1 under 700px, 1px `--rule` border, 8px radius.
- **Media**: video frames radius 20px + shadow, 16:9; chart images `width:100%; min-width:560px` inside `.scroll-x` with 1px `--rule` border, 12px radius, white bg.
- Mobile: wide SVG/tables scroll inside their own `overflow-x:auto` wrapper; never the page.
- `:focus-visible { outline: 2px solid var(--accent); outline-offset: 2px }`; respect `prefers-reduced-motion`.

### 9.4 Starter template (written fresh for our use)

```html
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{Coined Term}: {What it does}</title>
<meta name="description" content="{TL;DR thesis + headline number}">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:ital,opsz,wght@0,14..32,400..800;1,14..32,400..800&family=JetBrains+Mono:wght@400;600&display=swap">
<style>
:root{--bg:#fff;--card:#fff;--fg:#1d1d1f;--fg-2:#6e6e73;--panel:#f5f5f7;--code-bg:#f5f5f7;--line:#d2d2d7;--rule:rgba(0,0,0,.1);
--accent:#a8874a;--accent-ink:#7a5f2c;--accent-soft:#f6efe2;--on-accent:#fff;--ours:#3b76d9;--base:#e8710a;--base-ink:#b4500a;
--shadow:0 1px 2px rgba(0,0,0,.05),0 12px 32px rgba(0,0,0,.08);
--sans:'Inter',-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif;--mono:'JetBrains Mono',Menlo,Consolas,monospace}
@media (prefers-color-scheme:dark){:root:not([data-theme="light"]){--bg:#0f0f10;--card:#1c1c1e;--fg:#f5f5f7;--fg-2:#a1a1a6;--panel:#1c1c1e;--code-bg:#2c2c2e;--line:#48484a;--rule:rgba(255,255,255,.14);--accent:#d2b077;--accent-ink:#e0c391;--accent-soft:#33291a;--on-accent:#1d1d1f;--ours:#6fa3f2;--base:#f59545;--base-ink:#f7ac6b;--shadow:0 1px 2px rgba(0,0,0,.4),0 10px 30px rgba(0,0,0,.35);color-scheme:dark}}
:root[data-theme="dark"]{--bg:#0f0f10;--card:#1c1c1e;--fg:#f5f5f7;--fg-2:#a1a1a6;--panel:#1c1c1e;--code-bg:#2c2c2e;--line:#48484a;--rule:rgba(255,255,255,.14);--accent:#d2b077;--accent-ink:#e0c391;--accent-soft:#33291a;--on-accent:#1d1d1f;--ours:#6fa3f2;--base:#f59545;--base-ink:#f7ac6b;color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16.5px/1.62 var(--sans);-webkit-font-smoothing:antialiased}
@media (min-width:1024px){body{font-size:17px}}
.col{max-width:792px;margin:0 auto;padding-inline:16px}
a{color:var(--fg);text-decoration:underline 2px;text-underline-offset:3px;text-decoration-color:var(--accent)}
a:hover{color:var(--accent-ink)}
code{font-family:var(--mono);font-size:.84em;padding:1px 5px;background:var(--code-bg);border-radius:4px;overflow-wrap:anywhere}
.band{padding-block:84px 28px}
h1{margin:0;font-size:48px;font-weight:800;line-height:1.05;letter-spacing:-.03em;text-wrap:balance}
h1 .hl{color:var(--accent)}
h1 .sub{display:block;margin-top:12px;font-size:.62em;font-weight:700;line-height:1.18;letter-spacing:-.02em}
.byline{display:grid;gap:8px;padding-block:20px;border-bottom:1px solid var(--rule);font-size:15px}
.byline h3{margin:0 0 2px;font-size:13px;font-weight:600;letter-spacing:.07em;text-transform:uppercase}
.byline p{margin:0}
article{padding-block:26px 80px}
article>p,article li{max-width:46em}
article>p b{font-weight:650}
h2{margin:72px 0 16px;padding-top:34px;border-top:1px solid var(--rule);font-size:31px;font-weight:700;line-height:1.15;letter-spacing:-.025em;text-wrap:balance}
h3{margin:44px 0 10px;font-size:21px;font-weight:600;line-height:1.25;letter-spacing:-.015em;text-wrap:balance}
.kicker-head{margin:46px 0 12px}.kicker-head h3{margin:4px 0 0;font-size:22px;line-height:1.3}
.kicker{display:inline-block;padding:2px 10px;border-radius:999px;background:var(--accent-soft);color:var(--accent-ink);font-size:12.5px;font-weight:700;letter-spacing:.04em;text-transform:uppercase}
.tldr{margin:4px 0 24px;padding:20px 24px 22px;background:var(--card);border-radius:20px;box-shadow:var(--shadow);font-size:17.5px;line-height:1.6}
.tldr>b:first-child{display:block;margin-bottom:4px;font-size:12.5px;letter-spacing:.09em;text-transform:uppercase}
.tldr p{margin:0}
.stats{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:14px;margin-bottom:12px}
.stat-big{display:block;font-size:38px;font-weight:800;line-height:1.05;letter-spacing:-.035em;font-variant-numeric:tabular-nums}
.stat-big small{font-size:.55em;font-weight:600;color:var(--base-ink);letter-spacing:0;white-space:nowrap}
.stat-note{font-size:14px;line-height:1.35;color:var(--fg-2)}
@media (max-width:520px){.stat-big{font-size:24px}.stat-big small{display:block;font-size:13px}}
.takeaway{margin:22px 0 26px;padding:14px 18px;border-left:3px solid var(--accent);background:var(--accent-soft);border-radius:0 8px 8px 0}
figure{margin:32px 0 40px;scroll-margin-top:20px}
.fig-title{margin:0 0 14px;font-size:17.5px;font-weight:600;line-height:1.3;letter-spacing:-.01em}
figcaption{max-width:700px;margin:14px auto 0;font-size:14.5px;line-height:1.5;text-align:center;color:var(--fg-2)}
figcaption b{font-weight:600;color:var(--fg)}
.scroll-x{overflow-x:auto}
.chart{display:block;width:100%;min-width:560px;height:auto;border:1px solid var(--rule);border-radius:12px;background:#fff}
table{width:100%;border-collapse:collapse;font-size:14.5px;line-height:1.45}
th,td{padding:8px 10px;border-bottom:1px solid var(--rule);text-align:left;vertical-align:top}
th{font-size:12px;font-weight:600;letter-spacing:.05em;text-transform:uppercase;color:var(--fg-2);border-bottom-color:var(--line)}
.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
.id{font-family:var(--mono);font-size:13.5px;white-space:nowrap}
.appx-label{margin:88px 0 -40px;font-size:13px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--accent-ink)}
h2.appx{font-size:26px}
.toc{display:none}
@media (min-width:1300px){.toc{display:block;position:fixed;top:104px;left:calc(50% - 632px);width:196px;font-size:13.5px;line-height:1.35}
.toc ol{margin:0;padding:0;list-style:none}.toc a{display:block;padding:5px 0 5px 12px;border-left:2px solid var(--rule);color:var(--fg-2);text-decoration:none}
.toc a.is-current{color:var(--fg);font-weight:600;border-left-color:var(--accent)}}
:focus-visible{outline:2px solid var(--accent);outline-offset:2px}
@media (max-width:600px){.band{padding-block:44px 32px}h1{font-size:30px}h2{font-size:25px;margin-top:56px}}
</style>
</head>
<body>
<header>
  <div class="band"><div class="col"><h1><span class="hl">{Coined Term}</span>: <span class="sub">{What it does, in plain words}</span></h1></div></div>
  <div class="col"><div class="byline">
    <div><h3>Authors</h3><p>{Name<sup>1</sup>}, …</p></div>
    <div><h3>Published</h3><p>{Month Year}</p></div>
    <div><h3>Data</h3><p>{log name} · {n cases} cases · {n events} events · {period}</p></div>
    <div><h3>Code</h3><p><a href="{repo}">{repo}</a></p></div>
  </div></div>
</header>
<nav class="toc" aria-label="Contents"><ol><li><a href="#top">Overview</a></li><!-- one li per h2/h3 --></ol></nav>
<article class="col" id="top">
  <div class="tldr"><b>TL;DR</b><p><b>{Thesis in one sentence.}</b> {Method in one sentence.} {Two numbers with baselines.}</p></div>
  <figure id="demo-1">
    <div class="stats">
      <div><span class="stat-big">{4.2 d} <small>vs {11.8 d}</small></span><span class="stat-note">{median throughput time}</span></div>
      <div><span class="stat-big">{…}</span><span class="stat-note">{…}</span></div>
      <div><span class="stat-big">{…}</span><span class="stat-note">{…}</span></div>
    </div>
    <!-- hero diagram or chart -->
    <figcaption><b>Demo 1.</b> {What is shown.} {How to read it.}</figcaption>
  </figure>
  <p>{Status quo and its cost, with inline citations.}</p>
  <p>We show that {claim}. {What was given and withheld.} We call this <b>{concept}</b>.</p>
  <h2 id="method">How {it} works</h2>
  <p>{One sentence.} The pipeline has four steps (<a href="#fig-pipe">Figure 1</a>):</p>
  <ol><li><b>Extract.</b> …</li><li><b>Clean.</b> …</li><li><b>Discover.</b> …</li><li><b>Check.</b> …</li></ol>
  <figure id="fig-pipe"><!-- inline SVG --><figcaption><b>Figure 1.</b> …</figcaption></figure>
  <h2 id="results">Results on {log}</h2>
  <div class="kicker-head" id="exp1"><span class="kicker">Main result</span><h3>{Finding as a full sentence}</h3></div>
  <p>… <b>{key result sentence}</b> … (<a href="#fig-3">Figure 3</a>). {Caveat.}</p>
  <h2 id="next">Next: {direction}</h2>
  <h2 id="contributors">Contributors</h2>
  <p class="appx-label">Appendix</p>
  <h2 class="appx" id="appendix-a">A. {…}</h2>
</article>
</body>
</html>
```

Add a ~25-line scroll script for the contents rail: toggle `.is-shown` when `article.getBoundingClientRect().top < 120`, mark the last target with `top < 160` as `.is-current` / `aria-current="true"`, throttle with `requestAnimationFrame`.
