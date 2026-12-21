# Tool files: what goes in them

One file per tool: `command-centre/content/tools/<slug>.json`. Screenshots go in `command-centre/shots/<slug>/`. Both are private and git-ignored. `uv run command-centre/build.py --check` validates them.

A field that could not be found is `null` (or an empty list) and is named in `open_gaps`. Never fill a gap with a guess.

```jsonc
{
  "slug": "celonis",                     // lower case, digits and hyphens; same as the file name
  "name": "Celonis",                     // the name people use
  "product": "Celonis Process Intelligence Platform",  // the product's full current name
  "group": "leader",                     // leader | suite | independent | work-graph | newcomer | open-source | object-centric | ai-agent
  "kind": "commercial",                  // commercial | freemium | open-source | academic
  "licence": "Proprietary",              // or "AGPL-3.0", "Apache-2.0", ...
  "website": "https://www.celonis.com/",
  "one_line": "One plain sentence: what it is and who it is for.",
  "what_sets_it_apart": [                // 3 to 6 points. The real differences, not the slogan.
    {"point": "…", "source": "https://…"}
  ],
  "weak_spots": [                        // 1 to 4 points: what reviewers, users or competitors hold against it
    {"point": "…", "source": "https://…"}
  ],
  "maker": {
    "company": "Celonis SE",
    "hq": "Munich, Germany, and New York, USA",
    "founded": 2011,                     // year the tool or company started
    "status": "Independent, private",    // or "Acquired by Salesforce, closed 3 Nov 2025"
    "employees": {"value": "about 3,000", "as_of": "2026", "source": "https://…"},
    "source": "https://…"                // for company, hq, founded, status
  },
  "people": [                            // founders first, then today's leaders or lead maintainers
    {"name": "…", "role": "Co-founder and co-CEO", "from": "Germany; studied at TU Munich",
     "x": "https://x.com/…",             // null when no account was found. Never guess a handle.
     "linkedin": "https://www.linkedin.com/in/…", "source": "https://…"}
  ],
  "backing": {
    "summary": "One or two sentences: who owns it and who paid for it.",
    "total_raised": "US$2.4 billion",    // null for bootstrapped, academic or unknown
    "last_valuation": "US$13 billion (Aug 2022)",
    "investors": ["…"],
    "rounds": [{"date": "2022-08", "what": "Series D extension, US$1 billion", "led_by": "…", "source": "https://…"}],
    "source": "https://…"
  },
  "users": {"claim": "…", "as_of": "2026", "source": "https://…"},   // customers, users, downloads: the maker's own figure. null if none.
  "customers": [{"name": "Siemens", "source": "https://…"}],          // up to 10, the most prominent first
  "conferences": [{"name": "Celosphere", "where": "Munich, Germany", "when": "November each year; last held 3–5 Nov 2026", "source": "https://…"}],
  "pricing": {"public": false, "summary": "…", "source": "https://…"},
  "technology": {
    "summary": "How it mines: algorithms, data model, where it runs.",
    "object_centric": "…",              // what it does with object-centric event data; null if nothing
    "ai": "…",                          // copilots, agents, LLM features, MCP server; null if nothing
    "deployment": "…",                  // cloud only, on-premises, desktop, library
    "source": "https://…"
  },
  "analysts": [{"report": "Gartner Magic Quadrant for Process Intelligence Platforms, May 2026", "placement": "Leader", "basis": "vendor press release", "source": "https://…"}],
  "popularity": {
    "tier": 1,                           // 1 everyone in the field knows it · 2 well known · 3 known to specialists · 4 barely known
    "tier_reason": "One sentence, our reading.",
    "signals": [                         // raw numbers. Each with the day it was read and where.
      {"metric": "GitHub stars", "value": 812, "as_of": "2026-12-21", "source": "https://github.com/…", "note": null}
    ]
  },
  "transparency": {
    "grade": "B",                        // A | B | C | D, see the brief
    "reason": "One or two sentences.",
    "source_code": null,                 // repository address, or null
    "try_it": {"how": "Free plan after sign-up with a work email", "url": "https://…", "needs_sales": false},
    "docs_public": true,
    "pricing_public": false
  },
  "screens": [
    {"file": "01.webp",                  // in command-centre/shots/<slug>/
     "caption": "What the screen shows, in one sentence.",
     "kind": "product",                  // our-run | product | docs | video | mock-up | site
     "source": "https://…",              // the page, image or video it came from
     "captured": "2026-12-21"}
  ],
  "lessons_for_us": ["What a builder of a new tool should copy, avoid or beat. 2 to 4 points."],
  "open_gaps": ["What was looked for and not found."],
  "sources": [{"label": "…", "url": "https://…"}]
}
```

## Screenshot kinds

| Kind | Meaning |
|---|---|
| `our-run` | We ran the tool on this machine and captured it. |
| `product` | A real screen of the product, published by the maker (site, press kit, store listing). |
| `docs` | A real screen from the maker's documentation or help centre. |
| `video` | One frame of a public video that shows the product in use. |
| `mock-up` | A stylised or simplified drawing of the product. Not a real screen. |
| `site` | The maker's web page itself, kept when nothing better exists or to show how the product is presented. |

## Side files, merged by the builder

- `command-centre/content/tools/<slug>.run.json`: `{"attempted": true, "ran": true, "summary": "…", "steps": ["…"], "log_used": "BPI Challenge 2017", "version": "…", "screens": [ …same shape as above, kind "our-run"… ], "blockers": ["…"]}`. Written by whoever runs an open-source tool.
- `command-centre/content/tools-social.json`: `{"<slug>": {"reddit": {"posts_last_year": 12, "query": "…", "top": [{"title": "…", "url": "…", "score": 40, "subreddit": "…", "date": "…"}], "read": "one sentence on what people say"}, "hn": {"stories": 31, "top": [ … ], "query": "…"}, "x": {"handle": "…", "followers": 1234, "as_of": "…"}, "last30": "what was said in the last 30 days, or null"}}`.

## Three files for the pages of the section itself

The builder checks all three with `build.py --check`: a slug that is not a tool, a screen file that tool does not have, or a score that is not a number stops the build.

- `command-centre/content/tools.json`, the index page: `{"headline": "…", "lede": "…", "researched": "21 Dec 2026", "summary": ["…"], "findings": [{"claim": "…", "detail": "…"}], "for_us": [{"claim": "…", "detail": "…"}], "left_out": [{"name": "…", "why": "…"}], "method": ["one paragraph each"]}`.
- `command-centre/content/tools-features.json`, what users value: `{"method": "…", "sample": {"reviews_read": 773, "by_site": {"G2": 275}, "reddit_threads_read": 78, "surveys": []}, "features": [{"id": "process-map", "name": "…", "what_it_is": "…", "why_users_value_it": "…", "praise_mentions": 210, "complaint_mentions": 12, "survey_support": null, "quotes": [{"text": "…", "tool": "<slug or name>", "site": "G2", "url": "https://…", "date": "12 May 2026"}], "status": "…", "who_does_it_best": [{"slug": "<slug>", "why": "…", "source": "https://…"}], "advice": "…", "screens": [{"slug": "<slug>", "file": "01.webp", "why": "…"}]}], "complaints": [{"name": "…", "mentions": 101, "what_users_say": "…", "quotes": [], "which_tools": ["<slug>"], "opening_for_us": "…"}], "build_order": [{"name": "…", "why": "…", "features": ["<feature id>"]}], "sources": [{"label": "…", "url": "https://…"}], "could_not_reach": ["…"]}`. Features are listed most valued first: the page keeps the order of the file. A feature `id` is lower-case letters, digits and hyphens.
- `command-centre/content/tools-looks.json`, the best-looking ranking: `{"method": "…", "criteria": [{"name": "…", "what": "…"}], "ranking": [{"slug": "<slug>", "score": 83.1, "verdict": "…", "strengths": ["…"], "flaws": ["…"], "judges": [{"judge": "…", "score": "80", "note": "…"}], "best_screen": "02.webp", "basis": "7 screens."}], "not_judged": [{"slug": "<slug>", "why": "…"}], "lessons": ["…"]}`. `score` is out of 100. The page sorts by it.
