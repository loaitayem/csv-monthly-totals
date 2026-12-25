# csv-monthly-totals

A small Python script that adds up a personal bank or card CSV export into monthly totals per category. You give it two files: your transactions and a short list of rules that say which words in a description belong to which category. The first matching rule wins, matching ignores upper and lower case, and anything that matches no rule is reported as `unassigned` so you can see it instead of having a guess hide it. It runs on your own computer, uses only the Python standard library, and never connects to a bank or sends your file anywhere.

Limits: it does not remove duplicate rows, it does not convert currencies, it does not reconcile a statement balance, and it is not financial, tax or credit advice. A rule such as `BUS` also matches `BUSINESS LUNCH`, so put more specific rules first.

## Usage

Python 3.8 or newer.

```bash
python3 category_totals.py examples/transactions.csv examples/rules.csv
```

`transactions.csv` needs the headers `date`, `description` and `amount`. The date must start with `YYYY-MM`. Keep the sign your bank used; a negative amount is money out. Amounts with a thousands comma such as `1,200.00` are accepted, and a row whose amount is not a number is skipped with a warning.

`rules.csv` needs the headers `contains` and `category`.

## Sample output

The files in `examples/` are invented. Standard output:

```text
month,category,signed_total
2026-11,groceries,-57.10
2026-11,transport,-2.75
2026-12,transport,-2.75
2026-12,unassigned,-9.50
```

Standard error: `rows_used=5 unassigned=1`

## Tests

```bash
python3 -m unittest
```

Written with AI assistance and tested on invented rows.

A longer walkthrough is in the article [Total a bank CSV by month without giving the file to a website](https://dev.to/loaitayem/total-a-bank-csv-by-month-without-giving-the-file-to-a-website-3fa9).

## Optional packaged versions

I also sell two offline kits of my own. They are my products, not affiliate links, and you do not need either to use this script: a $14 household monthly report (https://payhip.com/b/DxPfZ) and a $5 header cleanup and duplicate removal kit (https://payhip.com/b/x6Qqh).

## License

Free to use, not to resell. See [LICENSE](LICENSE).
