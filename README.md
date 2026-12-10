# Financial Reconciliation & Internal Controls System

A Python reconciliation workflow that compares a synthetic internal ledger with a bank statement, matches transactions, identifies exceptions, and creates an audit-friendly output.

## Features
- Matches records by transaction reference and validates amount agreement.
- Flags missing ledger/bank entries, amount mismatches, and duplicate references.
- Produces matched and exception CSV reports.
- Preserves exception reasons for review.
- Includes automated unit tests.

## Run
```bash
python -m src.reconcile
python -m unittest discover -s tests -v
```

Reports are written to `outputs/`. All included transactions are synthetic examples, not real customer or company financial records.

## Matching logic
A reference is matched only when it appears once in each source and the amounts agree to the cent. Duplicate references, unmatched records, and amount differences are reported as exceptions rather than silently reconciled.
