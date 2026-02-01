from __future__ import annotations

from typing import Iterable, TextIO

import pandas as pd


def read_csv(stream: TextIO, delimiter: str) -> pd.DataFrame:
    return pd.read_csv(stream, sep=delimiter)


def coerce_numeric(frame: pd.DataFrame, columns: Iterable[str]) -> pd.DataFrame:
    for col in columns:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    return frame


def select_value_columns(df: pd.DataFrame, values: list[str] | None, exclude: set[str]) -> list[str]:
    if values:
        return values

    numeric_cols = df.select_dtypes(include="number").columns
    return [col for col in numeric_cols if col not in exclude]


def apply_agg(frame: pd.DataFrame, agg: str, q: float) -> pd.DataFrame:
    if agg == "quantile":
        return frame.quantile(q)
    return frame.aggregate(agg)
