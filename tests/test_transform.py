import pandas as pd

from framepipes_cli.rolling import _transform


def test_transform_group_resample_roll():
    df = pd.DataFrame(
        {
            "Time": [
                "2024-01-01 00:00:00",
                "2024-01-01 00:00:00",
                "2024-01-01 00:00:30",
                "2024-01-01 00:02:00",
            ],
            "Value": [1, 2, None, 4],
        }
    )

    out = _transform(
        df,
        datetime_col="Time",
        values=["Value"],
        window="60s",
        agg="sum",
        q=0.5,
    )

    assert list(out.columns) == ["Time", "Value"]
    assert len(out) == 3
    assert out.loc[out["Time"] == pd.Timestamp("2024-01-01 00:00:00"), "Value"].iloc[0] == 3
    assert out.loc[out["Time"] == pd.Timestamp("2024-01-01 00:00:30"), "Value"].iloc[0] == 3
