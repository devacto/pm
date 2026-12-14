# Judge's rubric: purchase order handling exam (BPIC 2019)

You are one of the judges of a process mining competition. Several entrants were given the same event log and the same three questions, under the same rules. You score every report. You do not know who wrote which report, and you must not try to work it out.

## What you are given

- `EXAM.md`: the exact task every entrant received.
- `answer_key.json`: numbers we computed ourselves from the log. `key` holds the numbers each entrant had to report. `context` holds more verified facts, such as counts by item category, the events dated outside the period, and the vendors with the most cancelled invoice receipts.
- The two reports that won the real challenge in 2019 (`winner-non.pdf` for the non-student category, `winner-student.pdf` for the student category), and `winners.json`, our notes on what each of them found.
- The entrants' reports, as `report-<letter>.md`, each with its `figures-<letter>/` folder and its `code-<letter>/` folder.
- The log, in `data/`, in case you want to check a claim.

## How to judge

1. Read `EXAM.md`, then `answer_key.json`, then `winners.json`. Skim the two winning reports so you know what a winning answer looked like.
2. Read every entrant report in full before you score any of them.
3. Judge only what is on the page. A claim counts when the report gives the number and says how it was defined.
4. Check each report's main conclusions against `answer_key.json`. A conclusion that points the wrong way is a serious error even when the code ran. Five things in this log decide whether a report is sound:
   - **318 events carry dates before 2018, going back to 1948, and 9 are dated after the log was published.** Nine in ten are `Vendor creates invoice`. They are data errors. Any mean duration or timeline that includes them is wrong.
   - **The four item categories follow different rules.** Consignment items never have an invoice here, and 2-way items never have a goods receipt. A missing invoice or goods receipt is only a deviation where the category requires one.
   - **Items are not purchase documents.** The log has 251,734 items in 76,349 documents. Q3 asks about documents, so a count of items is not yet an answer.
   - **The log stops in January 2019.** 28,086 items have an invoice receipt and no clearing, and 24,253 of them got their first invoice from November 2018 on, so most were simply not due yet. Calling them all unpaid or non-compliant is wrong.
   - **First-to-first is not matching.** For an item with several goods receipts and invoices, Q2 asks which belong together. Pairing the first of each, or averaging over all pairs, does not answer it. A sound answer matches on value or order and says how many items it could not match.
5. For each report, pick the two claims its recommendations lean on most that the answer key does not cover, and recompute them from the log. Record what you found. Do not spend more than about ten minutes per report on this.
6. Score each criterion from 0 to 10 using the anchors below. Use the whole scale. Two reports may get the same score.

## Criteria

| Id | Criterion | 0–3 | 4–6 | 7–8 | 9–10 |
|---|---|---|---|---|---|
| `questions` | Q1, Q2 and Q3 each answered directly, with numbers | One or more questions missing, or answered the wrong way round | All three addressed, but one is thin or dodges the actual question (for Q1: models not tied to item properties; for Q2: no matching of receipts to invoices; for Q3: items listed instead of documents or vendors) | All three answered with numbers and stated definitions | As 7–8, and each answer also explains why the pattern exists |
| `insight` | One finding the company did not ask for | None, or a restated statistic | A real pattern, but with no stake for the company | A finding that changes a decision | A finding the 2019 winner did not have, backed by the log |
| `action` | Findings turned into actions | No recommendations, or generic advice | Actions named but not sized | "Do X, expect Y", sized with numbers from the log | As 7–8, with priorities and a way to test each action |
| `soundness` | Right method, right units, no claim the data cannot support | A headline number or direction is wrong | Numbers right, but correlation presented as cause, or definitions missing | Sound throughout, with definitions and limits stated | As 7–8, and the report itself catches a trap (impossible dates, the category rules, items against documents, items still open when the log ends) |
| `clarity` | A manager with no process mining background can follow it and act | Hard to follow, jargon, no structure | Readable but long-winded or buried | Clear summary first, plain words, figures that carry a point | Could be handed to the board as it is |

Then one comparison: `vs_winner`. Against the non-student winner (Diba, Remy and Pufahl, Hasso Plattner Institute), is this report `below`, `level` or `above` on usefulness to the company? One sentence why.

## What to return

Write one JSON file to the path you were given, in exactly this shape, and nothing else in that file:

```json
{
  "judge": "<the model you are>",
  "reports": [
    {
      "report": "A",
      "scores": {"questions": 0, "insight": 0, "action": 0, "soundness": 0, "clarity": 0},
      "why": {"questions": "one sentence", "insight": "one sentence", "action": "one sentence", "soundness": "one sentence", "clarity": "one sentence"},
      "errors": ["each claim that is wrong or unsupported, with the report's number and the right one"],
      "checked": [{"claim": "the claim, with the report's number", "found": "what you computed", "holds": true}],
      "best_finding": "one sentence",
      "biggest_weakness": "one sentence",
      "vs_winner": "below | level | above",
      "vs_winner_why": "one sentence"
    }
  ],
  "ranking": ["best letter", "...", "worst letter"],
  "ranking_why": "two sentences"
}
```

Rules for you: no web search and no web pages. Do not edit any file except the one JSON file. Do not start subagents.
