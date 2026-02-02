from __future__ import annotations

import argparse
import sys

import pandas as pd

from .utils import read_csv


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fpsort",
        description=(
            "Read CSV from stdin and sort rows. "
            "Example: cat data.csv | fpsort Time"
        ),
    )
    parser.add_argument(
        "by",
        help="Sort column(s), comma-separated.",
    )
    parser.add_argument(
        "--desc",
        action="store_true",
        help="Sort descending (applies to all columns).",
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


def _transform(df: pd.DataFrame, by: list[str], desc: bool) -> pd.DataFrame:
    missing = [col for col in by if col not in df.columns]
    if missing:
        raise ValueError(f"Missing sort column(s): {', '.join(missing)}")
    return df.sort_values(by=by, ascending=not desc, kind="mergesort")


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])

    try:
        df = read_csv(sys.stdin, args.delimiter)
        out = _transform(
            df,
            by=[col.strip() for col in args.by.split(",") if col.strip()],
            desc=args.desc,
        )
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"fpsort: {exc}", file=sys.stderr)
        return 2

    out.to_csv(sys.stdout, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
