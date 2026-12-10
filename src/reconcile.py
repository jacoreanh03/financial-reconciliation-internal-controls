"""Reconcile synthetic bank statement and internal ledger records."""
from __future__ import annotations

import csv
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    for row in rows:
        row["amount"] = round(float(row["amount"]), 2)
    return rows


def reconcile(ledger: list[dict], bank: list[dict]) -> tuple[list[dict], list[dict]]:
    ledger_counts = Counter(r["reference"] for r in ledger)
    bank_counts = Counter(r["reference"] for r in bank)
    ledger_by_ref = defaultdict(list)
    bank_by_ref = defaultdict(list)
    for row in ledger:
        ledger_by_ref[row["reference"]].append(row)
    for row in bank:
        bank_by_ref[row["reference"]].append(row)

    matched, exceptions = [], []
    for reference in sorted(set(ledger_by_ref) | set(bank_by_ref)):
        left, right = ledger_by_ref[reference], bank_by_ref[reference]
        if ledger_counts[reference] > 1 or bank_counts[reference] > 1:
            exceptions.append({"reference": reference, "status": "DUPLICATE_REFERENCE",
                               "ledger_amount": sum(r["amount"] for r in left),
                               "bank_amount": sum(r["amount"] for r in right)})
        elif not left:
            exceptions.append({"reference": reference, "status": "BANK_ONLY",
                               "ledger_amount": "", "bank_amount": right[0]["amount"]})
        elif not right:
            exceptions.append({"reference": reference, "status": "LEDGER_ONLY",
                               "ledger_amount": left[0]["amount"], "bank_amount": ""})
        elif abs(left[0]["amount"] - right[0]["amount"]) > 0.009:
            exceptions.append({"reference": reference, "status": "AMOUNT_MISMATCH",
                               "ledger_amount": left[0]["amount"], "bank_amount": right[0]["amount"]})
        else:
            matched.append({"reference": reference, "amount": left[0]["amount"],
                            "status": "MATCHED"})
    return matched, exceptions


def write_report(path: Path, rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("No records\n", encoding="utf-8")
        return
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    ledger = read_csv(DATA / "internal_ledger.csv")
    bank = read_csv(DATA / "bank_statement.csv")
    matched, exceptions = reconcile(ledger, bank)
    out = ROOT / "outputs"
    write_report(out / "matched_transactions.csv", matched)
    write_report(out / "reconciliation_exceptions.csv", exceptions)
    print(f"Matched: {len(matched)} | Exceptions requiring review: {len(exceptions)}")


if __name__ == "__main__":
    main()
