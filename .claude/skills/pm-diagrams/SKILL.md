---
name: pm-diagrams
description: Draw process-mining figures (process maps / DFGs, BPMN-style flows, swimlanes, object-centric views, variant charts, Sankey case splits, heatmaps, pipeline diagrams) in the house diagram-design style. Use for every diagram in a report, deck, or web page in this repo.
---

# Process-mining diagrams

The visual system is **diagram-design** by Cathryn Lavery (MIT), vendored at [.claude/skills/diagram-design](../diagram-design/SKILL.md). Load that skill and the type reference it routes you to. The project marker `.diagram-design` selects `profile: default`, the shipped skin the user chose, so skip its onboarding gate.

The full process-mining adaptation is in [docs/style/diagram_style.md](../../../docs/style/diagram_style.md) §10. Rules marked *(ext)* there are house extensions; keep them consistent.

## Non-negotiables (from diagram-design)

- Deletion is the best move. Per diagram: **≤9 nodes, ≤12 arrows, ≤2 accent elements, ≤2 callouts**. Over budget means an overview plus detail diagrams.
- Paper `#f5f5f5`, ink `#2d3142`, muted `#4f5d75`, accent `#bf4520`, link `#2e5aa8`. No shadows, no rainbow colouring, no pill-rounded boxes.
- Instrument Serif for titles, Geist 600 12px for names, Geist Mono for counts and durations (9px sublabels, 8px uppercase arrow labels).
- 4px grid. Strokes 0.8/1/1.2. Node radius 6, zones 8. Arrowheads are the 8×6 polygon. Rework and optional paths are dashed `5,4`.
- The six connector rules are automatic fails: orthogonal elbows with r=8 bends; masked labels 6–10px off the line; no overlapping routes (12px apart, a hop at crossings); separate attach points; no transit behind boxes; masks before nodes.
- Use the accessible SVG contract (`role="img"`, `<title>`, `<desc>`). Legend goes in a strip at the bottom.
- Before output, render to PNG, name at least one defect, and fix it: `python3 .claude/skills/diagram-design/scripts/self_check.py <file>` and `verify_geometry.py`.

## Process-mining mapping

| PM concept | Treatment |
|---|---|
| Activity | node, `backend` style (white fill, ink stroke) |
| Event log / OCEL / DB | `store` node |
| Source system (SAP, CRM) | `external` node |
| Bottleneck / deviation the story is about | the single `focal` (accent tint + accent stroke) |
| Rework, loop-back, undesired path | dashed muted arrow routed outside the main column |
| Start / end | filled dot r6 / ring r8 + dot r5 |
| Frequency and duration | Geist Mono sublabels: `n=12,403`, `MED 2.4D` |
| Edge frequency *(ext)* | three stroke tiers only: 1 / 1.6 / 2.4px, with thresholds in the legend |

## Pick the type

- **DFG or process map:** never reproduce the PM4Py/Graphviz layout. Pull out the nodes and edges, filter to a budget (top activities, edges ≥ x% of cases), and **state the coverage in the caption**.
- **BPMN-ish:** flowchart shapes; diamond = XOR (≤3 labelled exits), with `+` / `o` glyphs *(ext)* for AND/OR.
- **Roles, departments, handoffs:** swimlane, ≤5 lanes. The worst handoff gets the accent and its median wait time.
- **Object-centric:** the Process type, with lanes = object types and `ORD/ITM/DLV/INV` chips *(ext)*.
- **Variants:** horizontal bars of activity chips *(ext)*, ≤8 rows plus an "Other N variants" row, with one focal variant.
- **Case splits:** Sankey (3 stages, columns sum to the same total). Stage drop-off: funnel. Workload or violations over time: heatmap. Throughput trend: line. Delay causes: fishbone. Case lifecycle: state machine. Method overview: Steps rail or data-flow, left to right.

Use the `dataviz` skill for statistical charts drawn with a plotting library (dotted charts, distributions). Override its palette with the tokens above so charts and diagrams match.
