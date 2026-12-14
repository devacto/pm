"""Compute the BPIC 2019 answer key from our own Parquet copy of the log.

    uv run python benchmarks/exams/bpic2019/answer_key.py <data/interim/bpic2019>

Each key number is computed here, never copied from a report. Where a business term can be
read in more than one defensible way, every accepted reading is listed under "accept".
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
CASE, ACT, TIME, RES = "case:concept:name", "concept:name", "time:timestamp", "org:resource"
THREE_WAY = ["3-way match, invoice before GR", "3-way match, invoice after GR"]


def main(interim: Path) -> None:
    log = pd.read_parquet(next((interim / "bpi-challenge-2019").glob("*.parquet")))
    first_of_item = log.groupby(CASE).first()
    items = first_of_item.index
    category, vendor, document = first_of_item["case:Item Category"], first_of_item["case:Vendor"], first_of_item["case:Purchasing Document"]

    def count(activity: str) -> pd.Series:
        return log[log[ACT] == activity].groupby(CASE).size().reindex(items, fill_value=0)

    def first(activity: str) -> pd.Series:
        return log[log[ACT] == activity].groupby(CASE)[TIME].min().reindex(items)

    receipts, invoices, clearings = count("Record Goods Receipt"), count("Record Invoice Receipt"), count("Clear Invoice")
    cancelled = count("Cancel Invoice Receipt")
    t_po, t_gr, t_ir, t_clear = (first(a) for a in ("Create Purchase Order Item", "Record Goods Receipt",
                                                    "Record Invoice Receipt", "Clear Invoice"))
    t_vendor = first("Vendor creates invoice")
    assert (count("Create Purchase Order Item") == 1).all()

    three_way = category.isin(THREE_WAY)
    simple = (receipts == 1) & (invoices == 1) & (clearings == 1)
    gr_to_ir = ((t_ir - t_gr).dt.total_seconds() / 86400)[simple]
    ir_to_clear = ((t_clear - t_ir).dt.total_seconds() / 86400)[simple]

    before_2018_utc = int((log[TIME] < "2018-01-01").sum())
    local = log[TIME].dt.tz_convert("Europe/Amsterdam")
    before_2018_local = int((local < pd.Timestamp("2018-01-01", tz="Europe/Amsterdam")).sum())
    after_release = int((log[TIME] >= "2019-01-29").sum())

    cancelled_by_vendor = cancelled.groupby(vendor).sum().sort_values(ascending=False)
    cancelled_items_by_vendor = (cancelled > 0).groupby(vendor).sum().sort_values(ascending=False)
    assert cancelled_by_vendor.index[0] == cancelled_items_by_vendor.index[0]

    key = {
        "n_purchase_documents": {"value": int(document.nunique()), "tolerance": 0},
        "n_items": {"value": int(len(items)), "tolerance": 0},
        "n_events_dated_before_2018": {"value": before_2018_utc, "tolerance": 0,
                                       "accept": sorted({before_2018_utc, before_2018_local})},
        "q1_n_three_way_items_without_goods_receipt": {"value": int((three_way & (receipts == 0)).sum()), "tolerance": 0},
        "q2_n_simple_items": {"value": int(simple.sum()), "tolerance": 0},
        "q2_median_days_goods_receipt_to_invoice_receipt": {"value": round(float(gr_to_ir.median()), 2), "tolerance": 0.25},
        "q2_median_days_invoice_receipt_to_clearing": {"value": round(float(ir_to_clear.median()), 2), "tolerance": 0.5},
        "q2_n_simple_items_invoice_before_goods_receipt": {"value": int((gr_to_ir < 0).sum()), "tolerance": 0},
        "q3_n_three_way_items_cleared_without_goods_receipt": {
            "value": int((three_way & (clearings > 0) & (receipts == 0)).sum()), "tolerance": 0},
        "q3_n_items_vendor_invoice_before_order": {"value": int((t_vendor < t_po).sum()), "tolerance": 0},
        "q3_n_items_invoiced_never_cleared": {"value": int(((invoices > 0) & (clearings == 0)).sum()), "tolerance": 0},
        "q3_vendor_most_cancelled_invoice_receipts": {"value": str(cancelled_by_vendor.index[0]),
                                                      "accept": [str(cancelled_by_vendor.index[0])]},
        "q3_n_documents_with_cancelled_invoice_receipt": {"value": int((cancelled > 0).groupby(document).any().sum()), "tolerance": 0},
    }
    per_category = {}
    for name in category.value_counts().index:
        m = category == name
        s = simple & m
        per_category[name] = {
            "items": int(m.sum()),
            "with_goods_receipt": int((m & (receipts > 0)).sum()),
            "with_invoice_receipt": int((m & (invoices > 0)).sum()),
            "with_clearing": int((m & (clearings > 0)).sum()),
            "simple_items": int(s.sum()),
            "median_days_goods_receipt_to_invoice_receipt": round(float(gr_to_ir[s[simple]].median()), 2) if s.any() else None,
            "median_days_invoice_receipt_to_clearing": round(float(ir_to_clear[s[simple]].median()), 2) if s.any() else None,
        }
    resource = log[RES]
    context = {
        "events": int(len(log)),
        "activities": int(log[ACT].nunique()),
        "events_dated_before_2018": before_2018_utc,
        "events_dated_after_28_jan_2019": after_release,
        "earliest_timestamp": str(log[TIME].min()),
        "latest_timestamp": str(log[TIME].max()),
        "out_of_period_events_by_activity": {k: int(v) for k, v in
                                             log[(log[TIME] < "2018-01-01") | (log[TIME] >= "2019-01-29")][ACT].value_counts().items()},
        "by_item_category": per_category,
        "simple_items_mean_days": {"goods_receipt_to_invoice_receipt": round(float(gr_to_ir.mean()), 2),
                                   "invoice_receipt_to_clearing": round(float(ir_to_clear.mean()), 2)},
        "simple_items_median_days_order_to_clearing": round(float(((t_clear - t_po).dt.total_seconds() / 86400)[simple].median()), 2),
        "three_way_items_first_clearing_before_first_goods_receipt": int((three_way & (t_clear < t_gr)).sum()),
        "share_of_events_by_batch_users": round(float(resource.str.startswith("batch").mean()), 4),
        "share_of_events_with_no_user": round(float((resource == "NONE").mean()), 4),
        "cancelled_invoice_receipts": {"events": int(cancelled.sum()), "items": int((cancelled > 0).sum())},
        "vendors_by_cancelled_invoice_receipts": {str(k): int(v) for k, v in cancelled_by_vendor.head(5).items()},
        "items_invoiced_never_cleared_with_first_invoice_receipt_from_nov_2018": int(
            ((invoices > 0) & (clearings == 0) & (t_ir >= "2018-11-01")).sum()),
        "last_clear_invoice": str(log.loc[log[ACT] == "Clear Invoice", TIME].max()),
        "items_with_price_change": int((count("Change Price") > 0).sum()),
        "items_with_quantity_change": int((count("Change Quantity") > 0).sum()),
        "items_with_payment_block_removed": int((count("Remove Payment Block") > 0).sum()),
        "items_deleted": int((count("Delete Purchase Order Item") > 0).sum()),
    }
    out = {"exam": "bpic2019", "key": key, "context": context}
    (HERE / "answer_key.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
