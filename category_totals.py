#!/usr/bin/env python3
"""Sum a personal CSV into monthly category totals. Standard library only.

The sample files in this folder are invented. This script does not log in to a
bank and it does not give financial, tax, or credit advice.
"""

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path


AMOUNT = re.compile(r"[+-]?(?:\d+|\d{1,3}(?:,\d{3})+)?(?:\.\d+)?")


def read_amount(text):
    """Return the number, or raise ValueError when the grouping is unclear."""
    text = text.strip()
    if not AMOUNT.fullmatch(text) or not any(c.isdigit() for c in text):
        raise ValueError(text)
    return float(text.replace(",", ""))


def main():
    if len(sys.argv) != 3:
        print(
            "usage: python3 category_totals.py transactions.csv rules.csv",
            file=sys.stderr,
        )
        return 2
    tx_path, rules_path = Path(sys.argv[1]), Path(sys.argv[2])
    rules = []
    with rules_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            needle = (row.get("contains") or "").strip().casefold()
            category = (row.get("category") or "").strip()
            if needle and category:
                rules.append((needle, category))
    totals = defaultdict(lambda: defaultdict(float))
    unmatched = 0
    used = 0
    with tx_path.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            description = (row.get("description") or "").strip()
            when = (row.get("date") or "").strip()
            month = when[:7]
            if None in row:
                print(
                    f"skip row with more fields than the header "
                    f"(an amount with a comma needs quotes): {row!r}",
                    file=sys.stderr,
                )
                continue
            try:
                amount = read_amount(row.get("amount") or "")
            except ValueError:
                print(f"skip non-numeric amount: {row!r}", file=sys.stderr)
                continue
            folded = description.casefold()
            category = "unassigned"
            for needle, name in rules:
                if needle in folded:
                    category = name
                    break
            if category == "unassigned":
                unmatched += 1
            totals[month][category] += amount
            used += 1
    print("month,category,signed_total")
    for month in sorted(totals):
        for category in sorted(totals[month]):
            print(f"{month},{category},{totals[month][category]:.2f}")
    print(f"rows_used={used} unassigned={unmatched}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
