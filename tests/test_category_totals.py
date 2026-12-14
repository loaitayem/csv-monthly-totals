"""Tests for category_totals.py. Run from the repository root: python3 -m unittest"""

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "category_totals.py"
EXAMPLES = ROOT / "examples"


def run(transactions_text, rules_text):
    """Run the script on two temporary CSV files; return (code, stdout, stderr)."""
    with tempfile.TemporaryDirectory() as folder:
        tx = Path(folder) / "transactions.csv"
        rules = Path(folder) / "rules.csv"
        tx.write_text(transactions_text, encoding="utf-8")
        rules.write_text(rules_text, encoding="utf-8")
        done = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), str(tx), str(rules)],
            capture_output=True,
            text=True,
        )
    return done.returncode, done.stdout, done.stderr


HEADER = "month,category,signed_total\n"


class CategoryTotalsTests(unittest.TestCase):
    def test_sample_files_give_documented_totals(self):
        done = subprocess.run(
            [
                sys.executable,
                "-I",
                str(SCRIPT),
                str(EXAMPLES / "transactions.csv"),
                str(EXAMPLES / "rules.csv"),
            ],
            capture_output=True,
            text=True,
        )
        self.assertEqual(done.returncode, 0)
        self.assertEqual(
            done.stdout,
            HEADER
            + "2026-11,groceries,-57.10\n"
            + "2026-11,transport,-2.75\n"
            + "2026-12,transport,-2.75\n"
            + "2026-12,unassigned,-9.50\n",
        )
        self.assertEqual(done.stderr.strip(), "rows_used=5 unassigned=1")

    def test_first_matching_rule_wins(self):
        code, out, _ = run(
            "date,description,amount\n2026-01-05,BUSINESS LUNCH,-10.00\n",
            "contains,category\nLUNCH,meals\nBUS,transport\n",
        )
        self.assertEqual(code, 0)
        self.assertEqual(out, HEADER + "2026-01,meals,-10.00\n")

    def test_matching_is_case_insensitive(self):
        code, out, _ = run(
            "date,description,amount\n2026-01-05,City Market,-4.00\n",
            "contains,category\nmarket,groceries\n",
        )
        self.assertEqual(code, 0)
        self.assertEqual(out, HEADER + "2026-01,groceries,-4.00\n")

    def test_unmatched_rows_are_unassigned_and_counted(self):
        code, out, err = run(
            "date,description,amount\n2026-02-01,MYSTERY,-1.50\n2026-02-02,MYSTERY,-2.00\n",
            "contains,category\nMARKET,groceries\n",
        )
        self.assertEqual(code, 0)
        self.assertEqual(out, HEADER + "2026-02,unassigned,-3.50\n")
        self.assertEqual(err.strip(), "rows_used=2 unassigned=2")

    def test_non_numeric_amount_is_skipped_with_a_warning(self):
        code, out, err = run(
            "date,description,amount\n2026-03-01,MARKET,abc\n2026-03-02,MARKET,-5.00\n",
            "contains,category\nMARKET,groceries\n",
        )
        self.assertEqual(code, 0)
        self.assertEqual(out, HEADER + "2026-03,groceries,-5.00\n")
        self.assertIn("skip non-numeric amount", err)
        self.assertIn("rows_used=1 unassigned=0", err)

    def test_negative_and_positive_signs_are_kept(self):
        code, out, _ = run(
            "date,description,amount\n2026-04-01,MARKET,-20.00\n2026-04-02,MARKET,5.00\n",
            "contains,category\nMARKET,groceries\n",
        )
        self.assertEqual(code, 0)
        self.assertEqual(out, HEADER + "2026-04,groceries,-15.00\n")

    def test_thousands_separator_in_amount_is_accepted(self):
        code, out, _ = run(
            'date,description,amount\n2026-05-01,RENT,"-1,200.00"\n',
            "contains,category\nRENT,housing\n",
        )
        self.assertEqual(code, 0)
        self.assertEqual(out, HEADER + "2026-05,housing,-1200.00\n")

    def test_wrong_argument_count_prints_usage_and_exits_2(self):
        done = subprocess.run(
            [sys.executable, "-I", str(SCRIPT)], capture_output=True, text=True
        )
        self.assertEqual(done.returncode, 2)
        self.assertIn("usage:", done.stderr)


if __name__ == "__main__":
    unittest.main()
