
import json
import os

import sales_tools
from item_report import read_lines, parse_record, totals_by


INPUT_PATH = "week-04/data/raw_sales_week2.txt"
OUTPUT_DIR = "week-04/output"

JSON_PATH = os.path.join(
    OUTPUT_DIR,
    "report_week2.json"
)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Raw file পড়া
    lines = read_lines(INPUT_PATH)

    records = []
    cancelled_count = 0

    # Cancelled record বাদ দেওয়া
    for raw in lines:
        record = parse_record(raw)

        if sales_tools.is_cancelled(record["status"]):
            cancelled_count += 1
            continue

        records.append(record)

    # Product summary তৈরি
    totals, counts = totals_by(
        records,
        "item_name"
    )

    by_item = []

    for item_name in sorted(totals):
        by_item.append({
            "item_name": item_name,
            "orders": counts[item_name],
            "total_amount": totals[item_name],
        })

    # Date summary তৈরি
    date_totals, date_counts = totals_by(
        records,
        "order_date"
    )

    by_date = []

    for order_date in sorted(date_totals):
        by_date.append({
            "order_date": order_date,
            "orders": date_counts[order_date],
            "total_amount": date_totals[order_date],
        })

    # Grand total
    grand_total = sum(
        record["amount"]
        for record in records
    )

    # Top item
    top_item_name = max(
        totals,
        key=totals.get
    )

    top_item = {
        "item_name": top_item_name,
        "orders": counts[top_item_name],
        "total_amount": totals[top_item_name],
    }

    # JSON report dictionary
    report = {
        "company": "ThelaGari",
        "week_start": "2026-10-12",
        "week_end": "2026-10-18",
        "counted_records": len(records),
        "cancelled_records": cancelled_count,
        "grand_total": grand_total,
        "top_item": top_item,
        "by_item": by_item,
        "by_date": by_date,
    }

    # JSON file-এ লেখা
    with open(
        JSON_PATH,
        "w",
        encoding="utf-8"
    ) as fh:

        json.dump(
            report,
            fh,
            ensure_ascii=False,
            indent=2
        )

    print(f"JSON report লেখা হলো: {JSON_PATH}")

    # JSON আবার পড়া
    with open(
        JSON_PATH,
        "r",
        encoding="utf-8"
    ) as fh:

        loaded_report = json.load(fh)

    print(
        "Counted records:",
        loaded_report["counted_records"]
    )

    print(
        "Grand total:",
        sales_tools.taka(
            loaded_report["grand_total"]
        )
    )

    print(
        "Top item:",
        loaded_report["top_item"]["item_name"]
    )

    print(
        "grand_total-এর type:",
        type(loaded_report["grand_total"]).__name__
    )


if __name__ == "__main__":
    main()
