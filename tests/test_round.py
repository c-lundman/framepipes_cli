import pandas as pd

from framepipes_cli.round import _transform


def test_round_float_columns():
    df = pd.DataFrame({"A": [1.234, 2.345], "B": [1, 2]})
    out = _transform(df, 1)
    assert list(out["A"]) == [1.2, 2.3]
    assert list(out["B"]) == [1, 2]
