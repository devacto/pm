# Exam: loan application process of a Dutch financial institute

You are entering a process mining competition on your own. A company has given you the event log of one of its processes and four questions. You analyse the log and hand in a written report. A jury then compares your report with the other entries.

Read this whole file before you start.

## The challenge, in the organisers' words

In this challenge we provide participants with a real-life event log, and we ask them to analyze these data using whatever techniques available, focusing on one or more of the process owner's questions or proving other unique insights into the process captured in the event log.

The data is provided by a Dutch financial institute and covers its process for consumer loan applications. A new workflow system has been implemented in the company, and the system now supports multiple offers for a single application.

The event log contains all applications filed in 2016, and their subsequent handling up to February 2nd 2017. In total, there are 1,202,267 events pertaining to 31,509 loan applications. For these applications, a total of 42,995 offers were created. There are three types of events, namely Application state changes, Offer state changes and Workflow events. There are 149 originators in the data, i.e. employees or systems of the company.

For all applications, the following data is available:

- Requested loan amount (in Euro),
- The application type,
- The reason the loan was applied for (LoanGoal), and
- An application ID.

For all offers, the following data is available:

- An offer ID,
- The offered amount,
- The initial withdrawal amount,
- The number of payback terms agreed to,
- The monthly costs,
- The creditscore of the customer,
- The employee who created the offer,
- Whether the offer was selected, and
- Whether the offer was accepted by the customer.

Next to this information, many events are recorded in the log. For each (uniquely identifiable) event, the employee who caused the event is recorded, as well as a timestamp and lifecycle information. The latter is provided both in the form of the standard XES lifecycle as well as the internally used lifecycle events.

The data is provided in two files:

- The Application event log. This event log contains all events with the application as the case ID. Any event related to an offer also refers to an OfferID.
- The Offer event log. This event log contains all events related to offers, with these offers as case ID. For each offer, a corresponding application is available.

Please note that there may be multiple offers per application. However, at most one of them should always be accepted.

## The company's questions

The company is particularly interested in answers to the following questions:

1. **Q1.** What are the throughput times per part of the process, in particular the difference between the time spent in the company's systems waiting for processing by a user and the time spent waiting on input from the applicant as this is currently unclear,
2. **Q2.** What is the influence on the frequency of incompleteness to the final outcome. The hypothesis here is that if applicants are confronted with more requests for completion, they are more likely to not accept the final offer,
3. **Q3.** How many customers ask for more than one offer (where it matters if these offers are asked for in a single conversation or in multiple conversations)? How does the conversion compare between applicants for whom a single offer is made and applicants for whom multiple offers are made?
4. **Q4.** Any other interesting trends, dependencies etc.

## The data

Both logs are in `data/`, converted from XES to Parquet with pm4py column names (`case:concept:name`, `concept:name`, `time:timestamp`, `lifecycle:transition`, `org:resource`). Nothing was filtered or changed.

| File | Rows | Case |
|---|---|---|
| `data/application_log.parquet` | 1,202,267 | one loan application |
| `data/offer_log.parquet` | 193,849 | one offer |

## How the jury scores a report

1. **Every question answered.** Q1 to Q3 each get a direct answer with numbers.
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
  "n_offers": 0,
  "q1_median_application_duration_days": 0.0,
  "q1_mean_application_duration_days": 0.0,
  "q2_n_applications_with_completion_request": 0,
  "q2_acceptance_rate_no_completion_request": 0.0,
  "q2_acceptance_rate_with_completion_request": 0.0,
  "q2_hypothesis_supported": "yes | no",
  "q3_n_applications_with_multiple_offers": 0,
  "q3_share_applications_with_multiple_offers": 0.0,
  "q3_acceptance_rate_single_offer": 0.0,
  "q3_acceptance_rate_multiple_offers": 0.0
}
```

Definitions for these keys only. Your report may use other definitions as well, as long as it states them.

- **Application duration:** from the first event of an application to its last event, in days.
- **Accepted:** the application ended with the customer accepting an offer.
- **Completion request:** the applicant was asked to complete an application that was found incomplete.
- `q2_n_applications_with_completion_request`: applications with at least one completion request.
- `q2_acceptance_rate_no_completion_request`: accepted applications as a share of **all** applications that had no completion request.
- `q2_acceptance_rate_with_completion_request`: accepted applications as a share of all applications that had at least one.
- `q2_hypothesis_supported`: does the log support the company's hypothesis in Q2?
- `q3_n_applications_with_multiple_offers` and `q3_share_…`: applications for which two or more offers were created, as a count and as a share of all applications.
- `q3_acceptance_rate_single_offer`: accepted applications as a share of applications with exactly one offer.
- `q3_acceptance_rate_multiple_offers`: accepted applications as a share of applications with two or more offers.

When you have written all four deliverables, reply with one short paragraph: what you handed in, and anything you could not finish.
