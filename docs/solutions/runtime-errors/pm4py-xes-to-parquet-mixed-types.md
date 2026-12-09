---
title: pm4py XES logs fail to write to Parquet when attributes mix types across traces
date: 2026-12-09
category: runtime-errors
module: log normalisation (src/pm/profile.py)
problem_type: runtime_error
component: data_model
symptoms:
  - "ArrowTypeError Expected bytes, got a 'float' object, Conversion failed for column case:RequestedAmount_0"
  - "pm4py warns: Install the optional requirement r4pm to import/export files faster"
  - "BPIC 2019 profile reports period_start 1948-01-26"
root_cause: data_integrity
resolution_type: code_fix
severity: medium
framework_version: "pm4py 2.7.23.16, pyarrow 26.0.1, python 3.12"
tags: [pm4py, xes, parquet, pyarrow, bpic-2020, bpic-2019, r4pm]
---

# pm4py XES logs fail to write to Parquet when attributes mix types across traces

## Problem
We convert every XES log once to Parquet (`data/interim/`) so that later analyses load in seconds. `pm4py.read_xes` produces object columns whose values mix types between traces, and `DataFrame.to_parquet` rejects them.

## Symptoms
- BPIC 2020 `PermitLog.xes.gz` fails with: `ArrowTypeError: ("Expected bytes, got a 'float' object", 'Conversion failed for column case:RequestedAmount_0 with type object')`. In XES each trace declares its own attribute types, so the same key is a string in some traces and a float in others.
- Without the `r4pm` package, pm4py falls back to a slower parser and warns about it.
- BPIC 2019 timestamps run from 1948 to 2020, so a raw min/max "period" is meaningless.

## What Didn't Work
- Forcing every object column to `str`. That would also stringify clean single-type columns and lose the real `None`/NaN.

## Solution
Convert only the columns that really mix types, and keep missing values as nulls (`src/pm/profile.py`):

```python
for col in df.columns[df.dtypes == object]:
    kinds = df[col].dropna().map(type).unique()
    if len(kinds) > 1:  # XES attributes can mix types across traces; store as text
        df[col] = df[col].map(lambda v: None if pd.isna(v) else str(v))
df.to_parquet(out, index=False)
```

Install `r4pm` (`uv add r4pm`) for the fast reader. With it, all 2011–2020 XES logs convert in under a minute in total. The largest, BPIC 2018 with 2.5M events, takes 21 s, and the 728 MB BPIC 2019 XES takes 15 s.

## Why This Works
Arrow needs one physical type per column. Mixed-type columns are rare (one column in one log here), so stringifying only those keeps numeric columns numeric everywhere else. Analyses that need the number can still `pd.to_numeric(..., errors="coerce")` the text column.

## Prevention
- After converting, check `catalog/profiles.json` against the published counts. All 2011–2020 logs match, for example BPIC 2012 with 13,087 cases and 262,200 events, and BPIC 2017 with 31,509 cases and 1,202,267 events.
- For BPIC 2019, filter to the purchase-order period before any time-based analysis. Do not trust the raw min/max timestamps.
- CSV logs (BPIC 2014, 2016) are only profiled by columns and row counts. Their case notion is an analysis decision, not a loader decision.

## Related Issues
- [Downloading BPI Challenge logs and reports](../integration-issues/4tu-bpic-dataset-acquisition.md)
