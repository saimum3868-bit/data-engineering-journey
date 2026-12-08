
#!/usr/bin/env python3
"""
Module 5 Assignment - Level 2

Extractor -> Transformer -> Loader

Run from the personal repository root:
python3 week-05/etl_classes.py
"""

import csv
import logging
from abc import ABC, abstractmethod
from pathlib import Path

# Reuse Level 1 validation
import robust_report
from robust_report import parse_row, BadRecordError


# --------------------------------------------------
# Paths and configuration
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
INPUT_FILE = BASE_DIR / "sales_week3_dirty.csv"
OUTPUT_DIR = BASE_DIR / "output"

CLEAN_FILE = OUTPUT_DIR / "orders_week3_clean.csv"
REJECTED_FILE = OUTPUT_DIR / "rejected.csv"
LOG_FILE = OUTPUT_DIR / "pipeline.log"

COLUMNS = robust_report.EXPECTED_COLUMNS

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# Logging
# --------------------------------------------------

logger = logging.getLogger("week5.etl")
logger.setLevel(logging.DEBUG)
logger.handlers.clear()
logger.propagate = False

file_handler = logging.FileHandler(
    LOG_FILE, mode="w", encoding="utf-8"
)
file_handler.setLevel(logging.DEBUG)

console_handler = logging.StreamHandler()
console_handler.setLevel(logging.WARNING)

formatter = logging.Formatter(
    "%(asctime)s | %(levelname)s | %(message)s"
)

file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(console_handler)


# --------------------------------------------------
# E - Extractor
# --------------------------------------------------

class Extractor(ABC):
    """Abstract contract for data extractors."""

    def __init__(self, source):
        self.source = source
        self.rows_read = 0

    @abstractmethod
    def extract(self):
        """Return physical line number and raw row pairs."""


class CsvExtractor(Extractor):
    """Extract rows from a CSV file."""

    def extract(self):
        with open(
            self.source, "r", newline="", encoding="utf-8"
        ) as file:
            reader = csv.reader(file)
            header = next(reader)

            if header != COLUMNS:
                raise ValueError(
                    f"Unexpected CSV header: {header}"
                )

            rows = [
                (line_no, row)
                for line_no, row in enumerate(reader, start=2)
            ]

        self.rows_read = len(rows)

        logger.info(
            "Extracted %d rows from %s",
            self.rows_read,
            self.source,
        )

        return rows


# --------------------------------------------------
# T - Transformer
# --------------------------------------------------

class Transformer(ABC):
    """Abstract contract for row transformers."""

    def __init__(self):
        self.rejected = []

    @abstractmethod
    def transform(self, rows):
        """Validate rows and return accepted records."""


class WeekTransformer(Transformer):
    """Validate week 3 sales records."""

    def __init__(self):
        super().__init__()
        self.seen_ids = set()

    def transform(self, rows):
        good_records = []

        for line_no, row in rows:
            try:
                record = parse_row(row, self.seen_ids)

            except BadRecordError as error:
                rejected = {
                    "line_no": line_no,
                    "error_type": type(error).__name__,
                    "reason": str(error),
                }

                self.rejected.append(rejected)

                logger.error(
                    "Line %d rejected - %s: %s",
                    line_no,
                    type(error).__name__,
                    error,
                )

            else:
                self.seen_ids.add(record["order_id"])
                good_records.append(record)

                logger.debug(
                    "Line %d accepted - %s",
                    line_no,
                    record["order_id"],
                )

        logger.info(
            "Transform complete: %d good, %d rejected",
            len(good_records),
            len(self.rejected),
        )

        return good_records


# --------------------------------------------------
# L - Loader
# --------------------------------------------------

class Loader(ABC):
    """Abstract contract for output loaders."""

    def __init__(self, target):
        self.target = target
        self.rows_written = 0

    @abstractmethod
    def load(self, records):
        """Write records to a destination."""


class CsvLoader(Loader):
    """Write accepted records to a clean CSV file."""

    def load(self, records):
        with open(
            self.target, "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=COLUMNS
            )
            writer.writeheader()
            writer.writerows(records)

        self.rows_written = len(records)

        logger.info(
            "CsvLoader wrote %d rows to %s",
            self.rows_written,
            self.target,
        )


class RejectLoader(Loader):
    """Write rejected records with line and error details."""

    def load(self, records):
        fieldnames = ["line_no", "error_type", "reason"]

        with open(
            self.target, "w", newline="", encoding="utf-8"
        ) as file:
            writer = csv.DictWriter(
                file, fieldnames=fieldnames
            )
            writer.writeheader()
            writer.writerows(records)

        self.rows_written = len(records)

        logger.info(
            "RejectLoader wrote %d rejected rows",
            self.rows_written,
        )


# --------------------------------------------------
# Pipeline - Composition
# --------------------------------------------------

class Pipeline:
    """A pipeline HAS an extractor, transformer and loaders."""

    def __init__(
        self,
        extractor,
        transformer,
        loaders,
        reject_loader,
    ):
        self.extractor = extractor
        self.transformer = transformer
        self.loaders = loaders
        self.reject_loader = reject_loader

    def run(self):
        rows = self.extractor.extract()
        records = self.transformer.transform(rows)
        for loader in self.loaders:
            loader.load(records)
        self.reject_loader.load(self.transformer.rejected)
        return records


# --------------------------------------------------
# Summary
# --------------------------------------------------

def print_summary(pipeline, records):
    rejected = pipeline.transformer.rejected

    cancelled_count = sum(
        1 for record in records
        if record["status"].strip().lower() == "cancelled"
    )

    sales_amount = sum(
        record["amount"]
        for record in records
        if record["status"].strip().lower() != "cancelled"
    )

    total_rows = pipeline.extractor.rows_read
    rejected_count = len(rejected)

    failure_rate = (
        rejected_count / total_rows * 100
        if total_rows
        else 0
    )

    print("\n==========================================")
    print("       Module 5 ETL Pipeline Summary")
    print("==========================================")
    print(f"Extractor     : {type(pipeline.extractor).__name__}")
    print(f"Transformer   : {type(pipeline.transformer).__name__}")
    print(
        "Loaders       : "
        + ", ".join(type(loader).__name__
                   for loader in pipeline.loaders)
    )
    print()
    print(f"Total rows    : {total_rows}")
    print(
        f"Good rows     : {len(records)} "
        f"(cancelled: {cancelled_count})"
    )
    print(f"Rejected rows : {rejected_count}")
    print(f"Sales amount  : Tk {sales_amount:.2f}")
    print(f"Failure rate  : {failure_rate:.1f}%")

    if failure_rate > 5:
        print("WARNING: ABOVE LIMIT - check before publishing")

    print("\nRejected rows:")
    for item in rejected:
        print(
            f"  Line {item['line_no']:>2} "
            f"{item['error_type']:<22} "
            f"{item['reason']}"
        )

    print("\nWritten:")
    for loader in pipeline.loaders:
        print(
            f"  {loader.rows_written:>2} rows -> "
            f"{loader.target}"
        )

    print(
        f"  {pipeline.reject_loader.rows_written:>2} rejected "
        f"rows -> {pipeline.reject_loader.target}"
    )

    print("==========================================")


# --------------------------------------------------
# Main
# --------------------------------------------------

def main():
    pipeline = Pipeline(
        extractor=CsvExtractor(INPUT_FILE),
        transformer=WeekTransformer(),
        loaders=[
            CsvLoader(CLEAN_FILE),
        ],
        reject_loader=RejectLoader(REJECTED_FILE),
    )

    records = pipeline.run()
    print_summary(pipeline, records)


if __name__ == "__main__":
    main()
