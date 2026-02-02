import pytest

from framepipes_cli import sqlread


def test_build_url_trusted_default():
    args = sqlread.build_parser().parse_args(
        ["--server", "localhost", "--database", "db"]
    )
    url = sqlread._build_url(args)
    assert "Trusted_Connection%3Dyes" in url


def test_build_params_from_json_and_pairs():
    args = sqlread.build_parser().parse_args(
        ["--server", "s", "--database", "d", "--params", "{\"a\": 1}", "--param", "b=2"]
    )
    params = sqlread._build_params(args)
    assert params == {"a": 1, "b": "2"}


def test_build_params_invalid_pair():
    args = sqlread.build_parser().parse_args(
        ["--server", "s", "--database", "d", "--param", "bad"]
    )
    with pytest.raises(ValueError):
        sqlread._build_params(args)
