import json

from fin_reconciler import find_duplicates, reconcile
from fin_reconciler.cli import main

STATEMENT = [
    {"date": "2026-01-05", "amount": -120.50, "reference": "INV-1"},
    {"date": "2026-01-06", "amount": 500.00, "reference": "PAY-9"},
]
LEDGER = [
    {"date": "2026-01-05", "amount": -120.50, "reference": "INV-1"},
    {"date": "2026-01-08", "amount": 500.00, "reference": "payment pay-9 received"},
]


def test_exact_and_fuzzy_matching():
    strict = reconcile(STATEMENT, LEDGER)
    assert len(strict["matched"]) == 1
    fuzzy = reconcile(STATEMENT, LEDGER, date_tolerance_days=3, fuzzy_ref=True)
    assert fuzzy["is_balanced"] is True
    assert fuzzy["matched"][1]["date_delta_days"] == 2


def test_duplicates():
    rows = STATEMENT + [STATEMENT[0]]
    assert len(find_duplicates(rows)) == 1


def test_cli(tmp_path, capsys):
    stmt = tmp_path / "stmt.jsonl"
    ledger = tmp_path / "led.jsonl"
    stmt.write_text("\n".join(json.dumps(r) for r in STATEMENT))
    ledger.write_text("\n".join(json.dumps(r) for r in LEDGER))
    assert main([str(stmt), str(ledger), "--tolerance-days", "3", "--json"]) == 0
    assert '"is_balanced": true' in capsys.readouterr().out
