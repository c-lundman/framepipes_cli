import argparse
import sys
from typing import TextIO

import pandas as pd


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="cl-rollsum",
        description="Read CSV from stdin and output rolling time-window sums.",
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
        required=True,
        help="Name of the numeric value column.",
    )
    parser.add_argument(
        "-f",
        "--freq",
        required=True,
        help="Rolling window frequency, e.g. 60min.",
    )
    parser.add_argument(
        "-r",
        "--resample",
        default=None,
        help="Optional resample frequency before rolling, e.g. 1min.",
    )
    parser.add_argument(
        "-d",
        "--delimiter",
        default=",",
        help="CSV delimiter (default: ,).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default=None,
        help="Optional output file path (default: stdout).",
    )
    return parser.parse_args(argv)


def _read_csv(stream: TextIO, delimiter: str) -> pd.DataFrame:
    return pd.read_csv(stream, sep=delimiter)


def _transform(
    df: pd.DataFrame,
    datetime_col: str,
    values_col: str,
    rolling_freq: str,
    resample_freq: str | None,
) -> pd.DataFrame:
    if datetime_col not in df.columns:
        raise ValueError(f"Missing datetime column: {datetime_col}")
    if values_col not in df.columns:
        raise ValueError(f"Missing values column: {values_col}")

    frame = df[[datetime_col, values_col]].copy()
    frame[datetime_col] = pd.to_datetime(frame[datetime_col])
    frame[values_col] = frame[values_col].fillna(0)

    grouped = frame.groupby(datetime_col, as_index=False)[values_col].sum()
    grouped = grouped.set_index(datetime_col).sort_index()

    if resample_freq:
        grouped = grouped.resample(resample_freq).sum()

    rolled = grouped.rolling(rolling_freq).sum()
    rolled = rolled.reset_index()

    return rolled[[datetime_col, values_col]]


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])

    try:
        df = _read_csv(sys.stdin, args.delimiter)
        out = _transform(
            df,
            datetime_col=args.datetime,
            values_col=args.values,
            rolling_freq=args.freq,
            resample_freq=args.resample,
        )
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"cl-rollsum: {exc}", file=sys.stderr)
        return 2

    if args.output:
        out.to_csv(args.output, index=False)
    else:
        out.to_csv(sys.stdout, index=False)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
