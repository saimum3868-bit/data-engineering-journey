# Module 7 — Experiments

## Experiment 1: Duplicate City Row

### My guess
I think adding a duplicate city row with a different manager will increase the number of rows after the city merge. Orders belonging to that city may appear more than once, and the total revenue may increase.

### Real output
_To be completed after running the experiment._

### Why
_To be completed after running the experiment._

---

## Experiment 2: Remove No Manager Filling

### My guess
I think removing the line that fills missing manager values with "No manager" will leave missing manager values as NaN. The manager revenue table will show a NaN group or exclude those rows from the displayed groups, depending on the grouping method.

### Real output

- Missing manager values: 103
- Revenue total without fill: BDT 631,698.00
- Missing manager revenue: BDT 55,992.25

### Why

Pandas groupby() drops NaN groups by default. Because the missing manager values were not replaced with "No manager", their BDT 55,992.25 revenue was excluded from the manager revenue table. Therefore, the grouped revenue total decreased from BDT 687,690.25 to BDT 631,698.00.
---

## Experiment 3: Use UTC Instead of Dhaka Time

### My guess

I think using UTC instead of Dhaka time may move some orders into a different month. The overall revenue total should remain unchanged because only the month grouping changes.

### Real output

- UTC total: BDT 687,690.25
- Dhaka total: BDT 687,690.25
- Orders with changed month: 12
- Example order ID: ORD301092
- UTC timestamp: 2026-10-31 19:03:00+00:00
- Dhaka timestamp: 2026-11-01 01:03:00+06:00
- UTC month: 2026-10
- Dhaka month: 2026-11

### Why

Dhaka time is UTC+6. Therefore, some orders placed near midnight in UTC belong to the next calendar month in Dhaka time. The total revenue remains unchanged because the same orders and amounts are included; only their monthly grouping changes.

### Real output

- UTC total: BDT 687,690.25
- Dhaka total: BDT 687,690.25
- Orders with changed month: 12
- Example order ID: ORD301092
- UTC timestamp: 2026-10-31 19:03:00+00:00
- Dhaka timestamp: 2026-11-01 01:03:00+06:00
- UTC month: 2026-10
- Dhaka month: 2026-11

### Why

Dhaka time is UTC+6. Therefore, some orders placed near midnight in UTC belong to the next calendar month in Dhaka time. The total revenue remains unchanged because the same orders and amounts are included; only their monthly grouping changes.

### Real output
_To be completed after running the experiment._

### Why
_### Real output

- Original rows: 1,111
- Experiment rows: 1,669
- Extra rows: 558
- Original revenue: BDT 687,690.25
- Experiment revenue: BDT 1,055,519.75
- Dhaka orders: 558

### Why

The duplicate Dhaka row matched every Dhaka order with two managers: Saimum and Test Manager. This created 558 extra rows and duplicated BDT 367,829.50 in revenue. Therefore, duplicate city records can cause incorrect revenue calculations after a merge.