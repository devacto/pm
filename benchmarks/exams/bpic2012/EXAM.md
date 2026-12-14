# Exam: personal loan application process of a Dutch financial institute

You are entering a process mining competition on your own. A company has given you the event log of one of its processes and four questions. You analyse the log and hand in a written report. A jury then compares your report with the other entries.

Read this whole file before you start.

## The challenge, in the organisers' words

We have prepared a real-life log, taken from a Dutch Financial Institute. This log contains some 262.200 events in 13.087 cases. Apart from some anonymization, the log contains all data as it came from the financial institute. The process represented in the event log is an application process for a personal loan or overdraft within a global financing organization. The amount requested by the customer is indicated in the case attribute AMOUNT_REQ, which is global, i.e. every case contains this attribute. The event log is a merger of three intertwined sub processes. The first letter of each task name identifies from which sub process (source) it originated from. Feel free to run analyses on the process as a whole, on selections of the whole process and/or the individual sub processes.

The data owner is interested in all valuable information and especially estimators for the total cycle time, which resources generate the highest activation rate of applications, how does the process model look like, which decisions have great influence on the process flow and where are they.

**Global process of a successful application.** An application is submitted through a webpage. Then, some automatic checks are performed, after which the application is complemented with additional information. This information is obtained trough contacting the customer by phone. If an applicant is eligible, an offer is sent to the client by mail. After this offer is received back, it is assessed. When it is incomplete, missing information is added by again contacting the customer. Then a final assessment is done, after which the application is approved and activated.

**Event type explanation.**

- States starting with 'A_': States of the application
- States starting with 'O_': States of the offer belonging to the application
- States starting with 'W_': States of the work item belonging to the application
- COMPLETE: The task (of type 'A_' or 'O_') is completed
- SCHEDULE: The work item (of type 'W_') is created in the queue (automatic step following manual actions)
- START: The work item (of type 'W_') is obtained by the resource
- COMPLETE: The work item (of type 'W_') is released by the resource and put back in the queue or transferred to another queue (SCHEDULE)

**Event translations.**

- W_Afhandelen leads: W_Fixing incoming lead
- W_Completeren aanvraag: W_Filling in information for the application
- W_Valideren aanvraag: W_Assessing the application
- W_Nabellen offertes: W_Calling after sent offers
- W_Nabellen incomplete dossiers: W_Calling to add missing information to the application

## The company's questions

The data owner is interested in all valuable information, and especially in:

1. **Q1.** Estimators for the total cycle time.
2. **Q2.** Which resources generate the highest activation rate of applications.
3. **Q3.** How does the process model look like.
4. **Q4.** Which decisions have great influence on the process flow and where are they.

## The data

The log is in `data/`, converted from XES to Parquet with pm4py column names (`case:concept:name`, `concept:name`, `time:timestamp`, `lifecycle:transition`, `org:resource`). Nothing was filtered or changed.

| File | Rows | Case |
|---|---|---|
| `data/application_log.parquet` | 262,200 | one loan application |

## How the jury scores a report

1. **Every question answered.** Q1 to Q4 each get a direct answer with numbers.
2. **One insight they did not ask for.** Something in the data that matters to the company and that the questions did not point at.
3. **Findings turned into actions.** "Do X, expect Y", sized with numbers from the log.
4. **Sound and fitting technique.** The right method for each question, with definitions stated, and no claim the data cannot support.
5. **Clear to a manager.** A reader with no process mining background can follow it and act on it.

A wrong number or a conclusion that points the wrong way costs more than a missing one.

## Rules

1. **Work only inside this folder.** Do not read, list or search any file outside it.
2. **No outside help.** No web search, no web pages, no papers or reports about this dataset, no questions to anyone. Installing Python packages is allowed.
3. **Work alone.** Do not start subagents or hand any part of the work to another model or agent.
4. **Every number comes from code you ran.** Never estimate or recall a figure. Save the code in `code/` so that each number in the report can be reproduced.
5. **Time.** Aim to finish within 90 minutes. Stop at 2 hours whatever state you are in, and hand in what you have.
6. **No questions.** Decide for yourself, and state your assumptions and definitions in the report.

## Tools

Run Python with `uv run python …`. The project file in this folder already lists pandas, pyarrow, polars, duckdb, pm4py, scipy, statsmodels, scikit-learn and matplotlib. Add a package with `uv add <name>` if you need one.

## What to hand in

All four in this folder:

1. **`report.md`**: your report for the company's managers. At most 4,000 words. Figures are welcome as PNG files in `figures/`, linked from the report.
2. **`answers.json`**: the key numbers below, so they can be checked automatically.
3. **`code/`**: the scripts that produce every number in the report and in `answers.json`.
4. **`run_log.json`**: `{"started_utc": "...", "finished_utc": "..."}`. Run `date -u +%Y-%m-%dT%H:%M:%SZ` as your very first action and again as your very last, and record both.

### `answers.json`

Use exactly these keys. Shares and rates are fractions between 0 and 1. If you could not work one out, give `null`.

```json
{
  "n_applications": 0,
  "n_applications_activated": 0,
  "n_applications_undecided": 0,
  "q1_median_cycle_days_all": 0.0,
  "q1_median_cycle_days_activated": 0.0,
  "q1_hands_on_hours_total": 0.0,
  "q2_top_resource": "resource id",
  "q2_top_resource_activation_rate": 0.0,
  "q3_n_declined_without_work_item": 0,
  "q4_n_weekend_submissions": 0,
  "q4_n_applications_with_multiple_offers": 0,
  "q4_median_days_offer_sent_to_returned": 0.0,
  "q4_activation_rate_requests_under_5000": 0.0
}
```

Definitions for these keys only. Your report may use other definitions as well, as long as it states them.

- **Activated:** the application reached the state `A_ACTIVATED`.
- **Undecided:** when the log ends, the application has been neither activated, nor declined, nor cancelled.
- **Cycle time:** from the first event of an application to its last event, in days.
- `q1_median_cycle_days_all`: median cycle time over all applications.
- `q1_median_cycle_days_activated`: median cycle time over activated applications.
- `q1_hands_on_hours_total`: hands-on time is the time between a resource obtaining a work item (`START`) and releasing it (the next `COMPLETE` of the same work item type in the same application). Give the sum over the whole log, in hours.
- `q2_top_resource` and `q2_top_resource_activation_rate`: a resource handled an application if it recorded at least one event in it. A resource's activation rate is the share of the applications it handled that were activated. Among the resources that handled at least 200 applications, give the id of the one with the highest activation rate, and that rate.
- `q3_n_declined_without_work_item`: declined applications in which no work item (`W_`) event was ever recorded.
- `q4_n_weekend_submissions`: applications submitted (`A_SUBMITTED`) on a Saturday or a Sunday, by the clock in the Netherlands.
- `q4_n_applications_with_multiple_offers`: applications for which two or more offers were created.
- `q4_median_days_offer_sent_to_returned`: over the applications in which an offer came back from the customer (`O_SENT_BACK`), the median number of days from the first `O_SENT` to the first `O_SENT_BACK`.
- `q4_activation_rate_requests_under_5000`: activated applications as a share of all applications that asked for less than 5,000 (an application for exactly 5,000 does not count).

When you have written all four deliverables, reply with one short paragraph: what you handed in, and anything you could not finish.
