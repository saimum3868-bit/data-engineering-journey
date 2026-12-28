# Module 7 Assignment: My City Report

## Project Overview

This project uses Python and Pandas to clean order and customer data, convert timestamps from UTC to Dhaka time, merge datasets, and generate monthly and manager-wise revenue reports.

## My Assignment Choices

- **Mobile number last digit:** 2
- **City intentionally left out:** Barishal
- **Duplicate city policy:** Stop with a clear error message.

## Data Processing

1. Filter orders whose `order_id` ends with digit 2.
2. Remove duplicate rows from orders and customers.
3. Convert amount values to numeric and identify failed conversions.
4. Convert UTC timestamps to Asia/Dhaka timezone.
5. Keep only delivered orders.
6. Merge orders with customers and cities using left joins.
7. Fill missing manager values with `No manager`.
8. Generate monthly and manager-wise revenue reports.
9. Verify that both revenue reports have the same total.

## Duplicate City Policy

I chose to stop the pipeline with a clear error message when duplicate cities are found. Different managers assigned to the same city can create duplicate rows during a merge and inflate revenue. Stopping the pipeline helps prevent incorrect reports. For example, if Dhaka appears twice with two different managers, the pipeline will stop instead of assigning both managers to the same orders.

## How to Run

1. Open `report.ipynb` in Jupyter or VS Code.
2. Select the Python (Ostad DE) kernel.
3. Run all cells from top to bottom.
4. Check the output of the revenue reports and validation tests.

## AI Usage Note

- **What I asked AI:** [Write what you asked AI for help with.]
- **What AI got wrong or what I changed:** [Write one example from your actual work.]
- **What I still do not fully understand:** [Write one topic you want to learn more about.]