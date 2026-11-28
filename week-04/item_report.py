
import os
import sales_tools


PATH = os.path.join("week-04", "data", "raw_sales_week2.txt")


def read_lines(path):
    with open(path, encoding="utf-8") as fh:
        return fh.read().strip().split("\n")


def parse_record(raw):
    """একটি raw line-কে পরিষ্কার dictionary বানায়."""
    parts = raw.split(";")

    return {
        "order_id": sales_tools.clean_id(parts[0]),
        "order_date": parts[1].strip(),
        "customer_name": sales_tools.clean_name(parts[2]),
        "item_name": parts[3].strip(),
        "quantity": int(parts[4].strip()),
        "amount": sales_tools.clean_amount(parts[5]),
        "payment": parts[6].strip().lower(),
        "status": parts[7].strip().lower(),
    }


def totals_by(records, key):
    """Dictionary দিয়ে key অনুযায়ী amount ও order count জমা করে."""
    totals = {}
    counts = {}

    for rec in records:
        name = rec[key]

        totals[name] = totals.get(name, 0.0) + rec["amount"]
        counts[name] = counts.get(name, 0) + 1

    return totals, counts


def main():
    lines = read_lines(PATH)

    records = []
    cancelled = 0

    for raw in lines:
        rec = parse_record(raw)

        if sales_tools.is_cancelled(rec["status"]):
            cancelled = cancelled + 1
            continue

        # returned order বাদ দেওয়া হবে না
        records.append(rec)

    print(
        f"মোট লাইন: {len(lines)}টা  ·  "
        f"বাতিল: {cancelled}টা  ·  "
        f"হিসাবে: {len(records)}টা"
    )
    print()

    # পণ্য ধরে হিসাব
    totals, counts = totals_by(records, "item_name")

    print("পণ্য ধরে হিসাব")

    for name in sorted(totals):
        print(
            f"   {name:<22} "
            f"{counts[name]}টা   "
            f"{sales_tools.taka(totals[name])}"
        )

    grand_total = sum(totals.values())
    total_orders = sum(counts.values())

    print(
        f"   {'সব মিলিয়ে':<22} "
        f"{total_orders}টা   "
        f"{sales_tools.taka(grand_total)}"
    )
    print()

    # সবচেয়ে বেশি বিক্রি হওয়া পণ্য
    top_item = max(totals, key=totals.get)

    print(
        f"সবচেয়ে বেশি বিক্রি: {top_item} — "
        f"{sales_tools.taka(totals[top_item])} "
        f"({counts[top_item]}টা অর্ডার)"
    )


if __name__ == "__main__":
    main()
