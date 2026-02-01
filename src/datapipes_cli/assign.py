from __future__ import annotations

import argparse
import sys
from typing import Any

import numpy as np
import pandas as pd

from .utils import read_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dpassign",
        description=(
            "Read CSV from stdin and assign new columns from expressions. "
            "Example: cat data.csv | dpassign Total=\"Revenue - Discount\""
        ),
    )
    parser.add_argument(
        "assignments",
        nargs="+",
        help="Assignments in the form Col=Expr (quote expressions in your shell).",
    )
    parser.add_argument(
        "-d",
        "--delimiter",
        default=",",
        help="CSV delimiter (default: ,).",
    )
    return parser


def _parse_args(argv: list[str]) -> argparse.Namespace:
    return build_parser().parse_args(argv)


def _parse_assignments(items: list[str]) -> dict[str, str]:
    assignments: dict[str, str] = {}
    for item in items:
        if "=" not in item:
            raise ValueError(f"Invalid assignment '{item}', expected Col=Expr")
        key, expr = item.split("=", 1)
        key = key.strip()
        expr = expr.strip()
        if not key or not expr:
            raise ValueError(f"Invalid assignment '{item}', expected Col=Expr")
        assignments[key] = expr
    return assignments


def _transform(df: pd.DataFrame, assignments: dict[str, str]) -> pd.DataFrame:
    frame = df.copy()
    local_dict: dict[str, Any] = {"np": np}
    local_dict.update(frame)

    for col, expr in assignments.items():
        try:
            frame[col] = pd.eval(expr, local_dict=local_dict, engine="python")
        except Exception as exc:
            raise ValueError(f"Invalid expression for {col}: {expr}") from exc
        local_dict[col] = frame[col]

    return frame


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])

    try:
        df = read_csv(sys.stdin, args.delimiter)
        assignments = _parse_assignments(args.assignments)
        out = _transform(df, assignments)
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"dpassign: {exc}", file=sys.stderr)
        return 2

    out.to_csv(sys.stdout, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
