"""CLI for fin-reconciler."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import find_duplicates, reconcile


def build_parser():
    p = argparse.ArgumentParser(
        prog="fin-reconciler", description="Reconcile statement lines against ledger entries."
    )
    p.add_argument("statement", type=Path, help="statement JSONL")
    p.add_argument("ledger", type=Path, help="ledger JSONL")
    p.add_argument("--tolerance-days", type=int, default=0)
    p.add_argument("--fuzzy-ref", action="store_true")
    p.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def _load(path):
    return [
        json.loads(line)
        for line in Path(path).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        statement = _load(args.statement)
        ledger = _load(args.ledger)
        report = reconcile(
            statement, ledger, date_tolerance_days=args.tolerance_days, fuzzy_ref=args.fuzzy_ref
        )
        report["duplicate_statement_rows"] = find_duplicates(statement)
        if args.json:
            print(json.dumps(report, indent=2, default=str))
        else:
            print(
                f"matched={len(report['matched'])} "
                f"unmatched_statement={len(report['unmatched_statement'])} "
                f"unmatched_ledger={len(report['unmatched_ledger'])}"
            )
        return 0 if report["is_balanced"] else 1
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
