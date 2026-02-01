import pandas as pd

from cl_rollsum.cli import _transform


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
        values_col="Value",
        rolling_freq="60s",
        resample_freq="30s",
    )

    assert list(out.columns) == ["Time", "Value"]
    assert len(out) == 5
    assert out.loc[out["Time"] == pd.Timestamp("2024-01-01 00:00:00"), "Value"].iloc[0] == 3
    assert out.loc[out["Time"] == pd.Timestamp("2024-01-01 00:00:30"), "Value"].iloc[0] == 3
