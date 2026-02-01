from __future__ import annotations

import argparse
import sys
from importlib import metadata
from importlib import import_module


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dphelp",
        description="List datapipes-cli commands.",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Include entry point targets.",
    )
    parser.add_argument(
        "-e",
        "--examples",
        action="store_true",
        help="Print quick usage examples for all datapipes-cli commands.",
    )
    parser.add_argument(
        "-a",
        "--all-help",
        action="store_true",
        help="Print help for all datapipes-cli commands.",
    )
    return parser


def _parse_args(argv: list[str]) -> argparse.Namespace:
    return build_parser().parse_args(argv)


def _list_commands() -> list[tuple[str, str]]:
    try:
        dist = metadata.distribution("datapipes-cli")
    except metadata.PackageNotFoundError:
        return []

    commands: list[tuple[str, str]] = []
    for entry in dist.entry_points:
        if entry.group != "console_scripts":
            continue
        if not entry.value.startswith("datapipes_cli."):
            continue
        commands.append((entry.name, entry.value))

    return sorted(commands, key=lambda item: item[0])


def _describe(command: str) -> str:
    descriptions = {
        "dprolling": "rolling time-window aggregation",
        "dpresample": "resample time-window aggregation",
        "dpgroupby": "groupby aggregation",
        "dpsort": "sort rows by column(s)",
        "dpdrop": "drop column(s)",
        "dpquery": "filter rows with a query expression",
        "dpround": "round float columns",
        "dpsqlread": "read SQL Server query results to CSV",
        "dpassign": "assign new columns from expressions",
        "dphelp": "list available datapipes-cli commands",
    }
    return descriptions.get(command, "datapipes-cli command")


def _example(command: str) -> str:
    examples = {
        "dprolling": "cat data.csv | dprolling 60min sum -t Time -v Value",
        "dpresample": "cat data.csv | dpresample 1D max -t Time -v Value",
        "dpgroupby": "cat data.csv | dpgroupby Category sum -v Value",
        "dpsort": "cat data.csv | dpsort Time",
        "dpdrop": "cat data.csv | dpdrop ColA,ColB",
        "dpquery": "cat data.csv | dpquery \"Value > 10\"",
        "dpround": "cat data.csv | dpround 2",
        "dpsqlread": "cat query.sql | dpsqlread --server HOST --database DB",
        "dpassign": "cat data.csv | dpassign Total=\"Revenue - Discount\"",
        "dphelp": "dphelp -a",
    }
    return examples.get(command, "")


def _load_parser(target: str) -> argparse.ArgumentParser | None:
    module_path, _, attr = target.partition(":")
    if not module_path or not attr:
        return None
    try:
        module = import_module(module_path)
    except Exception:
        return None
    build = getattr(module, "build_parser", None)
    if callable(build):
        return build()
    return None


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])
    commands = _list_commands()

    if not commands:
        print("dphelp: no datapipes-cli commands found", file=sys.stderr)
        return 2

    if args.examples:
        for name, _ in commands:
            if name == "dphelp":
                continue
            example = _example(name)
            if not example:
                continue
            print(f"{name}\t{example}")
        return 0

    if args.all_help:
        first = True
        for name, target in commands:
            if name == "dphelp":
                continue
            parser = _load_parser(target)
            if parser is None:
                print(f"{name}: help unavailable", file=sys.stderr)
                continue
            if not first:
                print("=" * 72)
            first = False
            print(parser.format_help().rstrip())
            print()
        return 0

    print("datapipes-cli commands:")
    for name, target in commands:
        if args.verbose:
            print(f"{name}\t{target}")
        else:
            print(f"{name}\t{_describe(name)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
