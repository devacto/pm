---
title: "Plan: the process-mining tools landscape on the command centre"
date: 2026-12-21
artifact_contract: ce-unified-plan/v1
artifact_readiness: implementation-ready
product_contract_source: ce-plan-bootstrap
execution: code
---

# Plan: the process-mining tools landscape on the command centre

Asked for by Victor on 21 Dec 2026. He wants to build a state-of-the-art process-mining tool, so he needs to know what the best tools are, who is behind them, how popular they are and, above all, what they look like.

## Goal Capsule

**Objective.** A signed-in teammate opens the command centre's `/tools/` page and can answer, for every process-mining tool that matters: what sets it apart, who builds and funds it, how popular it is, and what its screens look like. Where the real screens cannot be had without a sales call, the page says so.

**Means.** Research files per tool, written by parallel agents to one schema. Screenshots taken by us: open-source tools run on this machine against a BPI Challenge log, commercial tools captured from their public pages. A new "Tools" section built by the existing page builder. A review by Gemini 4 Neon before the final deploy.

**Authority.** Victor's request, then `CLAUDE.md`, then `PRODUCT.md`, then this plan.

**Stop conditions.** Stop and ask before creating an account on a vendor's site in Victor's name, before spending Apify credit beyond a few dollars, and before anything that would put research text or screenshots in the public repo.

## Product Contract

### Requirements

- **R1. Roster.** Cover every tool a builder of a new process-mining product must know: the commercial leaders, the suite vendors that bought a miner, the independents, the open-source and academic tools, object-centric tools, and AI-native newcomers. Say which tools were left out and why.
- **R2. Per tool.** What differentiates it. Who builds it: company, founders, where they are from, their X accounts. Who backs it: investors, funding, acquirer. Year founded. Number of users or customers where a figure exists. The most prominent customers. Its conference and where that is held.
- **R3. Popularity.** Raw signals with their date and source, never one invented score: GitHub stars and forks, PyPI or CRAN downloads, G2 and Gartner Peer Insights reviews, LinkedIn and X followers, Reddit and Hacker News mentions, analyst placement. One plain tier per tool, labelled as our reading.
- **R4. Screenshots.** Several real screens per tool. Open-source tools are run here and captured. Each tool gets a transparency grade:
  - **A, open.** The source is public and we ran it ourselves.
  - **B, try it yourself.** A free tier, trial or public demo needs no sales contact, and real screens are public.
  - **C, shown but not touchable.** Real screens are public in docs or videos, but access needs a sales contact.
  - **D, obscured.** No real product screens could be obtained. Only mock-ups, or nothing.
- **R5. Sources.** Every fact carries the address it came from. A fact that was not found is recorded as not found, not guessed.
- **R6. Published.** An index page and one page per tool on the command centre, behind the same sign-in as every other page, in the house fonts (Instrument Serif, Geist, Geist Mono), built with the `impeccable` skill in the `pm-paper` voice.
- **R7. Private.** Research text and screenshots stay out of git. They are backed up to the bucket with the other content.
- **R8. Reviewed.** Gemini 4 Neon reviews the content and pages. Its findings are applied or answered.
- **R9. So what.** The index page ends with what the landscape means for the tool we want to build.

### Out of scope

- Building the tool itself.
- Hands-on trials of commercial products that need an account. We record that a trial exists and grade the tool B.
- Task-mining and RPA products with no process-mining module. The largest are named in the left-out list.

## Planning Contract

### Key decisions

- **KTD1. Content files.** `command-centre/content/tools.json` holds the index: summary, findings, the roster order and the left-out list. `command-centre/content/tools/<slug>.json` holds one tool. Both are git-ignored and are swept into the bucket backup by the existing `content/` source. The committed `command-centre/content/TOOLS_SCHEMA.md` and `TOOLS_BRIEF.md` tell a research agent what to write, like `SCHEMA.md` and `RESEARCH_BRIEF.md` do for challenge years.
- **KTD2. Screenshots are files beside the content, served behind the sign-in.** They live in `command-centre/shots/<slug>/NN.webp` (git-ignored), are copied into `dist/shots/` and travel in the Lambda bundle. A new route `/shots/…` in `command-centre/app/src/app.mjs` answers only after the session check, from a list of files built at start-up, never from a path made out of the request. This keeps the content security policy (`img-src 'self'`) unchanged. Signed bucket links were rejected because they would need the bucket's address in the policy.
- **KTD3. Size budget.** WebP, at most 1600 px wide, about 150 kB each, at most 40 MB in total, because a direct Lambda upload stops at 50 MB zipped. `build.py` fails the build above the budget.
- **KTD4. Popularity is a table of raw signals.** A tier from 1 to 4 is our reading and is labelled so, in line with the site's rule that every claim says where it comes from.
- **KTD5. Research runs in parallel, screenshots with it.** One agent takes four or five tools, researches them and captures their screens with a shared helper (`scripts/shot.mjs`, Playwright). It looks at each image before keeping it and says what kind it is: our own run, product screen, docs screen, video frame, or marketing mock-up. Social signals (Reddit through Apify on the `deepline` CLI, Hacker News, X, the `last30days` skill) are gathered once for the whole roster by a separate pass and merged in.
- **KTD6. Build and deploy from the worktree.** The git-ignored inputs (`deploy.conf`, challenge content, `archive/`, `data/`, report PDFs, `inventory.json`) are linked in from the main checkout. After the deploy, the branch is merged to `master` and pushed, and the new content is copied to the main checkout so the next deploy from there does not drop the section.

### Assumptions

- Vendor screenshots shown on a private, sign-in-only research page for a team of a few people are fair to hold. They never go in the public repo.
- A tool whose real screens exist only inside a gated demo is graded D even if its marketing site is rich in mock-ups.

## Implementation Units

### U1. Probe the research tools and write the brief

Check what works on this machine: `deepline` Apify actors for Reddit, X and LinkedIn and their cost, the `last30days` skill, Playwright with Chrome, Docker. Write `command-centre/content/TOOLS_SCHEMA.md`, `command-centre/content/TOOLS_BRIEF.md` and `scripts/shot.mjs`. Fix the roster.

**Done when:** the helper captures a page and an image to WebP, and the roster is written down with groups.

### U2. Research and capture, in parallel

Agents write `command-centre/content/tools/<slug>.json` and `command-centre/shots/<slug>/` for their tools. Covers R2 to R5.

**Done when:** every roster tool has a file that passes `build.py --check`, with a transparency grade and at least one sourced popularity signal.

### U3. Run the open-source tools

PM4Py, ProM, bupaR, Apromore's open edition, Cortado, the object-centric tools and any other with public source: install, load a BPI Challenge log from `data/interim/`, capture real screens. Each attempt is time-boxed and its outcome is recorded either way.

**Done when:** each open-source tool is graded A with our own screens, or its page says what stopped the run.

### U4. Social signals

Reddit, Hacker News, X and the last 30 days of talk, per tool, merged into the tool files.

### U5. Pages

`build.py`: load and check tool files, view models, the size budget, copy the shots. Templates `tools.html` and `tool.html`, a "Tools" link in `base.html`, styles in `static/site.css`. `app.mjs` and `lambda.mjs`: the gated `/shots/` route, with tests in `command-centre/app/test/app.test.mjs`. `.gitignore` entries. Built with the `impeccable` skill.

**Done when:** `npm test` passes, the local preview shows the index and every tool page in light and dark, and a signed-out request for a screenshot is sent to sign-in.

### U6. Synthesis

Write `tools.json`: the summary, the comparison, the transparency ranking and what it means for our tool (R9).

### U7. Neon review, fixes, deploy

Gemini 4 Neon reviews through `delegate_task`. Apply the findings. `command-centre/deploy.sh`, then `sync_s3.py`. Check the live pages. Merge to `master` and push.

## Verification Contract

- `uv run command-centre/build.py --check` reports no problems.
- `(cd command-centre/app && npm test)` passes, including the new screenshot-route tests.
- Local preview: every tool page renders, every image loads, nothing overflows at 1280 px and at phone width.
- `git status` shows no research file or screenshot staged.
- After deploy: the live `/tools/` page redirects a signed-out visitor to sign-in, and a signed-in session sees the pages.

## Definition of Done

Every requirement R1 to R9 is met or its gap is stated on the page. The section is live, reviewed by Neon, backed up, and the code is on `master`.
