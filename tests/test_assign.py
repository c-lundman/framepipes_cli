import pandas as pd

from framepipes_cli.assign import _parse_assignments, _transform


def test_parse_assignments():
    out = _parse_assignments(["A=1", "B=Value + 2"])
    assert out == {"A": "1", "B": "Value + 2"}


def test_assign_expression():
    df = pd.DataFrame({"Revenue": [10, 20], "Discount": [1, 2]})
    out = _transform(df, {"Total": "Revenue - Discount"})
    assert list(out["Total"]) == [9, 18]
