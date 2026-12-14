# Exam: purchase order handling at a multinational coatings and paints company

You are entering a process mining competition on your own. A company has given you the event log of one of its processes and three questions. You analyse the log and hand in a written report. A jury then compares your report with the other entries.

Read this whole file before you start.

## The challenge, in the organisers' words

This challenge provides participants with a real-life event log, and challenges them to analyze these data using whatever techniques available, focusing on one or more of the process owner's questions or proving other unique insights into the process(es) captured in the event log.

### The process

We collected data from a large multinational company operating from The Netherlands in the area of coatings and paints and we ask participants to investigate the purchase order handling process for some of its 60 subsidiaries. In particular, the process owner has compliance questions.

In the data, each purchase order (or purchase document) contains one or more line items. For each line item, there are roughly four types of flows in the data:

- **3-way matching, invoice after goods receipt.** For these items, the value of the goods receipt message should be matched against the value of an invoice receipt message and the value put during creation of the item (indicated by both the GR-based flag and the Goods Receipt flags set to true).
- **3-way matching, invoice before goods receipt.** Purchase Items that do require a goods receipt message, while they do not require GR-based invoicing (indicated by the GR-based IV flag set to false and the Goods Receipt flags set to true). For such purchase items, invoices can be entered before the goods are receipt, but they are blocked until goods are received. This unblocking can be done by a user, or by a batch process at regular intervals. Invoices should only be cleared if goods are received and the value matches with the invoice and the value at creation of the item.
- **2-way matching (no goods receipt needed).** For these items, the value of the invoice should match the value at creation (in full or partially until PO value is consumed), but there is no separate goods receipt message required (indicated by both the GR-based flag and the Goods Receipt flags set to false).
- **Consignment.** For these items, there are no invoices on PO level as this is handled fully in a separate process. Here we see GR indicator is set to true but the GR IV flag is set to false and also we know by item type (consignment) that we do not expect an invoice against this item.

Unfortunately, the complexity of the data goes further than just this division in four categories. For each purchase item, there can be many goods receipt messages and corresponding invoices which are subsequently paid. Consider for example the process of paying rent. There is a Purchase Document with one item for paying rent, but a total of 12 goods receipt messages with (cleared) invoices with a value equal to 1/12 of the total amount. For logistical services, there may even be hundreds of goods receipt messages for one line item.

Overall, for each line item, the amounts of the line item, the goods receipt messages (if applicable) and the invoices have to match for the process to be compliant.

### The data

We collected over 1,5 million events for purchase orders submitted in 2018. The data shows the purchase to pay process (without the approval workflow of the PO's and the invoices). The data refers to many different categories of goods and services and include many different types of vendors.

Of course, the log is anonymized, but some semantics are left in the data, for example:

- The resources are split between fully anonymized batch users and normal users. The batch users are automated processes executed by different systems. The normal users refer to human actors in the process.
- The values of each event are fully anonymized from the original data using a linear translation respecting 0, i.e. addition of multiple invoices for a single item should still lead to the original item worth (although there may be small rounding errors for numerical reasons).
- Company, vendor, system and document names and IDs are again fully anonymized in a consistent way throughout the log. The company has the anonymization key, so any result can be translated by them to business insights about real customers and real purchase documents.

We purposely did not anonymize the (consecutive) item IDs, the descriptions of the document type, the item type or the various text fields detailing the type of spending. This allows the participants to the challenge to get the most out of the data and to understand the context of the purchase documents and purchase items.

The case ID is a combination of the purchase document and the purchase item. There is a total of 76,349 purchase documents containing in total 251,734 items, i.e. there are 251,734 cases. In these cases, there are 1,595,923 events relating to 42 activities performed by 627 users (607 human users and 20 batch users). Sometimes the user field is empty, or NONE, which indicates no user was recorded in the source system.

For each purchase item (or case) the following attributes are recorded:

- concept:name: A combination of the anonymized purchase document id and the anonymized item id,
- Purchasing Document: The anonymized purchasing document ID,
- Item: The anonymized item ID,
- Item Type: The type of the item,
- GR-Based Inv. Verif.: Flag indicating if GR-based invoicing is required (see above),
- Goods Receipt: Flag indicating if 3-way matching is required (see above),
- Source: The anonymized source system of this item,
- Doc. Category name: The name of the category of the purchasing document,
- Company: The anonymized subsidiary of the company from where the purchase originated,
- Spend classification text: A text explaining the class of purchase item,
- Spend area text: A text explaining the area for the purchase item,
- Sub spend area text: Another text explaining the area for the purchase item,
- Vendor: The anonymized vendor to which the purchase document was sent,
- Name: The anonymized name of the vendor,
- Document Type: The document type,
- Item Category: The category as explained above (3-way with GR-based invoicing, 3-way without, 2-way, consignment).

## The company's questions

1. **Q1.** Is there a collection of process models which together properly describe the process in this data. Based on the four categories above, at least 4 models are needed, but any collection of models that together explain the process well is appreciated. Preferably, the decision which model explains which purchase item best is based on properties of the item.
2. **Q2.** What is the throughput of the invoicing process, i.e. the time between goods receipt, invoice receipt and payment (clear invoice)? To answer this, a technique is sought to match these events within a line item, i.e. if there are multiple goods receipt messages and multiple invoices within a line item, how are they related and which belong together?
3. **Q3.** Finally, which Purchase Documents stand out from the log? Where are deviations from the processes discovered in (1) and how severe are these deviations? Deviations may be according to the prescribed high-level process flow, but also with respect to the values of the invoices. Which customers produce a lot of rework as invoices are wrong, etc.?

## The data file

The log is in `data/`, converted from XES to Parquet with pm4py column names (`case:concept:name`, `concept:name`, `time:timestamp`, `org:resource`). Case attributes carry the prefix `case:`. Nothing was filtered or changed.

| File | Rows | Case |
|---|---|---|
| `data/purchase_order_log.parquet` | 1,595,923 | one purchase order item |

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

Use exactly these keys. If you could not work one out, give `null`.

```json
{
  "n_purchase_documents": 0,
  "n_items": 0,
  "n_events_dated_before_2018": 0,
  "q1_n_three_way_items_without_goods_receipt": 0,
  "q2_n_simple_items": 0,
  "q2_median_days_goods_receipt_to_invoice_receipt": 0.0,
  "q2_median_days_invoice_receipt_to_clearing": 0.0,
  "q2_n_simple_items_invoice_before_goods_receipt": 0,
  "q3_n_three_way_items_cleared_without_goods_receipt": 0,
  "q3_n_items_vendor_invoice_before_order": 0,
  "q3_n_items_invoiced_never_cleared": 0,
  "q3_vendor_most_cancelled_invoice_receipts": "vendorID_0000",
  "q3_n_documents_with_cancelled_invoice_receipt": 0
}
```

Definitions for these keys only. Your report may use other definitions as well, as long as it states them.

- **Item:** one case of the log. **Purchase document:** the order an item belongs to.
- `n_events_dated_before_2018`: events whose timestamp is earlier than 1 January 2018.
- **Three-way item:** an item in either of the two 3-way matching categories.
- `q1_n_three_way_items_without_goods_receipt`: three-way items with no `Record Goods Receipt` event.
- **Simple item:** an item with exactly one `Record Goods Receipt`, exactly one `Record Invoice Receipt` and exactly one `Clear Invoice`, so there is nothing to match.
- `q2_n_simple_items`: the number of simple items.
- `q2_median_days_goods_receipt_to_invoice_receipt`: over the simple items, the time of the invoice receipt minus the time of the goods receipt, in days, negative when the invoice came first. Give the median.
- `q2_median_days_invoice_receipt_to_clearing`: over the simple items, the median number of days from the invoice receipt to `Clear Invoice`.
- `q2_n_simple_items_invoice_before_goods_receipt`: simple items whose invoice receipt has an earlier timestamp than their goods receipt.
- `q3_n_three_way_items_cleared_without_goods_receipt`: three-way items with at least one `Clear Invoice` and no `Record Goods Receipt`.
- `q3_n_items_vendor_invoice_before_order`: items with a `Vendor creates invoice` event whose timestamp is earlier than that of the item's `Create Purchase Order Item`.
- `q3_n_items_invoiced_never_cleared`: items with at least one `Record Invoice Receipt` and no `Clear Invoice`.
- `q3_vendor_most_cancelled_invoice_receipts`: the vendor ID (the `Vendor` attribute) with the most `Cancel Invoice Receipt` events.
- `q3_n_documents_with_cancelled_invoice_receipt`: purchase documents in which at least one item has a `Cancel Invoice Receipt` event.

When you have written all four deliverables, reply with one short paragraph: what you handed in, and anything you could not finish.
