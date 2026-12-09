# Diagram style guide (derived from cathrynlavery/diagram-design)

Source: **diagram-design** by Cathryn Lavery — gallery https://cathrynlavery.github.io/diagram-design/,
repo https://github.com/cathrynlavery/diagram-design (cloned `--depth 1` at commit `28471cd`, 2026-12-09,
skill version 2.6). No code from the repo was run.

It **is** an agent skill: `skills/diagram-design/SKILL.md` (frontmatter `name: diagram-design`,
`license: MIT`) plus 73 reference files (`references/*.md`), 7 HTML templates and ~240 example HTML
files (`assets/`), and 11 Python helper scripts (`scripts/`). It ships plugin manifests for Claude Code
(`.claude-plugin/`), Codex, Factory, Qoder and is installable with `npx skills add cathrynlavery/diagram-design`.
The gallery page is just an index of the examples; all rules live in the repo.

---

## 0. License and vendoring

- **License: MIT**, "Copyright (c) 2025 Cathryn Lavery" (`LICENSE`). SKILL.md frontmatter also says `license: MIT`.
- **Vendoring is allowed** (copy, modify, redistribute, commercial use) **provided the copyright notice and MIT permission text are kept** in all copies or substantial portions. Practical recipe:
  1. Copy `skills/diagram-design/` (6.5 MB; 5.0 MB is `assets/` examples — the templates alone are small) into e.g. `vendor/diagram-design/` or `.claude/skills/diagram-design/`.
  2. Copy `LICENSE` alongside it (or into a `THIRD_PARTY_NOTICES`/`LICENSES/diagram-design.txt`) and note the upstream URL + commit `28471cd`.
  3. If you vendor the **icons** (`references/primitive-icons.md`, `assets/icons.html`, `scripts/vendor/icons/`), also copy `THIRD_PARTY_LICENSES.md`: Tabler Icons (MIT), Simple Icons (CC0), log-z/logos (MIT), Devicon (MIT); brand logos remain trademarks of their owners. Instrument Serif (SIL OFL 1.1) is only used in the repo's logo; fonts are otherwise loaded from Google Fonts (Instrument Serif, Geist, Geist Mono are all SIL OFL).
- Scripts: `self_check.py`, `verify_geometry.py`, `export_svg.py` are **stdlib-only Python**; `export_png.py` / `export_pdf.py` need **Playwright** + a browser. Vendoring them is covered by the same MIT terms.
- Writing our own skill that *paraphrases* these rules (like this file) is fine either way; add a one-line credit ("Visual system adapted from diagram-design by Cathryn Lavery, MIT").

---

## 1. Philosophy (the rules everything else follows)

- **"The highest-quality move is usually deletion."** Every node is a distinct idea; two nodes that always travel together are one node. Every connection carries information; if layout already shows it, remove the line. Done = nothing left to remove.
- **Target density 4/10.** Above 9 nodes it is probably two diagrams (overview + detail).
- **Accent is editorial, not a flag**: 1–2 focal elements per diagram. "If you're tempted to accent 4 things, you haven't decided what's focal yet."
- **Draw only if** the reader learns more than from a paragraph or table. Lists → table/bullets; attribute-only before/after → table; one-shape diagrams → a sentence. "If a 3-column table communicates the same thing, pick the table."
- **Static by default.** The no-interaction frame must carry every fact (no hover/hidden disclosure) because PNG/print/embeds capture only that frame.
- **Before drawing, state the plan in one message**: chosen type (+ semantic pattern), size preset, and what the complexity budget forces out. In unattended runs, proceed and note the assumptions.
- **Unattended runs**: don't stall on the style-guide onboarding question; use the default skin and state beside the deliverable that it is the shipped default skin.

---

## 2. Tokens (default skin, light / dark)

Always refer to colours by **role**, never by hex, in specs; resolve to hex when emitting.

| Role | Light | Dark | Purpose |
|---|---|---|---|
| `paper` | `#f5f5f5` white-smoke | `#2d3142` | page bg, default node fill, label masks |
| `paper-2` | `#ececec` | `#393e53` | framed container bg, secondary fill |
| `ink` | `#2d3142` jet-black | `#f5f5f5` | primary text and stroke |
| `ink-strong` | `#111111` | `#111111` | text on warm accent fills |
| `muted` | `#4f5d75` blue-slate | `#bfc0c0` | secondary text, **default arrow stroke** |
| `soft` | `#5a6580` | `#949eb2` | sublabels, zone/boundary labels |
| `rule` | `rgba(45,49,66,0.12)` | `rgba(245,245,245,0.12)` | hairline borders |
| `rule-solid` | `#bfc0c0` | `rgba(191,192,192,0.25)` | stronger borders, baselines |
| `accent` | `#bf4520` burnt-tangerine | `#f08a59` | **1–2 focal elements max** |
| `accent-tint` | `rgba(191,69,32,0.08)` | `rgba(240,138,89,0.10)` | fill of accent-bordered boxes |
| `link` | `#2e5aa8` | `#739fdf` | HTTP/API/external arrows |

- Inversion rule: any `rgba(45,49,66,X)` in light becomes `rgba(245,245,245,X)` in dark, same opacity.
- **Contrast contract (WCAG 2.x)**: text ≥ 4.5:1 on its actual background (accent counts as text because it labels); large text ≥ 3:1; essential non-text marks (lines, arrows, borders, data points) ≥ 3:1; translucent colours are composited over paper before measuring. Defaults: accent 4.71, soft 5.34, link 6.13, muted 6.11 on `#f5f5f5`.
- **Series palette (multi-series charts only — radar, line, grouped bars)**: `series-1 #7c8f6f` sage, `series-2 #5e7a9b` dusty-blue, `series-3 #b8915a` mustard, `series-4 #9c6b50` rust-brown, `series-5 #6e6479` slate (dark: `#9caf8f #82a0c0 #d3ad7a #b88670 #8d8298`). Fills at 0.18 (light) / 0.22 (dark), strokes full. Accent stays reserved for the focal series. **Do not use for non-chart types.**
- **Semantic "concern" palette** (data-flow / process / high-level only, ≤3 coloured elements): `#b85450` rust-red security/governance, `#5a7d9a` slate-blue observability/quality, `#7a8c47` olive lineage/catalog, `#8c6d3f` warm-brown backup/archive. Applied as fill `rgba(C,0.06)`, stroke `rgba(C,0.35)`, title text `C`; never on focal elements, never on arrows.
- **Payload chip palette** (data-flow/process, 16×8 rx 2–3, white 5–6px text): `WB #6e6479` web, `DB #5e7a9b` dataset/raw, `TB #b8915a` table, `FL #9c6b50` file/report, `LS #4a7c59` live stream/event. Left chip = input, right chip = output.
- **Shipped presets** (same roles): `blueprint` (paper `#f4f7fb`, ink `#1a2744`, accent `#1b4f9c`), `graphite` (paper `#f3f1ec`, ink `#1c1b19`, accent copper `#a2572c`; dark `#1c1b19`/`#e89a5c`), `mono-print` (paper `#f7f7f4`, ink `#2b2b2b`, accent = heavy ink `#111111` — survives greyscale).
- Skin constraints: one accent hue; no rainbow (brand of 8 colours → paper, ink, accent + muted variants); paper is warm/neutral, **not pure white**; three families (serif + sans + mono), no more.

### Node type → treatment

| Node type | Fill | Stroke |
|---|---|---|
| `focal` (1–2 max) | `accent-tint` | `accent` |
| `backend` / step | `#ffffff` | `ink` |
| `store` (DB, log, state) | `ink @ 0.05` | `muted` |
| `external` | `ink @ 0.03` | `ink @ 0.30` |
| `input` / user | `muted @ 0.10` | `soft` |
| `optional` / async | `ink @ 0.02` | `ink @ 0.20`, dashed `4,3` |
| `security` / boundary | `accent @ 0.05` | `accent @ 0.50`, dashed `4,4` |

---

## 3. Typography

| Role | Family | Size (standard ramp) | Weight / tracking | Use |
|---|---|---|---|---|
| `title` | **Instrument Serif** | 1.75rem page H1 (28 in SVG ramp) | 400, letter-spacing −0.02em | page title only |
| `node-name` | **Geist** sans | **12px** | 600 | human-readable names |
| `sublabel` | **Geist Mono** | **9px** | 400 | port, protocol, URL, field type, counts |
| `eyebrow` | Geist Mono | 7–8px | 500, uppercase, tracked **0.18em** (0.14em in zone labels) | type tags, axis labels, lane labels |
| `arrow-label` | Geist Mono | **8px** | 400, uppercase, tracked 0.06em | arrow annotations |
| `callout` | Instrument Serif *italic* | 14px | 400 | editorial asides only (max 2) |

- Ramps by size class (title / node / sublabel / arrow / eyebrow / min node h / min gap): **standard** 28/12/9/8/8/48/24; **presentation** (slides, social) 40/16/12/12/8/64/40; **print** 32/12/9/8/8/48/24.
- Allowed exceptions: dense annotation (legend keys, axis ticks, data labels) Geist/Geist Mono 7–11px; chart series/row names Geist 600 10–11px; group headings Geist 600 14px. Nothing else.
- Font link: `https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap`. Stacks: `'Geist', system-ui, sans-serif`; `'Instrument Serif', serif`; `'Geist Mono', ui-monospace, monospace`. Offline mode: drop the link, keep stacks.
- **Mono is for technical content only** (ports, commands, URLs, field types, IDs). Names go in Geist sans. **Never JetBrains Mono.**
- Width budget for boxes: 0.60em per char sans, 0.62em mono, 1em per CJK/full-width char; round box up to a multiple of 4. If a name doesn't fit, cut the name — don't shrink the type (12px floor for CJK).

---

## 4. Geometry: grid, strokes, radii, spacing

- **4px grid (hard rule)** for node origins, widths, heights, gaps, padding. Off-grid allowed: type sizes, radii, text baselines, markers, `.5` crisp offsets, data-derived positions.
- Allowed **node sizes**: 80, 96, 112, 120, 128, 140, 144, 160, 180, 200, 240, 320. Typical node 120–160 × 48 (min height 48 standard, 64 presentation).
- **Gaps** between nodes: 20, 24, 32, 40, 48 (min 24 standard, 40 presentation). **Padding** inside boxes: 8, 12, 16.
- **Strokes**: `0.8` thin (tag outlines, leaf nodes, zone borders, legend rule), `1` default (node boxes), `1.2` strong/emphasis (arrows use 1.2; focal handoff arrows 1.2–1.4).
- **Radii**: 2 type tags and label masks, 4 small tags, **6 node boxes**, 8 containers/zones/rings/state nodes, 20 flowchart start/end ovals. **Max radius 6–10; never pill-rounded boxes (`rounded-2xl`)**; type tags are rectangles `rx=2`, not pills.
- **No shadows anywhere.** Borders instead.
- Canvas presets (viewBox, all divisible by 4): `doc-inline` 960×600 (default), `doc-wide`/`slide-16x9` 1280×720, `slide-4x3` 1024×768, `social-og` 1200×632, `social-square` 1080×1080, `print-a4-landscape` 1120×792, `print-a3-landscape` 1584×1120, `print-letter-landscape` 1056×816, `fit` = content bbox rounded up to 4 + 40px margin each side + 60px legend strip. Charts use `0 0 1000 500`.
- **Safe areas**: 40px outer margin; bottom 60px is the legend strip only (64px all sides for social-og; bottom 80px clear on slides with footers).
- **Background**: one `<rect width="100%" height="100%" fill="{paper}"/>`. Optional "dotted paper" for editorial hero diagrams only: 22×22 pattern, circle r 0.9 at `ink @ 0.10`, rect opacity 0.55–0.6.
- **Container**: diagram sits directly on page paper, no frame by default. Framed variant: `paper-2` bg + 1px `rule` + 8px radius + 1.5rem padding.

---

## 5. Primitives (exact markup)

### Arrow markers (define all, always)

```svg
<marker id="arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
  <polygon points="0 0, 8 3, 0 6" fill="{muted}"/></marker>
<marker id="arrow-accent" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
  <polygon points="0 0, 8 3, 0 6" fill="{accent}"/></marker>
<marker id="arrow-link" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">
  <polygon points="0 0, 8 3, 0 6" fill="{link}"/></marker>
<!-- small variant used by process/data-flow triggers -->
<marker id="arrow-sm" markerWidth="6" markerHeight="5" refX="5" refY="2.5" orient="auto">
  <polygon points="0 0, 6 2.5, 0 5" fill="{muted}"/></marker>
```

| Arrow | Stroke | When |
|---|---|---|
| default | `muted`, 1.2 | internal / generic |
| accent | `accent`, 1.2–1.4 | the one headline path / critical handoff |
| link | `link` | HTTP/API, external systems |
| dashed | `stroke-dasharray="5,4"` (process/arch use `4,3`, width 1) | optional, passive, return, async, rework |

Exactly one `marker-end` per path; never `marker-start`. **Draw arrows before boxes** (z-order: background → zones → arrows → arrow labels → nodes → legend).

### Six mandatory connector rules (automatic fail if broken)

1. **Orthogonal only.** Off-axis connections are right-angle elbows with quarter-arc bends `r=8` (`r=6` minimum). Straight `<line>` only when endpoints share x or y. Leave/enter each box **perpendicular** to the edge, ≥8px from a corner.
   ```svg
   <!-- right then down, two bends, mid = (x1+x2)/2 -->
   <path d="M x1,y1 H mid-8 Q mid,y1 mid,y1+8 V y2-8 Q mid,y2 mid+8,y2 H x2" fill="none" stroke="{muted}" stroke-width="1.2" marker-end="url(#arrow)"/>
   <!-- single bend: exit right, enter top of a lower box -->
   <path d="M xr,ys H xd-8 Q xd,ys xd,ys+8 V ytop" .../>
   ```
2. **Label gap.** Arrow labels ≤14 chars, ALL CAPS, centred on the segment, on an opaque `paper` mask rect (rx 2, height 12), with a **6–10px visible gap** to the stroke; beside vertical segments, never on the line; never vertical `writing-mode`.
   ```svg
   <rect x="MID_X-18" y="ARROW_Y-20" width="36" height="12" rx="2" fill="{paper}"/>
   <text x="MID_X" y="ARROW_Y-11" fill="{soft}" font-size="8" font-family="{arrow-label}" text-anchor="middle" letter-spacing="0.06em">WRITE</text>
   ```
3. **No overlaps.** No shared/stacked strokes; parallel routes ≥12px apart along their whole length; at a single crossing add a **bridge/hop** on the less important (dashed/muted) arrow: `H cx-8 a 8,8 0 0,1 16,0 H x2` (vertical: `a 8,8 0 0,0 0,16`). Never bridge both.
4. **Fan attach points.** N connectors on one edge of length L attach at `L·k/(N+1)`, ≥12px apart (8px on small boxes). No two connectors share a point.
5. **No transit behind a non-endpoint box** — reroute. Only if geometrically unavoidable: dashed `4,3`, label at the visible end, no marker on the intervening box.
6. **Mask before node.** A label mask must not overlap a node drawn after it.

### Node box

```svg
<rect x="X" y="Y" width="W" height="H" rx="6" fill="{paper}"/>                         <!-- opaque mask -->
<rect x="X" y="Y" width="W" height="H" rx="6" fill="FILL" stroke="STROKE" stroke-width="1"/>
<rect x="X+8" y="Y+6" width="28" height="12" rx="2" fill="transparent" stroke="STROKE@0.40" stroke-width="0.8"/>
<text x="X+22" y="Y+15" fill="STROKE@0.8" font-size="7" font-family="{eyebrow}" text-anchor="middle" letter-spacing="0.08em">API</text>
<text x="CX" y="CY+2" fill="{ink}" font-size="12" font-weight="600" font-family="{node-name}" text-anchor="middle">Node Name</text>
<text x="CX" y="CY+18" fill="{muted}" font-size="9" font-family="{sublabel}" text-anchor="middle">tech:port</text>
```

### Zone (group / tier / trust boundary)

```svg
<rect x="x" y="y" width="w" height="h" rx="8" fill="{ink @ 0.02}" stroke="{ink @ 0.10}" stroke-width="0.8"/>
<rect x="lx" y="y+4" width="lw" height="12" rx="2" fill="{paper}"/>
<text x="lcx" y="y+13" fill="{soft}" font-size="7" font-family="{eyebrow}" text-anchor="middle" letter-spacing="0.14em">LAYER</text>
```
≥16px between zone label and first node; max **3 flat zones** (more → swimlane). Boundary regions (VPC, trust zone) use dashed rects.

### Legend — horizontal strip at the bottom, never inside the diagram

Hairline `ink @ 0.10` 0.8px at `LEGEND_Y-8` from x=30/40 to W−30/40; "LEGEND" eyebrow 8px tracked 0.14–0.18em; items in one row ~90–160px apart; swatches 14×10 rx 2 (or 16×8 for ribbons/series), sample arrows 28px long; text Geist 8.5px `muted`. Add ~60px to viewBox height. Legend covers every encoding used — nothing extra. Remove it if the title already explains the focal.

### Annotation callout (max 2)

Italic Instrument Serif 14px (`ink`, or `accent` for focal), dashed Bézier leader `stroke-dasharray="4,3"` at `ink @ 0.40`, 2px landing dot. In margins, never across primary arrows.

### Accessible SVG contract

`<svg role="img" aria-labelledby="<slug>-title <slug>-desc">`, `<title>` is the **first child** (≤60 chars, ≈ the H1), `<desc>` one sentence about **content, not geometry**, IDs prefixed with the file slug (never bare `title`/`desc`); decorative SVG gets `aria-hidden="true"`.

### HTML wrapper

Single self-contained `.html`: embedded CSS, inline SVG, Google Fonts only external. Page header = mono eyebrow (0.66rem, 500, 0.18em, uppercase, muted) + Instrument Serif H1 (`clamp(1.5rem, 2.4vw + 0.75rem, 2rem)`, 400, −0.02em, lh 1.15). Body padding 3rem 2rem; frame max-width 1200px.
```css
.diagram-container { width: 100%; overflow-x: auto; }
svg { width: 100%; min-width: 960px; display: block; }   /* min-width == viewBox width */
@media print { .diagram-container { overflow-x: visible; } svg { min-width: 0; } }  /* after the svg rule */
```
"Full editorial" variant adds a subtitle (1rem, lh 1.55, muted, max 52ch), summary cards (white bg, 1px `rule`, radius 6, padding 1.25rem, **varied column widths e.g. `1.1fr 1fr 0.9fr`**, 7px coloured card dots, em-dash bullets, no shadow), and a mono footer (0.72rem, 0.06em, `soft`, hairline top border).

---

## 6. Complexity budgets

Universal per diagram: **≤9 nodes, ≤12 arrows, ≤2 accent elements, ≤2 callouts.** Over → split into overview + detail.
Per type (selection): swimlane ≤5 lanes; flowchart diamonds ≤3 exits; state machine transitions ≤ 2×states; tree depth ≤4, breadth ≤5; sequence ≤5 lifelines; bar ≤8 bars; line ≤5 series, 4–12 points; heatmap 3–7 rows × 3–8 cols, 1 focal cell; sankey 3 stage columns / 8 nodes / 12 flows; scatter ≤30 points; gantt ≤12 tasks; steps 3–7 with exactly 1 focal; pyramid/funnel 4–6 layers; data-flow ≤4 lanes × 6 steps, 1 labelled arrow; process ≤6 lanes × 12 steps; timeline honest spacing.
Import/detail dial: `simplified` ≤7 nodes, `balanced` ≤12 (default), `faithful` ≤24 **with 2–4 labelled zones mandatory above 9**; >24 → overview + one detail diagram per zone. Degrade ladder when over budget: decorative cells → exact duplicates (`Worker ×6`) → leaf clusters → degree-1 sinks → cross-cutting infra → split. **Report a fidelity ledger** (what was merged/collapsed/dropped) next to the deliverable.
Audience dial: `engineer` (exact names, ports), `mixed` (expanded acronyms, plain verbs — default), `executive` (capabilities, business verbs). Never invent detail to fill a slot.

---

## 7. Supported diagram types (54) and key layout rules

Architecture (+delta, +containment), IT current-state, Flowchart, Sequence, State machine (+lifecycle phase map), ER, Steps, Timeline, Git graph, Swimlane, Quadrant, Radar, Polar, Loop/flywheel, Nested, Tree, Org chart, Layer stack, Exploded axonometric, Axonometric plan, Venn, Pyramid/funnel, Bar (+dumbbell), Waterfall, Treemap (+marimekko), Unit grid, Heatmap, Line (+slopegraph, ridgeline, streamgraph, bump), Gantt, Scatter (+bubble, beeswarm, box plot), High-level, Process, Medallion, Data flow, DP integration, DP security matrix, Sankey, Fishbone, Wardley map, Kanban, User journey, Service blueprint, Deployment, Dependency graph (+arc diagram), UML class, Story map, Database schema, SBGN, Requirement traceability, Event modeling, Schedule network, Packet structure, Procedure chart. Plus 9 "semantic patterns" chosen *before* the type when behaviour matters (fan-in queue/bottleneck → Data flow; stage framework with slots → Process; lifecycle phase map → State machine; …).

Type rules most relevant to us:

| Type | Rules |
|---|---|
| **Flowchart** | Shape carries type, not colour: oval `rx=20` start/end, rect `rx=6` step, diamond decision (≤3 exits, every exit labelled; Yes right, No down), merge = filled ink dot `r=4`. Top→down. Accent on the happy path **or** the single most consequential decision. |
| **Swimlane** | One lane per actor; lane labels Geist Mono 9px tracked 0.18em in the left margin (x≈60, actor column divider at x=160); lane dividers 1px `ink @ 0.10` (outer `ink @ 0.22`); steps 80–140×48 inside the owner's lane (never across two lanes); handoffs are the important edges — accent on the one with most coupling/latency; reorder to avoid back-and-forth snaking. |
| **Process** (parametric lanes × steps) | label column 140px, step slot 112px (100px node + 12px corridor), lane height 80, header 36, node 100×64; numbered step chips 16×16 pill at top; lane key (3-letter) badge inside each node; title 9px sans 600, in→out 6.5px mono muted, tool 6.5px mono soft; IN/OUT payload chips 16×8 at node bottom-left/right; arrows exit RIGHT → corridor → enter TOP/BOTTOM, 8px bend, unlabelled; one focal step + one focal node; ≤3 extra concern-coloured elements; avoid crossings by reordering, not by detours; alternating lane tints `ink @ 0.018`. |
| **State machine** | States `rx=8`; start = filled ink dot r 6; end = ring r 8 + dot r 5; transitions labelled `event [guard] / action`; self-loops curve above; "from any state" → one annotation, not N arrows; accent on error state or happy completion. |
| **Sankey** | Exactly 3 stage columns; node bars 12px wide, solid `ink`; flows are filled ribbons with both Bézier controls at the column midpoint (`C midX,y0 midX,y1 tx,y1`); **no arrowheads**; ordinary ribbons `muted @ 0.18`, the one focal path `accent @ 0.28`; one px-per-unit `k` for the whole chart; min ribbon 4px (fold smaller into "other"); columns must sum to the same total; labels: col 1 left/end-anchored, col 2 centred in gutter, col 3 right/start-anchored. |
| **Heatmap** | Cells 116×56, gap 4; one ink ramp `opacity = max(0.07, v/max × 0.65)` (non-focal range 0.05–0.70); exactly one focal cell `accent @ 0.85`; value text flips to paper at fill ≥ 0.40; no rainbow/diverging ramps for unsigned data; state every row/column included. |
| **Bar** | viewBox 1000×500, margins L80 B60 T40 R40; 4–8 bars, bar ≥50% of pitch (pitch 110, bar 72); gridlines `ink @ 0.08` 0.8px; baseline `ink @ 0.25`; bars `muted @ 0.15` + `muted` stroke; one focal bar in accent; y-axis starts at 0; labels ≤45° rotation, else go horizontal. |
| **Line** | Same plot box; 4–12 points; focal series accent 1.8px with r 4 dots, others series palette 1.2px, no dots; ≤5 series; polylines not splines; slopegraph for exactly two states; bump for rank changes. |
| **Timeline / Gantt** | Honest time scale (unequal intervals spaced unequally; break the axis visibly). Gantt: label column 180px, rows 40px, bars 24px rx 4, phases as zone rects, one focal bar, optional dashed "today" line. |
| **Steps** | One rail, 3–7 stages, exactly one focal, two-digit numbers, ≤2 lines × 26 chars description, no arrows between stages (the rail implies order). |
| **Architecture / Data flow / Medallion / High-level** | Group by tier; one primary direction (L→R or T→D); dashed boundary rects; ≤3 flat zones; 1–2 focal nodes; data-flow focal = one step + one node + one labelled arrow. |
| **Pyramid/funnel** | 4–6 trapezoid layers 56–72px tall, honest widths for real data, drop-off % as side annotation, accent on one layer only. |
| **Fishbone** | Causes of one effect grouped into ≤6 bones × 3 sub-causes. |

---

## 8. Universal anti-patterns ("AI slop" list)

Dark mode + cyan/purple glow · JetBrains Mono as blanket "dev" font · identical boxes for every node · legend floating inside the diagram · arrow labels without a mask · vertical `writing-mode` text · three equal-width summary cards · **any shadow** · `rounded-2xl` boxes · accent on every "important" node · hover/`:target` hidden disclosure · reproducing Mermaid/Graphviz auto-layout · any breach of the six connector rules (diagonals, labels touching strokes, overlapping paths, shared attach points, transit behind boxes, masks under later nodes) · per-flow/per-category rainbow colouring · truncated y-axis · smoothed splines on sampled data · fake equal spacing on time axes.

## 9. Pre-output checklist (taste gate)

- Right type? Would a table or paragraph do? Type reference loaded? Plan (type, size, cuts) stated?
- **Remove test**: can any node, merge, arrow, or label go?
- Accent on ≤2 elements; legend covers exactly what is used; within budget.
- Six connector rules hold; no box overlaps; arrows drawn before boxes; every arrow label masked; legend is a bottom strip with ~60px extra viewBox.
- 4px grid; type sizes on the ramp; names in Geist, technical strings in Geist Mono, title in Instrument Serif.
- `min-width` = viewBox width inside a local `overflow-x:auto` wrapper; print rule after it.
- Accessible SVG contract satisfied.
- Render to PNG at scale 1 in a temp dir and **name at least one defect** (clipped text, stray labels, connectors crossing boxes, uneven gaps, dense cluster next to empty band, content at the edge); fix by restructuring (flow direction, regroup, shorten labels, merge parallel edges) before nudging coordinates; max two re-renders. Upstream tools: `python3 scripts/self_check.py <file>`, `python3 scripts/verify_geometry.py <file>`, `python3 scripts/export_png.py <file> <tmp>/preview.png 1`.

---

## 10. Adapting to process-mining figures

General mapping: **activity = node (`backend` treatment, rx 6)**; **event log / OCEL / database = `store` node**; **source system (ERP, CRM) = `external`**; **bottleneck, deviation, or the activity the paper is about = the single `focal`**; **rework / loop-back / undesired path = dashed `5,4` muted**; **conformant/happy path = accent arrows (only if it is the story)**. Frequencies and durations are technical values → **Geist Mono** sublabels and arrow labels.

Rules marked *(ext)* are our extensions, not in the upstream skill — keep them consistent across figures.

### 10.1 Process map / directly-follows graph (DFG)

- Base grammar: **Flowchart + Architecture connectors**, top→down or left→right (pick one per paper and hold it).
- Start/end: filled ink dot r 6 (start) and ring r 8 + dot r 5 (end), as in State machine — not BPMN circles of different stroke weights.
- Activity box 120–160 × 48: name Geist 12/600; sublabel mono 9px `n=12,403 · 100%` (frequency view) or `MED 2.4D` (performance view).
- Edge labels (mono 8px caps, masked, 6–10px gap): case count (`8,912`) or median duration (`MED 1.2D`). Label only edges that matter; a DFG with every edge labelled breaks the "remove label" test.
- *(ext)* Edge frequency by stroke width in three tiers only: 1 / 1.6 / 2.4 px (≤33rd, ≤66th, top percentile), legend shows the three tiers with thresholds. Never continuous widths (it collides with the 1–1.2 px stroke system and makes elbows uneven).
- Self-loops: small arc above the box (state-machine rule). Back edges (rework) dashed and routed outside the main column, ≥12px from other routes; bridge where they cross.
- Budget: ≤9 activities, ≤12 edges at `balanced`. Real DFGs are bigger → filter by activity/edge frequency or top-k variants and **state coverage in the caption** ("Top 8 activities, edges ≥ 2% of cases; 84% of events shown"). For up to 24 activities use `faithful` with 2–4 labelled zones (e.g. ORDER / DELIVERY / INVOICE phases); beyond that, overview + per-phase detail diagrams.
- One focal: the bottleneck activity (accent-tint fill + accent stroke) **or** the costliest edge (accent stroke + accent label) — not both, max 2 accents total.
- Don't reproduce PM4Py/Graphviz/Celonis auto-layout; redraw (extract nodes/edges, discard coordinates).

### 10.2 BPMN-ish flows

- Use Flowchart shapes: oval `rx=20` start/end events, rect `rx=6` tasks, **diamond = exclusive gateway** (≤3 exits, every exit labelled with its condition in mono caps), merge dot r 4 for joins.
- *(ext)* Parallel gateway: same diamond with a `+` glyph (1px ink, 10px arms); inclusive gateway: `o` glyph. Define them in the legend. Don't mix diamond-as-decision with Procedure-chart diamond-as-inspection in one figure.
- Message flows between pools → dashed `link` arrows; sequence flows → solid `muted`.
- Pools/lanes → follow the Swimlane rules below.

### 10.3 Swimlanes (roles, departments, object types)

- ≤5 lanes; label each lane in the left margin (mono 9px, 0.18em) with 160px actor column; 1px dividers.
- A task belongs to exactly one lane. Cross-lane handoffs are where waiting happens → put the median handoff time on the 1–2 handoffs that matter (mono label) and accent the worst one.
- For **object-centric** views use the **Process** grammar: lanes = object types (ORDER, ITEM, DELIVERY, INVOICE) or roles, columns = numbered stages, lane key badge = 3-letter object type, IN/OUT chips = objects consumed/produced (reuse chip shapes; *(ext)* recolour codes to `ORD`/`ITM`/`DLV`/`INV` using the payload chip palette order `#5e7a9b`, `#b8915a`, `#9c6b50`, `#4a7c59`).

### 10.4 Variant charts

Not an upstream type; build from **Bar (horizontal) + Steps-rail chips** *(ext)*:
- One row per variant, sorted by case count descending; ≤8 rows (bar cap), last row "Other N variants" aggregated.
- Left: the variant as a sequence of small activity chips (rect 24–32 × 16, rx 2, 4px gaps, mono 7–8px abbreviations of activity names — define abbreviations in the legend). Chips use `ink @ 0.05` fill + `muted` stroke; **no colour per activity** (rainbow ban). If activity identity must be colour-coded, use the series palette for ≤5 activities and grey for the rest.
- Right: horizontal bar for case count / share (`muted @ 0.15` + muted stroke; one focal variant — e.g. the happy path or the costliest deviation — in accent), value label mono 8px at bar end, axis from 0.
- Optional third column: median throughput time (mono, right-aligned, tabular).
- Caption states coverage ("8 most frequent of 1,214 variants, 63% of cases").

### 10.5 Other PM charts

- **Case flow splits** (e.g. created → approved/rejected → paid/cancelled): **Sankey**, exactly 3 stages, columns sum to the same case total, one accent path.
- **Conversion through stages** with no merges: **funnel** with honest widths and drop-off % on the side.
- **Activity × period, resource × activity workload, conformance violations by rule × month**: **Heatmap**, one ink ramp, one focal cell, every row/column listed.
- **Throughput time trend**: **Line**, ≤5 series, focal series accent, y from 0 when magnitude matters.
- **Dotted chart / case timelines**: Timeline/Gantt rules (honest time axis, ≤12 rows); for full logs use a plotting library and keep the palette (ink ramp + one accent) rather than squeezing into the 30-point scatter budget.
- **Root causes of delay**: **Fishbone** (≤6 categories × 3).
- **Case lifecycle** (open → waiting → rework → closed/cancelled): **State machine / lifecycle phase map**.

### 10.6 Pipeline / architecture figures

- **Architecture** or **Data flow** grammar, left→right: `external` source systems (SAP, Salesforce) → `store` event log / OCEL → processing steps (`backend`: Extract, Clean, Discover, Check) → outputs (model, report). Tools as mono sublabels (`pm4py · ocpa`, `duckdb`), not as node names.
- ≤3 zones (e.g. SOURCES / PIPELINE / OUTPUTS); one focal node (the novel step); feedback loops dashed accent only if the loop is the contribution (the Agent-Native page draws its build loop this way: dashed accent feedback arrows inside a dashed container).
- For a numbered method overview (3–7 stages, no branching), prefer **Steps** (rail, one focal stage) over boxes and arrows.

### 10.7 Embedding in the web paper (`writing_style.md`)

The paper template uses a white page (`#ffffff`), Inter, and a bronze accent; diagram-design defaults to `#f5f5f5` paper, Geist/Instrument Serif, and tangerine accent. Choose one per project:
- **Option A (consistent diagrams):** keep the diagram-design default skin and place each SVG in the framed variant (`paper-2` container, 1px rule, radius 8) so the off-white reads as a figure panel.
- **Option B (match the paper):** make a profile: `paper #ffffff` (the one deliberate exception to "not pure white", because the figure must sit seamlessly on the page), `ink #1d1d1f`, `muted #6e6e73` (5.1:1), `soft #6e6e73`, `rule rgba(0,0,0,0.10)`, `accent #8f6f37` (bronze darkened to 4.67:1 so it can label; use `#a8874a` only for fills/strokes ≥3:1), `accent-tint #f6efe2`, `link #2e5aa8`. Keep Geist/Geist Mono inside diagrams, or swap to Inter + a non-JetBrains mono; don't mix both sans families in one figure.
- Either way: data colours in result charts follow the paper's condition palette (method blue / baseline orange / ablation grey), and diagrams follow the one-accent rule.
