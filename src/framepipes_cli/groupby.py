from __future__ import annotations

import argparse
import sys

import pandas as pd

from .utils import apply_agg, coerce_numeric, read_csv, select_value_columns

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fpgroupby",
        description=(
            "Read CSV from stdin and output groupby aggregations. "
            "Example: cat data.csv | fpgroupby Category sum -v Value"
        ),
    )
    parser.add_argument(
        "by",
        help="Groupby column(s), comma-separated.",
    )
    parser.add_argument(
        "agg",
        help="Aggregation to apply (e.g., sum, max, mean, median, quantile).",
    )
    parser.add_argument(
        "-v",
        "--values",
        action="append",
        help="Value column(s). Repeatable. Defaults to all numeric columns.",
    )
    parser.add_argument(
        "-q",
        "--quantile",
        type=float,
        default=0.5,
        help="Quantile value when agg=quantile (default: 0.5).",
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


def _transform(
    df: pd.DataFrame,
    by: list[str],
    values: list[str] | None,
    agg: str,
    q: float,
) -> pd.DataFrame:
    missing = [col for col in by if col not in df.columns]
    if missing:
        raise ValueError(f"Missing groupby column(s): {', '.join(missing)}")

    frame = df.copy()
    value_cols = select_value_columns(frame, values, exclude=set(by))
    if not value_cols:
        raise ValueError("No numeric value columns found")
    missing_values = [col for col in value_cols if col not in frame.columns]
    if missing_values:
        raise ValueError(f"Missing values column(s): {', '.join(missing_values)}")
    frame = frame[[*by, *value_cols]]
    frame = coerce_numeric(frame, value_cols)
    frame[value_cols] = frame[value_cols].fillna(0)

    grouped = frame.groupby(by, as_index=False)[value_cols]
    try:
        grouped = apply_agg(grouped, agg, q)
    except Exception as exc:
        raise ValueError(f"Unsupported aggregation: {agg}") from exc

    return grouped[[*by, *value_cols]]


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])

    try:
        df = read_csv(sys.stdin, args.delimiter)
        out = _transform(
            df,
            by=[col.strip() for col in args.by.split(",") if col.strip()],
            values=args.values,
            agg=args.agg,
            q=args.quantile,
        )
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"fpgroupby: {exc}", file=sys.stderr)
        return 2

    out.to_csv(sys.stdout, index=False)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
