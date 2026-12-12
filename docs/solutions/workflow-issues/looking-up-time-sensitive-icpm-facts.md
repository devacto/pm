---
title: Looking up time-sensitive ICPM and BPI Challenge facts from the official pages
date: 2026-12-12
category: workflow-issues
module: competition research (docs/icpm-competitions.md)
problem_type: workflow_issue
component: documentation
severity: medium
applies_when:
  - "answering a question about ICPM or BPI Challenge dates, fees, deadlines or sign-up"
  - "a fact will be used to plan travel, registration or a pitch"
symptoms:
  - "a web search for the ICPM 2027 final pitch date returned 16 results, none about ICPM"
  - "the hackathon page said only February 2027, while the exact date sat on another page"
  - "a guessed URL returned a Page not found page of about 130 KB, which looked like success"
tags: [icpm, hackathon, web-lookup, registration, deadlines, verification]
---

# Looking up time-sensitive ICPM and BPI Challenge facts from the official pages

## Context
On 9 Dec 2026 we needed the final pitch date for the ICPM 2027 hackathon. Search gave nothing useful. The facts were on several official pages, each with a different level of detail, and one deadline (early-bird registration) passed a day after we looked. The current findings are in the "ICPM 2027 hackathon (the target)" section of [docs/icpm-competitions.md](../../icpm-competitions.md). This doc covers how to look them up, not the facts themselves.

## Guidance
1. **Start from the site, not from search.** Open the conference home page, read its menu links, and follow them. The working Industry Days URL came from the menu. Guessed paths (`/industry-day/`, `/industry-days/`) returned a "Page not found" page.
2. **Fetch with curl, strip the HTML, and check the page title** as well as the status. A not-found page can be about 130 KB, so size proves nothing. Some pages (`/program/`) are password-protected.
3. **Use one page per kind of fact:**

   | Fact | Page |
   |---|---|
   | Exact dates and deadlines | <https://icpmconference.org/2027/important-dates/> |
   | Programme times | <https://icpmconference.org/2027/industry-track/> |
   | Fees and price deadlines | <https://icpmconference.org/2027/registration/> |
   | Hackathon rules | <https://icpmconference.org/2027/icpm-2027-hackathon-call-for-challengeproposals/> (a shorter hackathon URL served the same page) |

4. **Know who a page is written for.** The hackathon page is a call for challenge providers, not participants. It gives only "February 2027" for the final pitches, so the exact date has to come from the key-dates page.
5. **Read the registration page whenever attendance comes up.** Price deadlines pass. The early-bird price ended on 10 Dec 2026.
6. **Record the check date next to each fact**, for example "checked 2026-12-09", so a later reader knows how stale it is.
7. **Say "not published yet" instead of inferring** from an earlier year's format. On 9 Dec there was no participant sign-up page, so the right step was to email the industry chairs (contact in the competitions doc).

## Applies when
Any question whose answer has a date or price that can change. For stable facts, such as 4TU dataset DOIs, see [4TU BPIC dataset acquisition](../integration-issues/4tu-bpic-dataset-acquisition.md).
