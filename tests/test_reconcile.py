import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.reconcile import reconcile


class ReconciliationTests(unittest.TestCase):
    def test_match_and_amount_mismatch(self):
        ledger = [{"reference":"A","amount":10.0},{"reference":"B","amount":20.0}]
        bank = [{"reference":"A","amount":10.0},{"reference":"B","amount":21.0}]
        matched, exceptions = reconcile(ledger, bank)
        self.assertEqual(len(matched), 1)
        self.assertEqual(exceptions[0]["status"], "AMOUNT_MISMATCH")

    def test_ledger_only_and_bank_only(self):
        matched, exceptions = reconcile(
            [{"reference":"L","amount":1.0}],
            [{"reference":"B","amount":2.0}],
        )
        self.assertEqual({x["status"] for x in exceptions}, {"LEDGER_ONLY", "BANK_ONLY"})

    def test_duplicate_reference_flagged(self):
        ledger = [{"reference":"D","amount":5.0},{"reference":"D","amount":5.0}]
        bank = [{"reference":"D","amount":5.0}]
        _, exceptions = reconcile(ledger, bank)
        self.assertEqual(exceptions[0]["status"], "DUPLICATE_REFERENCE")

    def test_empty_inputs(self):
        matched, exceptions = reconcile([], [])
        self.assertEqual(matched, [])
        self.assertEqual(exceptions, [])


if __name__ == "__main__":
    unittest.main()
