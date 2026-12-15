---
title: "One-page offers and pilot briefs: what independent cross-model review caught before sending"
date: 2026-12-15
category: workflow-issues
module: partner and pilot one-pagers (HTML rendered to PDF)
problem_type: workflow_issue
component: documentation
severity: medium
applies_when:
  - "writing a one-page offer, pilot brief, proposal slide or pitch deck page for a non-specialist reader"
  - "an intermediary will forward the page to a buyer or site manager"
  - "a draft answers a reader's stated objections or questions"
symptoms:
  - "a draft reads fine to its author but a reviewer reads the free offer as having a hidden catch"
  - "analyst jargon on a page meant for an operations reader"
  - "one price attached to two different scopes, so the reader keeps questioning the number"
  - "a revision introduces new worries that the first review never saw"
tags: [one-pager, pilot-brief, proposal, cross-model-review, pricing-scope, data-ask, hackathon]
---

# One-page offers and pilot briefs: what independent cross-model review caught before sending

## Context
On 15 Dec 2026 we wrote two one-page documents as HTML rendered to PDF with headless Chrome. One was a one-slide proposal to a prospective partner. The other was a one-page pilot brief that an intermediary forwards to the manager of a manufacturing site. It offers a free read-only process-mining study of an event-log export.

Each draft went to independent reviewers on other model families. The proposal slide had one outside reviewer, twice (first draft and revision). The pilot brief and the pricing question behind it had two reviewers from different families, run in parallel. Each got the draft, its rendered PNG, and the source notes of what the reader had actually said and asked for. The instruction was to review ruthlessly from the reader's point of view. Every round found defects the drafting model had not seen. The second review of the revised slide found new defects that the revision itself had added.

These are review findings. None of it has been tested on a real reader yet, so treat the fixes as likely improvements, not proven outcomes.

## Guidance

### Wording and price
- **Remove accidental catches.** "If it doesn't surface savings, nothing owed" was read by both reviewers as "you do owe if it finds savings". State the price unconditionally ("nothing owed whatever we find") and say why it is free (we are building our first reference cases).
- **Keep a free offer free.** Remove any upsell for later paid work from the sheet. Do not call a price a "list fee" when nobody has paid it yet. Say "planned fee later".
- **One price, one fixed scope.** The same fee was attached to a short read-only diagnostic in one place and to a multi-month build in another, and the reader kept questioning the number. Define the scope with yes/no gates a buyer can answer in ten minutes: one question or process; a small number of source files linked by one shared ID; a read-only export after a free data-readiness check; one site and a fixed set of outputs. Narrow or quote separately anything outside the gates.
- **Do not meter by data volume.** Effort follows how messy the joins are, not the row count. Metering tempts the buyer to trim history, which damages the baseline. The buyer also cannot predict the bill. Use volume only as a sanity cap inside the fixed fee.

### Language
- **Plain shop-floor words.** Flagged terms were "deterministic reconstruction", "execution graph", "multi-table raw logs", "margin leaks" and "join keys". Use an outcome headline (what the reader finds out), not a restated category label.
- **No competitor or fear in a heading.** A heading that named a chatbot planted the objection it meant to answer.

### The data ask is a recipe, not a schema
- Lead with Excel or CSV, not ERP names.
- List the exact columns in the reader's words: order or lot number, step, date and time, quantity.
- Give two or three example questions from the reader's own world, for example short shipments, line changeover downtime, quality hold to release.
- Say what not to send: customer names, recipes or formulations, wages, contracts.

### Answer security and legal questions on the page
State who signs the non-disclosure agreement, where files are kept, that they are never used to train models, when they are deleted and that deletion is confirmed in writing, and that we will fill in their IT questionnaire if they have one. A line like "no security review needed" was removed because it reads as dismissive. Any public case study needs word-for-word approval first.

### Protect the intermediary
Put the author's direct contact in the footer so the person who forwards the page is not the switchboard. Give the reader a no-pressure way out through the intermediary, with a promise of no follow-up.

### When the proposal answers someone's stated objections
Re-read it against their own words. The first draft of the partner proposal still described the role the reader had just declined.
- Put certain money ahead of hypothetical upside: lead with the guaranteed floor and exact payment dates, not a best-case total.
- Cap the time asked for and give an explicit end date.
- Split a bundled "yes" into separate small steps.
- Do not use the reader's employer as a credential, since that can create a conflict for them.
- Do not answer "this outreach will not work" with more outreach volume. Sequence proof first.

### Re-review after revising
Adding a conference hackathon as a credibility point in the main diagram and call to action raised new worries about the reader's bandwidth. The second review moved it to one plain line. Give every revision its own review pass. Put credibility items in one line, not in the spine of the diagram.

### Process notes
1. Give reviewers the reader's own words, not our summary of them.
2. Ask for the reader's likely reaction and a ranked list of fixes.
3. Where reviewers disagree, pick the simpler option and keep the other in reserve.
4. Never let a reviewer or drafter invent proof. A prior-result claim was left off the page until the real facts are supplied.
5. After every edit, re-render and look at the PNG (see the headless Chrome doc below).

## Why This Matters
The drafting model could not see its own accidental catches, jargon or scope confusion. A reader who hits one of these on a first page usually does not ask, they stop. A cheap parallel review on other model families surfaced them before anything was sent.

## When to Apply
Any one-page offer, pilot brief, proposal slide or pitch deck page that goes to a non-specialist reader. This includes the hackathon deck for an industry partner.

## Related
- [Headless Chrome HTML-to-PDF slide and PNG layout pitfalls](headless-chrome-pdf-slide-and-png-collage-rendering.md)
- [Report and diagram style system](../tooling-decisions/report-and-diagram-style-system.md)
