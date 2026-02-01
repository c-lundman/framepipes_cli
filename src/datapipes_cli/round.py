from __future__ import annotations

import argparse
import sys

import pandas as pd

from .utils import read_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dpround",
        description=(
            "Read CSV from stdin and round float columns. "
            "Example: cat data.csv | dpround 2"
        ),
    )
    parser.add_argument(
        "decimals",
        type=int,
        help="Number of decimal places to round to.",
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


def _transform(df: pd.DataFrame, decimals: int) -> pd.DataFrame:
    float_cols = df.select_dtypes(include="float").columns
    if len(float_cols) == 0:
        return df
    df = df.copy()
    df[float_cols] = df[float_cols].round(decimals)
    return df


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])

    try:
        df = read_csv(sys.stdin, args.delimiter)
        out = _transform(df, args.decimals)
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"dpround: {exc}", file=sys.stderr)
        return 2

    out.to_csv(sys.stdout, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
