
import csv
import os

import sales_tools
from item_report import read_lines, parse_record, totals_by


# File paths
INPUT_PATH = "week-04/data/raw_sales_week2.txt"
OUTPUT_DIR = "week-04/output"

SALES_CSV = os.path.join(
    OUTPUT_DIR,
    "sales_week2_clean.csv"
)

SUMMARY_CSV = os.path.join(
    OUTPUT_DIR,
    "item_summary.csv"
)

# CSV columns
COLUMNS = [
    "order_id",
    "order_date",
    "customer_name",
    "item_name",
    "quantity",
    "amount",
    "payment",
    "status",
]


def main():
    # Step 1: Output folder তৈরি
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Step 2: Raw file থেকে lines পড়া
    lines = read_lines(INPUT_PATH)

    records = []
    cancelled_count = 0

    # Step 3: প্রতিটি line dictionary-তে convert
    for raw in lines:
        record = parse_record(raw)

        # Cancelled record বাদ
        if sales_tools.is_cancelled(record["status"]):
            cancelled_count += 1
            continue

        records.append(record)

    # Step 4: Clean sales records CSV-তে লেখা
    with open(
        SALES_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as fh:

        writer = csv.DictWriter(
            fh,
            fieldnames=COLUMNS
        )

        writer.writeheader()
        writer.writerows(records)

    # Step 5: Product অনুযায়ী total ও count
    totals, counts = totals_by(
        records,
        "item_name"
    )

    # Step 6: Product summary CSV-তে লেখা
    with open(
        SUMMARY_CSV,
        "w",
        newline="",
        encoding="utf-8"
    ) as fh:

        summary_columns = [
            "item_name",
            "orders",
            "total_amount",
        ]

        writer = csv.DictWriter(
            fh,
            fieldnames=summary_columns
        )

        writer.writeheader()

        for item_name in sorted(totals):
            writer.writerow({
                "item_name": item_name,
                "orders": counts[item_name],
                "total_amount": totals[item_name],
            })

    # Step 7: Sales CSV আবার পড়া
    with open(
        SALES_CSV,
        "r",
        newline="",
        encoding="utf-8"
    ) as fh:

        reader = csv.DictReader(fh)
        csv_records = list(reader)

    # CSV থেকে amount string হিসেবে আসে,
    # তাই float-এ convert করতে হবে
    csv_total = sum(
        float(row["amount"])
        for row in csv_records
    )

    # Step 8: Result দেখানো
    print(f"মোট লাইন: {len(lines)}টা")
    print(f"বাতিল: {cancelled_count}টা")
    print(f"হিসাবে: {len(records)}টা")
    print()

    print(
        f"লেখা হলো: {SALES_CSV} "
        f"({len(records)}টা data row + header)"
    )

    print(
        f"লেখা হলো: {SUMMARY_CSV} "
        f"({len(totals)}টা data row + header)"
    )

    print()
    print(f"CSV থেকে ফেরত পড়লাম: {len(csv_records)}টা record")
    print(f"CSV থেকে মোট টাকা: {sales_tools.taka(csv_total)}")


if __name__ == "__main__":
    main()
