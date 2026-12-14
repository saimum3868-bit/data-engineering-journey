#!/usr/bin/env python3
"""
Module 6 assignment — starter

Copy this into your own repo and work there:

    cp module-06/assignments/module-06-starter.py week-06/report.py

It runs as-is, but ignores every flag — the ranking is hard-coded to
top 5 items by revenue. Your job is to make the flags real.

Work in this order and run the script after each step:

    Level 1   TODO 1, 2, 3
    Level 2   TODO 4, 5, 6
    Level 3   TODO 7, 8

Needs:  pip install -r module-06/requirements.txt
"""


import argparse
import csv
import json
import logging
import os
import sys
import io

from datetime import date
from pathlib import Path

import yaml
from dotenv import load_dotenv


VERSION = "1.0.0"

DEFAULTS = {
    "source": "module-06/data/sales_week3.csv",
    "top": 5,
    "by": "revenue",
    "group": "item",
}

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

GROUP_COLUMN = {
    "item": "item_name",
    "customer": "customer_name",
    "payment": "payment",
}

log = logging.getLogger("report")


class BadRecordError(Exception):
    """Invalid CSV record."""


class BadSettingsError(Exception):
    """Invalid configuration."""


def setup_logging(level_name):
    log.setLevel(logging.DEBUG)
    log.handlers.clear()

    handler = logging.StreamHandler(sys.stderr)
    handler.setLevel(getattr(logging, level_name))
    handler.setFormatter(
        logging.Formatter("   %(levelname)-8s %(message)s")
    )

    log.addHandler(handler)


# -----------------------------
# CSV validation
# -----------------------------

def parse_row(row):

    if len(row) != len(COLUMNS):
        raise BadRecordError(
            f"expected {len(COLUMNS)} fields, got {len(row)}"
        )

    rec = {}

    for name, value in zip(COLUMNS, row):
        rec[name] = value.strip()

    if not rec["order_id"]:
        raise BadRecordError("order_id is empty")

    try:
        date.fromisoformat(rec["order_date"])
    except ValueError as err:
        raise BadRecordError(
            f"bad date: {rec['order_date']!r}"
        ) from err

    try:
        rec["quantity"] = int(rec["quantity"])
    except ValueError as err:
        raise BadRecordError(
            f"quantity is not a number: {rec['quantity']!r}"
        ) from err

    if rec["quantity"] <= 0:
        raise BadRecordError(
            f"quantity is zero or negative: {rec['quantity']}"
        )

    try:
        rec["amount"] = float(rec["amount"])
    except ValueError as err:
        raise BadRecordError(
            f"amount is not a number: {rec['amount']!r}"
        ) from err

    return rec


def read_rows(path, include_cancelled=False):

    kept = []
    dropped = 0
    cancelled = 0

    with open(path, encoding="utf-8", newline="") as fh:
        reader = csv.reader(fh)
        next(reader, None)

        for line_no, row in enumerate(reader, start=2):

            try:
                rec = parse_row(row)

            except BadRecordError as err:
                dropped += 1
                log.error("line %d dropped — %s", line_no, err)
                continue

            status = rec["status"].lower()

            if status == "cancelled":
                cancelled += 1

                if not include_cancelled:
                    continue

            elif status != "delivered":
                continue

            kept.append(rec)

    return kept, dropped, cancelled


# -----------------------------
# Aggregation and ranking
# -----------------------------

def rank(records, group, by, top):

    totals = {}

    column = GROUP_COLUMN[group]

    metric = "amount" if by == "revenue" else "quantity"

    for rec in records:

        key = rec[column]

        totals[key] = totals.get(key, 0) + rec[metric]

    pairs = [
        (key, round(value, 2) if by == "revenue" else value)
        for key, value in totals.items()
    ]

    pairs.sort(key=lambda pair: (-pair[1], pair[0]))

    return pairs[:top]


# -----------------------------
# Output formatting
# -----------------------------

def as_table(pairs, group, by):

    value_header = "revenue" if by == "revenue" else "quantity"

    lines = [
        f"{'rank':>4}  {group:<22}{value_header:>9}"
    ]

    for index, (name, value) in enumerate(pairs, start=1):

        if by == "revenue":
            cell = f"{value:>9.2f}"
        else:
            cell = f"{value:>9d}"

        lines.append(f"{index:>4}  {name:<22}{cell}")

    return "\n".join(lines)


def as_json(pairs, group, by):

    result = []

    for index, (name, value) in enumerate(pairs, start=1):

        result.append({
            "rank": index,
            group: name,
            by: value,
        })

    return json.dumps(result, indent=2, ensure_ascii=False)


def as_csv(pairs, group, by):

    output = io.StringIO()

    writer = csv.writer(output)

    writer.writerow(["rank", group, by])

    for index, (name, value) in enumerate(pairs, start=1):
        writer.writerow([index, name, value])

    return output.getvalue().rstrip("\n")


RENDER = {
    "table": as_table,
    "json": as_json,
    "csv": as_csv,
}


# -----------------------------
# API key masking
# -----------------------------

def mask(secret):

    if not secret:
        return "(not set)"

    if len(secret) <= 11:
        return "*" * len(secret)

    return secret[:7] + "..." + secret[-4:]


# -----------------------------
# Environment and YAML
# -----------------------------

def load_env(path):

    load_dotenv(path, override=False)


def load_yaml(path):

    if not os.path.exists(path):
        return {}

    with open(path, encoding="utf-8") as fh:
        data = yaml.safe_load(fh) or {}

    if not isinstance(data, dict):
        raise BadSettingsError(
            "config.yaml must contain a YAML mapping"
        )

    allowed = {"source", "top", "by", "group"}

    return {
        key: value
        for key, value in data.items()
        if key in allowed
    }


# -----------------------------
# Argument parser
# -----------------------------

def build_parser():

    parser = argparse.ArgumentParser(
        prog="report.py",
        description="Rank ThelaGari sales by revenue or quantity.",
    )

    parser.add_argument("--source")
    parser.add_argument("--top", type=int)

    parser.add_argument(
        "--by",
        choices=["revenue", "quantity"],
    )

    parser.add_argument(
        "--group",
        choices=["item", "customer", "payment"],
    )

    parser.add_argument(
        "--include-cancelled",
        action="store_true",
    )

    parser.add_argument(
        "--format",
        choices=["table", "json", "csv"],
        default="table",
    )

    parser.add_argument("--out")

    parser.add_argument(
        "--config",
        default="week-06/config.yaml",
    )

    parser.add_argument(
        "--log-level",
        choices=["DEBUG", "INFO", "WARNING", "ERROR"],
        default="WARNING",
    )

    parser.add_argument(
        "--version",
        action="version",
        version="ThelaGari report " + VERSION,
    )

    return parser


# -----------------------------
# Settings precedence
# -----------------------------

def resolve_settings(args):

    settings = dict(DEFAULTS)

    origin = {
        key: "default"
        for key in settings
    }

    # YAML layer
    yaml_settings = load_yaml(args.config)

    for key, value in yaml_settings.items():

        settings[key] = value
        origin[key] = "config.yaml"

    # Environment layer
    env_mapping = {
        "source": "REPORT_SOURCE",
        "top": "REPORT_TOP",
        "by": "REPORT_BY",
        "group": "REPORT_GROUP",
    }

    for key, env_name in env_mapping.items():

        if env_name in os.environ:

            settings[key] = os.environ[env_name]
            origin[key] = f"env ({env_name})"

    # CLI layer
    cli_mapping = {
        "source": args.source,
        "top": args.top,
        "by": args.by,
        "group": args.group,
    }

    for key, value in cli_mapping.items():

        if value is not None:

            settings[key] = value
            origin[key] = "command line"

    # Convert numeric settings once
    try:
        settings["top"] = int(settings["top"])
    except (ValueError, TypeError) as err:
        raise BadSettingsError(
            "top must be an integer"
        ) from err

    if settings["top"] < 1:
        raise BadSettingsError("top must be at least 1")

    if settings["by"] not in ("revenue", "quantity"):
        raise BadSettingsError("by must be revenue or quantity")

    if settings["group"] not in GROUP_COLUMN:
        raise BadSettingsError(
            "group must be item, customer, or payment"
        )

    if not settings["source"]:
        raise BadSettingsError("source cannot be empty")

    for key in settings:

        log.debug(
            "setting %-8s = %s (from %s)",
            key,
            settings[key],
            origin[key],
        )

    return settings, origin


# -----------------------------
# Main
# -----------------------------

def main(argv=None):

    parser = build_parser()
    args = parser.parse_args(argv)

    setup_logging(args.log_level)

    try:

        # Load .env without overriding existing environment
        load_env("week-06/.env")

        settings, origin = resolve_settings(args)

        source = settings["source"]

        if not os.path.isfile(source):
            raise BadSettingsError(
                f"source file not found: {source}"
            )

        records, dropped, cancelled = read_rows(
            source,
            include_cancelled=args.include_cancelled,
        )

        pairs = rank(
            records,
            settings["group"],
            settings["by"],
            settings["top"],
        )

        text = RENDER[args.format](
            pairs,
            settings["group"],
            settings["by"],
        )

        if args.out:

            with open(args.out, "w", encoding="utf-8", newline="") as fh:
                fh.write(text)
                fh.write("\n")

        else:
            print(text)

        total = round(
            sum(rec["amount"] for rec in records),
            2,
        )

        print(
            f"\n{len(records)} rows counted · "
            f"{dropped} dropped · "
            f"{cancelled} cancelled · "
            f"total BDT {total:.2f}"
        )

        api_key = os.getenv("THELAGARI_API_KEY")

        log.debug("API key: %s", mask(api_key))

        return 1 if dropped else 0

    except (BadSettingsError, OSError, yaml.YAMLError) as err:

        print(f"ERROR: {err}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
