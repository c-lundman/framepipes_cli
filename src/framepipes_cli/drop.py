from __future__ import annotations

import argparse
import sys

import pandas as pd

from .utils import read_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fpdrop",
        description=(
            "Read CSV from stdin and drop columns. "
            "Example: cat data.csv | fpdrop ColA,ColB"
        ),
    )
    parser.add_argument(
        "columns",
        help="Column(s) to drop, comma-separated.",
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


def _transform(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    missing = [col for col in columns if col not in df.columns]
    if missing:
        raise ValueError(f"Missing drop column(s): {', '.join(missing)}")
    return df.drop(columns=columns)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])

    try:
        df = read_csv(sys.stdin, args.delimiter)
        out = _transform(
            df,
            columns=[col.strip() for col in args.columns.split(",") if col.strip()],
        )
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"fpdrop: {exc}", file=sys.stderr)
        return 2

    out.to_csv(sys.stdout, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
