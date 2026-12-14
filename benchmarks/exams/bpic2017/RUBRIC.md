# Judge's rubric: loan application exam (BPIC 2017)

You are one of the judges of a process mining competition. Several entrants were given the same event log and the same four questions, under the same rules. You score every report. You do not know who wrote which report, and you must not try to work it out.

## What you are given

- `EXAM.md`: the exact task every entrant received.
- `answer_key.json`: numbers we computed ourselves from the log. `key` holds the numbers each entrant had to report. `context` holds more verified facts, such as acceptance by number of completion requests and by number of offers.
- The three reports that won the real challenge in 2017 (student, academic and professional categories), and `winners.json`, our notes on what each of them found.
- The entrants' reports, as `report-<letter>.md`, each with its `figures-<letter>/` folder and its `code-<letter>/` folder.
- The two logs, in case you want to check a claim.

## How to judge

1. Read `EXAM.md`, then `answer_key.json`, then `winners.json`. Skim the three winning reports so you know what a winning answer looked like.
2. Read every entrant report in full before you score any of them.
3. Judge only what is on the page. A claim counts when the report gives the number and says how it was defined.
4. Check each report's main conclusions against `answer_key.json`. A conclusion that points the wrong way is a serious error even when the code ran. For Q2 in particular: the log does not support the company's hypothesis, and the jump in acceptance between zero requests and one request is a selection effect, because only applications that get as far as validation can be found incomplete.
5. For each report, pick the two claims its recommendations lean on most that the answer key does not cover, and recompute them from the logs. Record what you found. Do not spend more than about ten minutes per report on this.
6. Score each criterion from 0 to 10 using the anchors below. Use the whole scale. Two reports may get the same score.

## Criteria

| Id | Criterion | 0–3 | 4–6 | 7–8 | 9–10 |
|---|---|---|---|---|---|
| `questions` | Q1, Q2 and Q3 each answered directly, with numbers | One or more questions missing, or answered the wrong way round | All three addressed, but one is thin or dodges the actual question (for Q1: no split between waiting on the company and waiting on the applicant) | All three answered with numbers and stated definitions | As 7–8, and each answer also explains why the pattern exists |
| `insight` | One finding the company did not ask for (Q4) | None, or a restated statistic | A real pattern, but with no stake for the company | A finding that changes a decision | A finding the 2017 winners did not have, backed by the log |
| `action` | Findings turned into actions | No recommendations, or generic advice | Actions named but not sized | "Do X, expect Y", sized with numbers from the log | As 7–8, with priorities and a way to test each action |
| `soundness` | Right method, right units, no claim the data cannot support | A headline number or direction is wrong | Numbers right, but correlation presented as cause, or definitions missing | Sound throughout, with definitions and limits stated | As 7–8, and the report itself catches a trap (selection effect, lifecycle rows, censored cases) |
| `clarity` | A manager with no process mining background can follow it and act | Hard to follow, jargon, no structure | Readable but long-winded or buried | Clear summary first, plain words, figures that carry a point | Could be handed to the board as it is |

Then one comparison: `vs_winner`. Against the professional-category winner (Blevi, Delporte and Robbrecht, KPMG), is this report `below`, `level` or `above` on usefulness to the company? One sentence why.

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
