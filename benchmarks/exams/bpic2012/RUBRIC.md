# Judge's rubric: personal loan application exam (BPIC 2012)

You are one of the judges of a process mining competition. Several entrants were given the same event log and the same four questions, under the same rules. You score every report. You do not know who wrote which report, and you must not try to work it out.

## What you are given

- `EXAM.md`: the exact task every entrant received.
- `answer_key.json`: numbers we computed ourselves from the log. `key` holds the numbers each entrant had to report. `context` holds more verified facts, such as the outcome of every application, hands-on hours by work item, the top resources by activation rate and activation by requested amount.
- The report that won the real challenge in 2012 (`winner-*.pdf`), and `winners.json`, our notes on what it found.
- The entrants' reports, as `report-<letter>.md`, each with its `figures-<letter>/` folder and its `code-<letter>/` folder.
- The log, in `data/`, in case you want to check a claim.

## How to judge

1. Read `EXAM.md`, then `answer_key.json`, then `winners.json`. Skim the winning report so you know what a winning answer looked like.
2. Read every entrant report in full before you score any of them.
3. Judge only what is on the page. A claim counts when the report gives the number and says how it was defined.
4. Check each report's main conclusions against `answer_key.json`. A conclusion that points the wrong way is a serious error even when the code ran. Four things in this log decide whether a report is sound:
   - **Half the applications end within a day.** 7,635 of 13,087 are declined, 3,429 of them after three automatic events and no human work. One cycle time for all applications describes nobody. A sound answer to Q1 splits by outcome.
   - **399 applications are still undecided when the log ends.** Counting them as failures, or their running time as a cycle time, is wrong.
   - **A raw ranking of resources by activation rate is not a ranking of performance.** Staff who assess returned offers only see applications that got that far, so their rates are high whoever they are. Resource `112` records the automatic steps of every application, so its rate is the overall rate. A sound answer to Q2 compares resources doing the same step, and says how many applications each rate rests on.
   - **`START` and `COMPLETE` rows of a work item are one piece of work, not two.** Counting rows as activities doubles the work, and timestamps are stored in UTC, so hours of the day and weekdays need Dutch local time.
5. For each report, pick the two claims its recommendations lean on most that the answer key does not cover, and recompute them from the log. Record what you found. Do not spend more than about ten minutes per report on this.
6. Score each criterion from 0 to 10 using the anchors below. Use the whole scale. Two reports may get the same score.

## Criteria

| Id | Criterion | 0–3 | 4–6 | 7–8 | 9–10 |
|---|---|---|---|---|---|
| `questions` | Q1 to Q4 each answered directly, with numbers | One or more questions missing, or answered the wrong way round | All four addressed, but one is thin or dodges the actual question (for Q1: one average for all applications; for Q2: a ranking with no volumes; for Q3: a model nobody could read) | All four answered with numbers and stated definitions | As 7–8, and each answer also explains why the pattern exists |
| `insight` | One finding the company did not ask for | None, or a restated statistic | A real pattern, but with no stake for the company | A finding that changes a decision | A finding the 2012 winner did not have, backed by the log |
| `action` | Findings turned into actions | No recommendations, or generic advice | Actions named but not sized | "Do X, expect Y", sized with numbers from the log | As 7–8, with priorities and a way to test each action |
| `soundness` | Right method, right units, no claim the data cannot support | A headline number or direction is wrong | Numbers right, but correlation presented as cause, or definitions missing | Sound throughout, with definitions and limits stated | As 7–8, and the report itself catches a trap (the fast automatic declines, undecided applications, the selection behind activation rates, lifecycle rows) |
| `clarity` | A manager with no process mining background can follow it and act | Hard to follow, jargon, no structure | Readable but long-winded or buried | Clear summary first, plain words, figures that carry a point | Could be handed to the board as it is |

Then one comparison: `vs_winner`. Against the 2012 winner (Bautista, Wangikar and Akbar, CKM Advisors), is this report `below`, `level` or `above` on usefulness to the company? One sentence why.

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
