from __future__ import annotations

import argparse
import sys

import pandas as pd

from .utils import apply_agg, coerce_numeric, read_csv, select_value_columns

def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dpresample",
        description=(
            "Read CSV from stdin and output resampled time-window aggregations. "
            "Example: cat data.csv | dpresample 1D max -t Time -v Value"
        ),
    )
    parser.add_argument(
        "rule",
        help="Resample rule, e.g. 1D or 15min.",
    )
    parser.add_argument(
        "agg",
        help="Aggregation to apply (e.g., sum, max, mean, median, quantile).",
    )
    parser.add_argument(
        "-t",
        "--datetime",
        required=True,
        help="Name of the datetime column.",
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
    datetime_col: str,
    values: list[str] | None,
    rule: str,
    agg: str,
    q: float,
) -> pd.DataFrame:
    if datetime_col not in df.columns:
        raise ValueError(f"Missing datetime column: {datetime_col}")

    frame = df.copy()
    frame[datetime_col] = pd.to_datetime(frame[datetime_col])
    value_cols = select_value_columns(frame, values, exclude={datetime_col})
    if not value_cols:
        raise ValueError("No numeric value columns found")
    missing = [col for col in value_cols if col not in frame.columns]
    if missing:
        raise ValueError(f"Missing values column(s): {', '.join(missing)}")
    frame = frame[[datetime_col, *value_cols]]
    frame = coerce_numeric(frame, value_cols)
    frame[value_cols] = frame[value_cols].fillna(0)

    resampled = frame.set_index(datetime_col).sort_index().resample(rule)
    try:
        resampled = apply_agg(resampled, agg, q)
    except Exception as exc:
        raise ValueError(f"Unsupported aggregation: {agg}") from exc
    resampled = resampled.reset_index()

    return resampled[[datetime_col, *value_cols]]


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])

    try:
        df = read_csv(sys.stdin, args.delimiter)
        out = _transform(
            df,
            datetime_col=args.datetime,
            values=args.values,
            rule=args.rule,
            agg=args.agg,
            q=args.quantile,
        )
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"dpresample: {exc}", file=sys.stderr)
        return 2

    out.to_csv(sys.stdout, index=False)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
