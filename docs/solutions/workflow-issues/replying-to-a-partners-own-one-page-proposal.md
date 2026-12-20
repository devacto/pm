---
title: "Replying to a partner's own one-page proposal: keep their page, read the chat first, then get it reviewed"
date: 2026-12-21
category: workflow-issues
module: partner one-pagers (HTML rendered to PDF)
problem_type: workflow_issue
component: documentation
severity: medium
applies_when:
  - "a partner sent their own one-page proposal and we return a revised copy with additions"
  - "a covering message goes with the page and a chat history with the partner already exists"
  - "the page states payment dates for a partner in another timezone"
symptoms:
  - "a reviewer that never saw the chat suggests wording weaker than what the author already promised"
  - "a reply page changes a payment date the partner was already given, with no word about it in the message"
  - "a new clause spliced into the middle of the partner's own list sentence"
  - "a reviewer's cleanup deletes a term the partner wrote about their own deal"
tags: [one-pager, proposal-reply, partner, cross-model-review, chat-history, payment-dates, timezone, typography]
---

# Replying to a partner's own one-page proposal: keep their page, read the chat first, then get it reviewed

## Context
A partner sent a one-page PDF proposing their own paid three-month trial role: a monthly fee, four deliverables, a scope boundary and a preferred payment line. The author accepted it and, on 20 and 21 Dec 2026, we prepared a revised copy with two additions to send back, plus a short WhatsApp covering message.

The page was built as HTML and rendered to PDF with headless Chrome. Each render was checked with `pdfinfo` (page count), `pdftotext -layout`, `pdftotext -bbox-layout` (lowest text line) and a PNG that was actually looked at. The earlier one-page review doc covers pages we write for a reader. This case differs: the partner wrote the original, so their words and terms are the baseline.

## Guidance

### Read the chat with the partner first
This was the most costly miss. We read the chat only late, when the author asked how he addresses the partner. It changed five things:
- **Address and closing.** The author uses a nickname with a title, never the first name, and a closing line of his own. Our drafts used the first name and a closing he does not use with this person.
- **A date already given.** The author had told the partner a first payment date. The page had since moved it one day, so the covering message needed one plain sentence owning the change. Do not invent a reason.
- **A promise already made.** The author had told the partner that the partner would be "in charge of" one workstream. The page said "work with" the author, which was weaker. The first reviewer suggested that wording because it had not seen the chat.
- **What the partner is waiting for.** Data by a stated hour in his timezone, and access to an internal site. The message mentioned neither.
- **Timezone.** The partner stated it in a message. We had only inferred it from a git commit offset.

The author had also already said "i approve" twice, so the message did not accept the proposal again. It delivered the page and listed the changes.

### Follow the partner's page, in house fonts
- The partner had said an earlier document in our house format "looked very AI generated", so the author asked us to follow their format.
- Copying the page exactly, including its seven font sizes measured from the PDF, was rejected the same day as unreadable.
- What worked: keep their structure and wording (plain one-column US Letter page, centred title block, numbered paragraphs with a bold lead, no cards or diagrams) in the house fonts on three sizes only: 28pt title, 16pt headings, 10.5pt for the rest. Add `text-wrap: pretty` to avoid one-word last lines.
- Do not frame it as "Prepared for" the author's company. Use a joint working draft with both names and a "Working draft, <date>" byline, changed to "Agreed, <date>" once the partner says yes in writing. A written "agreed" is enough for a small trial between friends, and a signature request changes the tone.

### Keep the partner's own words
- **Do not splice.** Our first revision put a new clause inside one of the partner's list sentences. That mixed an imperative list addressed to the partner with third-person statements about the author. Restore their sentence exactly and put the addition in a separate sentence after it, naming who does what.
- **Do not delete their terms on a reviewer's advice.** A reviewer said a bracketed phrase in the partner's payment line sat oddly beside a payment schedule. We removed it, and the author put it back the next day because the page should play back the partner's proposal. When a reviewer objects to something the partner wrote about their own terms, tell the author the risk in one line and leave the wording unless the author decides.

### Review twice, with the chat facts in the brief
- The first cross-model review got the page, the partner's original and a call transcript. Its fixes were useful (name an owner for each added task, do not promise a final pitch that only shortlisted teams get, say what the fee covers), but one contradicted the chat it never saw (the weaker role wording above).
- The second review, on a different model, got a short list of chat facts (what the author had already promised, what the partner was waiting for, how the author writes to him) and a list of decisions the author had fixed and did not want reopened. It formed its own view first and only then read the first review, saying where they differed. It found the role mismatch, the silent date change, the missing items in the message and the spliced sentence.
- Collect the chat facts and the author's fixed decisions before the first review and put both in every brief. We passed a summary of facts, not a transcript, to keep the partner's private messages out of another service.
- Do not apply everything. Where a fix would remove something the author explicitly asked for (a learning purpose for one workstream, publishing jointly with the partner), keep the author's intent and say what was not taken and why.

### Payment dates for someone in another timezone
- Check the weekday of every date. One of ours fell on a Sunday until the dates moved.
- Say whether payments are in advance or in arrears, and who pays whom. With a joint byline, "paid by the author" alone leaves out the payee.
- Promise what the payer controls: "sent before 11 a.m. Pacific", not "to arrive before".
- Work out the deadline in the payer's timezone and say it. 11:00 Pacific in winter is 02:00 the next day in the author's timezone (15 hours apart), so he sends during his daytime on the payment date.
- Put one calendar event per payment at the deadline in the partner's timezone, with popup reminders 24 hours, 12 hours and 1 hour before. When a date on the page moves, move the events in the same turn.

### Check event facts and the page length
- Check event facts on the official page before they go on the partner's page. Our notes had an outdated remote period and assumed every team pitches. The official site gave a different start date and said only six finalists pitch in person, so the item became "if selected as finalists".
- After every edit, re-render and confirm one page and where the last line ends. One added sentence moved it from about 728pt to about 742pt of 792pt, still one page.

## Why This Matters
The chat held promises, dates and habits that no document showed. Reviewers working from the page alone gave confident advice that contradicted it, and one fix silently changed what the partner had been told. In a reply to someone's own proposal, their sentences, their terms and the author's earlier promises are the fixed points.

## When to Apply
Any reply, counter-proposal or revised copy of a document the other side wrote, especially with money, dates or a role in it and an existing chat history.

## Related
- [One-page offers and pilot briefs: what independent cross-model review caught before sending](cross-model-review-of-one-page-offers-and-pilot-briefs.md)
- [Headless Chrome HTML-to-PDF slide and PNG layout pitfalls](headless-chrome-pdf-slide-and-png-collage-rendering.md)
- [Looking up time-sensitive ICPM facts](looking-up-time-sensitive-icpm-facts.md)
