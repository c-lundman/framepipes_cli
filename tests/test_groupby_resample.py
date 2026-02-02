import pandas as pd

from framepipes_cli.groupby import _transform as groupby_transform
from framepipes_cli.resample import _transform as resample_transform


def test_groupby_sum_all_numeric():
    df = pd.DataFrame(
        {
            "Category": ["A", "A", "B"],
            "Value": [1, 2, 3],
            "Other": [10, 20, 30],
        }
    )

    out = groupby_transform(df, by=["Category"], values=None, agg="sum", q=0.5)

    assert list(out.columns) == ["Category", "Value", "Other"]
    assert out.loc[out["Category"] == "A", "Value"].iloc[0] == 3
    assert out.loc[out["Category"] == "B", "Other"].iloc[0] == 30


def test_resample_max():
    df = pd.DataFrame(
        {
            "Time": [
                "2024-01-01 00:00:00",
                "2024-01-01 00:30:00",
                "2024-01-02 00:00:00",
            ],
            "Value": [1, 5, 3],
        }
    )

    out = resample_transform(
        df,
        datetime_col="Time",
        values=["Value"],
        rule="1D",
        agg="max",
        q=0.5,
    )

    assert list(out.columns) == ["Time", "Value"]
    assert out.loc[out["Time"] == pd.Timestamp("2024-01-01"), "Value"].iloc[0] == 5
