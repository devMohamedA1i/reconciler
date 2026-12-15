# fin-reconciler

Matches bank statement lines against internal ledger entries with exact/fuzzy amount, date-window, and reference rules. Written in Python for fintech, ledgers, pricing, and risk mathematics, it runs locally and its test suite is fully testable offline.

## Problem

Reconciliation should explain every cent — or flag precisely what is unexplained. This matcher pairs statement to ledger by amount and date tolerance, preferring reference agreement.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Reconcile two JSONL files:

```bash
fin-reconciler statement.jsonl ledger.jsonl --tolerance-days 3 --fuzzy-ref --json
```

3. Strict same-day matching:

```bash
fin-reconciler statement.jsonl ledger.jsonl
```

## Architecture

Candidates filter by rounded amount and `|date delta| <= tolerance`; ranking prefers fuzzy reference hits then smallest delta. Leftovers on either side are reported unmatched, and duplicate statement rows are detected separately.

## Usage

```python
from fin_reconciler import reconcile

report = reconcile(statement, ledger, date_tolerance_days=3)
print(report["is_balanced"])
```

CLI flags: positional `statement` and `ledger`, `--tolerance-days`, `--fuzzy-ref`, and `--json`. Exit `1` when unbalanced.

## License

Apache-2.0. See [LICENSE](LICENSE).
