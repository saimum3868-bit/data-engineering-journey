# Module 6 — Configuration-Driven Sales Reporting CLI

## Project Overview

This project is a Python command-line application that reads sales CSV data, validates records, handles invalid rows, aggregates sales, and ranks results by revenue or quantity.

It supports configurable settings through YAML, environment variables, and command-line arguments.

## Features

- Read sales records from CSV.
- Validate order IDs, dates, quantities, and amounts.
- Drop malformed rows and report validation errors.
- Exclude cancelled orders by default.
- Optionally include cancelled orders.
- Rank sales by revenue or quantity.
- Group reports by item, customer, or payment method.
- Support table, JSON, and CSV output formats.
- Support writing reports to an output file.
- Load configuration from YAML and environment variables.

## Project Files

- `report.py` — Main reporting CLI.
- `config.yaml` — Default report configuration.
- `.env.example` — Example environment variables.
- `.env` — Local environment settings; never commit this file.

## Requirements

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Usage

Run the default report:

```bash
python week-06/report.py
```

Show top 3 items by quantity:

```bash
python week-06/report.py --by quantity --top 3
```

Group revenue by payment method:

```bash
python week-06/report.py --group payment
```

Include cancelled orders:

```bash
python week-06/report.py --group payment --include-cancelled --top 1
```

Display CLI options:

```bash
python week-06/report.py --help
```

## Configuration Precedence

Settings are resolved in the following order:

1. Built-in defaults
2. YAML configuration
3. Environment variables
4. Command-line arguments

Higher-priority settings override lower-priority settings.

### Examples

Environment variable override:

```bash
REPORT_TOP=3 python week-06/report.py
```

CLI override of environment variable:

```bash
REPORT_TOP=3 python week-06/report.py --top 2
```

The first command displays 3 results. The second displays 2 because CLI arguments have higher priority than environment variables.

## Validation Baseline

Expected default report:

- Valid rows counted: 17
- Invalid rows dropped: 6
- Cancelled orders: 1
- Total revenue: BDT 14030.75

Expected top revenue items:

| Rank | Item | Revenue |
|---|---|---:|
| 1 | Ilish 1kg | 4560.00 |
| 2 | Miniket Chal 5kg | 4341.75 |
| 3 | Apel 1kg | 1657.50 |
| 4 | Soybean Oil 2L | 1400.00 |
| 5 | Chaa Pata 400g | 696.75 |

## Configuration Design

The default values are defined in the application so that it can run without requiring external