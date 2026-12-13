# Challenge content schema

One file per BPI Challenge year: `command-centre/content/bpic<year>.json`. The site builder
(`command-centre/build.py`) joins it with `catalog/bpic.json`, `data/MANIFEST.json` and
`benchmarks/reports/MANIFEST.json`, so do not repeat dataset file lists or sha256 values here.

The page has to stand on its own if the original websites disappear. That is why the challenge
text is copied in full and every claim names where it came from.

## Rules for every field

- Plain strings only. No Markdown, no HTML. Use arrays for lists and paragraphs.
- Plain words, short sentences (12–25 words). Follow the Voice section of `.claude/skills/pm-paper/SKILL.md`.
- Numbers keep their baseline and unit: "13,087 cases, 262,200 events, Oct 2011 – Mar 2012".
- Never guess. If something was not found, leave the field `null` or `[]` and add a line to `open_gaps`.
- Every reason given for why an entry won carries a `basis`:
  - `jury`: the organisers or jury said it. `quote` holds their exact words and `source` the URL.
  - `jury` is only for words the organisers or jury published about that one report. A remark the page does not tie to a report, a compliment made after the result, or someone else's account of what the jury said is not `jury`.
  - `report`: a fact about the report itself that anyone can check. `source` is the PDF page, such as "report p. 12".
  - `reported`: someone other than the jury said it in public: a press release, a blog, a later survey. Name who in the text. `source` is their URL and `quote` their exact words, if quoted.
  - `our-reading`: our own judgement from comparing the report with the questions and the other entries. Say so in the text.
- Page references use the PDF page number as shown by a PDF viewer, not the printed page number.

## Shape

```json
{
  "year": 2012,
  "name": "BPI Challenge 2012",
  "edition": "2nd",
  "venue": "BPI Workshop at BPM 2012, Tallinn",
  "data_owner": "A Dutch financial institute",
  "process": "Applications for personal loans and overdrafts",
  "headline": "One sentence, at most 30 words: what the challenge asked and who won.",
  "why_won_headline": "One sentence, at most 35 words: the main reason the winning entry won.",
  "why_won_basis": "jury | report | reported | our-reading",

  "challenge": {
    "summary": ["Paragraph 1: who gave the data and what process it records.", "Paragraph 2: what the organisers wanted to learn."],
    "log_facts": ["13,087 cases", "262,200 events", "..."],
    "background_verbatim": ["The challenge page's own description of the process and data, copied paragraph by paragraph."],
    "questions": [
      {"id": "Q1", "verbatim": "The question exactly as the process owner wrote it.", "plain": "The same question in plain words, at most 20 words."}
    ],
    "rules": ["Deadline, categories, judging criteria, prizes, jury members, as stated on the page."],
    "source_url": "URL the text above was copied from",
    "retrieved": "2026-12-13"
  },

  "winners": [
    {
      "category": "Overall | Student | Academic | Professional | ...",
      "place": "winner, or the placing in the source's own terms (e.g. 'second in scoring order'); never an award title the organisers did not announce",
      "title": "Report title",
      "authors": ["A. Author", "B. Author"],
      "affiliation": "Organisation(s), with country",
      "report_path": "benchmarks/reports/bpic2012/winner/<file>.pdf or null if we hold no copy",
      "pages": 24,
      "tools": ["Disco", "ProM", "..."],
      "approach": ["3–6 steps, each one sentence, in the order the report takes them."],
      "answers": [
        {"question": "Q1", "answer": "What the report found, with its numbers.", "evidence": "report p. 9"}
      ],
      "key_findings": ["3–6 findings with numbers that a reader should remember."],
      "recommendations": ["What the report told the process owner to do."],
      "jury_statement": {"quote": "Exact words, or null.", "source": "URL or null"},
      "why_won": [
        {"point": "One sentence.", "basis": "jury | report | reported | our-reading", "quote": "exact words if basis is jury (or quoted from a reported source), else null", "source": "URL or PDF page"}
      ]
    }
  ],

  "context": {
    "submissions": "How many entries, and how many per category, if known.",
    "jury": ["Names and roles, if published."],
    "prize": "What the winner received, if stated.",
    "other_notable": [
      {"title": "…", "authors": "…", "note": "One sentence on what made it different.", "report_path": "path or null"}
    ],
    "surrounding": ["Things around the challenge worth knowing: sponsors, how the data was later used in research, disputes, why a category was added or dropped."]
  },

  "lessons_for_us": ["3–5 concrete things our team should copy or avoid for ICPM 2027, each tied to something in this year's result."],

  "sources": [
    {"label": "Challenge page (Wayback, 2022-12-05)", "url": "https://…", "used_for": "questions, jury statement"}
  ],
  "open_gaps": ["Anything searched for and not found, with where you looked."]
}
```
