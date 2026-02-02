from __future__ import annotations

import argparse
import json
import sys
from typing import Any
from urllib.parse import quote_plus

import pandas as pd


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fpsqlread",
        description=(
            "Read SQL from stdin and output results as CSV. "
            "Example: cat query.sql | fpsqlread --server HOST --database DB"
        ),
    )
    parser.add_argument(
        "--server",
        help="SQL Server host (optionally host,port).",
    )
    parser.add_argument(
        "--database",
        help="Database name.",
    )
    parser.add_argument(
        "--user",
        help="Username (omit for trusted connection).",
    )
    parser.add_argument(
        "--password",
        help="Password (required when --user is provided).",
    )
    parser.add_argument(
        "--trusted",
        action="store_true",
        help="Use trusted connection (defaults to true when --user is omitted).",
    )
    parser.add_argument(
        "--driver",
        default="ODBC Driver 18 for SQL Server",
        help="ODBC driver name (default: ODBC Driver 18 for SQL Server).",
    )
    parser.add_argument(
        "--encrypt",
        action="store_true",
        help="Enable encryption.",
    )
    parser.add_argument(
        "--trust-server-cert",
        action="store_true",
        help="Trust server certificate.",
    )
    parser.add_argument(
        "--url",
        help="Full SQLAlchemy URL (overrides individual connection args).",
    )
    parser.add_argument(
        "--params",
        help="JSON string for query parameters.",
    )
    parser.add_argument(
        "--param",
        action="append",
        help="Query parameter key=value (repeatable).",
    )
    parser.add_argument(
        "--chunksize",
        type=int,
        default=None,
        help="Rows per chunk for streaming output.",
    )
    parser.add_argument(
        "--connect-timeout",
        type=int,
        default=None,
        help="Connect timeout in seconds.",
    )
    parser.add_argument(
        "--query-timeout",
        type=int,
        default=None,
        help="Query timeout in seconds.",
    )
    parser.add_argument(
        "-d",
        "--delimiter",
        default=",",
        help="CSV delimiter (default: ,).",
    )
    parser.add_argument(
        "--null",
        default="",
        help="NULL output value (default: empty).",
    )
    parser.add_argument(
        "--datetime-format",
        default=None,
        help="Datetime output format (optional).",
    )
    return parser


def _parse_args(argv: list[str]) -> argparse.Namespace:
    return build_parser().parse_args(argv)


def _build_params(args: argparse.Namespace) -> dict[str, Any]:
    params: dict[str, Any] = {}
    if args.params:
        try:
            params.update(json.loads(args.params))
        except json.JSONDecodeError as exc:
            raise ValueError("Invalid JSON for --params") from exc
    if args.param:
        for entry in args.param:
            if "=" not in entry:
                raise ValueError(f"Invalid --param '{entry}', expected key=value")
            key, value = entry.split("=", 1)
            params[key] = value
    return params


def _build_url(args: argparse.Namespace) -> str:
    if args.url:
        return args.url

    if args.connect_timeout is not None and args.connect_timeout < 0:
        raise ValueError("--connect-timeout must be >= 0")
    if args.query_timeout is not None and args.query_timeout < 0:
        raise ValueError("--query-timeout must be >= 0")
    if not args.server or not args.database:
        raise ValueError("--server and --database are required unless --url is provided")

    use_trusted = args.trusted or not args.user
    if not use_trusted and not args.password:
        raise ValueError("--password is required when --user is provided")

    parts: list[str] = [
        f"DRIVER={{{args.driver}}}",
        f"SERVER={args.server}",
        f"DATABASE={args.database}",
    ]
    if use_trusted:
        parts.append("Trusted_Connection=yes")
    else:
        parts.append(f"UID={args.user}")
        parts.append(f"PWD={args.password}")
    if args.encrypt:
        parts.append("Encrypt=yes")
    if args.trust_server_cert:
        parts.append("TrustServerCertificate=yes")
    if args.connect_timeout is not None:
        parts.append(f"Connection Timeout={args.connect_timeout}")

    odbc = ";".join(parts)
    return f"mssql+pyodbc:///?odbc_connect={quote_plus(odbc)}"


def _read_sql() -> str:
    sql = sys.stdin.read()
    sql = sql.strip()
    if not sql:
        raise ValueError("No SQL provided on stdin")
    return sql


def _write_frame(
    frame: pd.DataFrame,
    delimiter: str,
    null_value: str,
    datetime_format: str | None,
    header: bool,
) -> None:
    frame.to_csv(
        sys.stdout,
        index=False,
        header=header,
        sep=delimiter,
        na_rep=null_value,
        date_format=datetime_format,
    )


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])

    try:
        sql = _read_sql()
        params = _build_params(args)
        url = _build_url(args)

        try:
            from sqlalchemy import create_engine
        except Exception as exc:  # pragma: no cover - runtime dependency
            raise RuntimeError("sqlalchemy is required for fpsqlread") from exc

        connect_args = {}
        if args.query_timeout is not None:
            connect_args["timeout"] = args.query_timeout
        engine = create_engine(url, connect_args=connect_args)
        with engine.connect() as connection:
            if args.query_timeout is not None:
                connection = connection.execution_options(
                    timeout=args.query_timeout,
                )
            if args.chunksize:
                first = True
                for chunk in pd.read_sql_query(
                    sql,
                    connection,
                    params=params or None,
                    chunksize=args.chunksize,
                ):
                    _write_frame(
                        chunk,
                        delimiter=args.delimiter,
                        null_value=args.null,
                        datetime_format=args.datetime_format,
                        header=first,
                    )
                    first = False
            else:
                frame = pd.read_sql_query(sql, connection, params=params or None)
                _write_frame(
                    frame,
                    delimiter=args.delimiter,
                    null_value=args.null,
                    datetime_format=args.datetime_format,
                    header=True,
                )
    except Exception as exc:  # pragma: no cover - CLI boundary
        print(f"fpsqlread: {exc}", file=sys.stderr)
        return 2

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
