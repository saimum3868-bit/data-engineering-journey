import csv
import logging
import os
from datetime import datetime

# --------------------------------------------------
# Paths and Configuration
# --------------------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE_DIR, "sales_week3_dirty.csv")
OUT_DIR = os.path.join(BASE_DIR, "output")

CLEAN_PATH = os.path.join(OUT_DIR, "orders_week3_clean.csv")
REJECT_PATH = os.path.join(OUT_DIR, "rejected.csv")
LOG_PATH = os.path.join(OUT_DIR, "pipeline.log")

PAYMENTS = {
    "bkash",
    "nagad",
    "rocket",
    "card",
    "cash on delivery",
}

EXPECTED_COLUMNS = [
    "order_id",
    "order_date",
    "customer_name",
    "item_name",
    "quantity",
    "amount",
    "payment",
    "status",
]

os.makedirs(OUT_DIR, exist_ok=True)

# --------------------------------------------------
# Logging
# --------------------------------------------------

logging.basicConfig(
    filename=LOG_PATH,
    level=logging.DEBUG,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

# --------------------------------------------------
# Custom Exceptions
# --------------------------------------------------

class BadRecordError(Exception):
    pass


class MissingFieldError(BadRecordError):
    pass


class BadValueError(BadRecordError):
    pass


class DuplicateOrderError(BadRecordError):
    pass


# --------------------------------------------------
# Parse and Validate CSV Row
# --------------------------------------------------

def parse_row(row, seen_ids=None):

    if seen_ids is None:
        seen_ids = set()

    if len(row) != len(EXPECTED_COLUMNS):
        raise MissingFieldError(
            f"Expected 8 fields, got {len(row)}"
        )

    record = dict(zip(EXPECTED_COLUMNS, row))

    for key, value in record.items():
        if not value.strip():
            raise MissingFieldError(f"Missing {key}")

    order_id = record["order_id"].strip()

    if order_id in seen_ids:
        raise DuplicateOrderError(
            f"Duplicate order_id: {order_id}"
        )

    try:
        datetime.strptime(
            record["order_date"],
            "%Y-%m-%d"
        )
    except ValueError:
        raise BadValueError("Invalid order_date")

    try:
        quantity = int(record["quantity"])
        amount = float(record["amount"])
    except ValueError:
        raise BadValueError(
            "Invalid quantity or amount"
        )

    if quantity <= 0:
        raise BadValueError(
            "Quantity must be positive"
        )

    if amount < 0:
        raise BadValueError(
            "Amount cannot be negative"
        )

    payment = record["payment"].strip().lower()

    if payment not in PAYMENTS:
        raise BadValueError(
            f"Invalid payment: {payment}"
        )

    record["order_id"] = order_id
    record["order_date"] = record["order_date"].strip()
    record["customer_name"] = record["customer_name"].strip()
    record["item_name"] = record["item_name"].strip()
    record["quantity"] = quantity
    record["amount"] = round(amount, 2)
    record["payment"] = payment
    record["status"] = record["status"].strip().lower()

    return record


# --------------------------------------------------
# Level 1 - Robust Report
# --------------------------------------------------

def level_1():

    records = []
    rejected = []
    seen_ids = set()
    rows = []

    # Extract
    with open(
        CSV_PATH,
        "r",
        encoding="utf-8",
        newline=""
    ) as file:

        reader = csv.reader(file)
        header = next(reader)

        if header != EXPECTED_COLUMNS:
            raise ValueError(
                f"Unexpected CSV header: {header}"
            )

        rows = list(enumerate(reader, start=2))

    # Transform and Validate
    for line_no, row in rows:

        try:
            record = parse_row(row, seen_ids)

            seen_ids.add(record["order_id"])
            records.append(record)

        except BadRecordError as exc:

            rejected.append(
                [line_no, type(exc).__name__, str(exc)]
            )

            logging.error(
                "Line %s rejected: %s",
                line_no,
                exc,
            )

    # Load Clean Records
    with open(
        CLEAN_PATH,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=EXPECTED_COLUMNS
        )

        writer.writeheader()
        writer.writerows(records)

    # Load Rejected Records
    with open(
        REJECT_PATH,
        "w",
        encoding="utf-8",
        newline=""
    ) as file:

        writer = csv.writer(file)

        writer.writerow([
            "line_no",
            "error_type",
            "reason",
        ])

        writer.writerows(rejected)

    # Calculate Payment Totals
    totals = {}

    for record in records:

        if record["status"] == "cancelled":
            continue

        payment = record["payment"]

        totals[payment] = (
            totals.get(payment, 0)
            + record["amount"]
        )

    grand_total = round(
        sum(totals.values()),
        2
    )

    # Cancelled Count
    cancelled = sum(
        record["status"] == "cancelled"
        for record in records
    )

    # Failure Rate
    failure_rate = (
        len(rejected) / len(rows) * 100
        if rows
        else 0
    )

    # --------------------------------------------------
    # Report
    # --------------------------------------------------

    print("=" * 60)
    print("Level 1 - ThelaGari week 3")
    print("=" * 60)

    print(f"Total rows     : {len(rows)}")
    print(
        f"Good rows      : {len(records)} "
        f"(of which cancelled: {cancelled})"
    )
    print(f"Rejected rows  : {len(rejected)}")
    print(f"Sales amount   : Tk {grand_total:.2f}")

    print("\nRejected rows:")

    for line_no, error_type, reason in rejected:
        print(
            f" Line {line_no:3} "
            f"{error_type:22} {reason}"
        )

    print("\nSales by payment:")

    for payment, total in sorted(totals.items()):
        print(
            f" {payment:20} Tk {total:.2f}"
        )

    print(
        f"\nFailure rate   : {failure_rate:.1f}% "
        "(limit 5%)"
    )

    if failure_rate > 5:
        print(
            "ABOVE LIMIT - check before publishing"
        )

    print("\nOutput files:")
    print(f" Clean CSV     : {CLEAN_PATH}")
    print(f" Rejected CSV  : {REJECT_PATH}")
    print(f" Log           : {LOG_PATH}")

    print("=" * 60)


# --------------------------------------------------
# Main
# --------------------------------------------------

if __name__ == "__main__":
    level_1()
