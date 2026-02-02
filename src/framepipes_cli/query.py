from __future__ import annotations

import argparse
import sys

import pandas as pd

from .utils import read_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fpquery",
        description=(
            "Read CSV from stdin and filter rows with a pandas query expression. "
            "Example: cat data.csv | fpquery \"Revenue > 50 and Category == 'A'\""
        ),
    )
    parser.add_argument(
        "expr",
        help="Pandas query expression (quote it in your shell).",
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


def _transform(df: pd.DataFrame, expr: str) -> pd.DataFrame:
    try:
        return df.query(expr)
    except Exception as exc:
        raise ValueError(f"Invalid query: {expr}") from exc


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])

    try:
        df = read_csv(sys.stdin, args.delimiter)
        out = _transform(df, args.expr)
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"fpquery: {exc}", file=sys.stderr)
        return 2

    out.to_csv(sys.stdout, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
