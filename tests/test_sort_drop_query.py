import pandas as pd

from framepipes_cli.drop import _transform as drop_transform
from framepipes_cli.query import _transform as query_transform
from framepipes_cli.sort import _transform as sort_transform


def test_drop_columns():
    df = pd.DataFrame({"A": [1, 2], "B": [3, 4], "C": [5, 6]})
    out = drop_transform(df, ["B"])
    assert list(out.columns) == ["A", "C"]


def test_sort_desc():
    df = pd.DataFrame({"A": [2, 1, 3], "B": ["x", "y", "z"]})
    out = sort_transform(df, ["A"], desc=True)
    assert list(out["A"]) == [3, 2, 1]


def test_query_expr():
    df = pd.DataFrame({"Value": [5, 15, 25], "Category": ["A", "B", "A"]})
    out = query_transform(df, "Value >= 15 and Category == 'A'")
    assert list(out["Value"]) == [25]
