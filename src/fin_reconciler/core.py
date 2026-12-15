"""Bank statement vs ledger reconciliation with fuzzy date/amount rules."""

from __future__ import annotations

from datetime import date


def _to_date(value):
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def _amount_key(record):
    return round(float(record.get("amount", 0) or 0), 2)


def reconcile(statement, ledger, date_tolerance_days=0, fuzzy_ref=False):
    remaining = list(range(len(ledger or [])))
    matches = []
    unmatched_statement = []
    for stmt in statement or []:
        amount = _amount_key(stmt)
        stmt_date = _to_date(stmt.get("date"))
        stmt_ref = str(stmt.get("reference", ""))
        best_index, best_rank = None, 10**9
        for idx in remaining:
            entry = ledger[idx]
            if _amount_key(entry) != amount:
                continue
            delta = abs((_to_date(entry.get("date")) - stmt_date).days)
            if delta > date_tolerance_days:
                continue
            rank = delta
            if (
                fuzzy_ref
                and stmt_ref
                and stmt_ref.lower() in str(entry.get("reference", "")).lower()
            ):
                rank -= 1000
            if rank < best_rank:
                best_rank, best_index = rank, idx
        if best_index is None:
            unmatched_statement.append(stmt)
        else:
            remaining.remove(best_index)
            matches.append(
                {
                    "statement": stmt,
                    "ledger": ledger[best_index],
                    "date_delta_days": abs(
                        (_to_date(ledger[best_index].get("date")) - stmt_date).days
                    ),
                }
            )
    unmatched_ledger = [ledger[i] for i in remaining]
    return {
        "matched": matches,
        "unmatched_statement": unmatched_statement,
        "unmatched_ledger": unmatched_ledger,
        "is_balanced": not unmatched_statement and not unmatched_ledger,
    }


def find_duplicates(records):
    seen = {}
    duplicates = []
    for record in records or []:
        key = (str(record.get("date")), _amount_key(record), str(record.get("reference", "")))
        if key in seen:
            duplicates.append(record)
        seen[key] = record
    return duplicates
