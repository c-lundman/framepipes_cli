from __future__ import annotations

import argparse
import sys
from importlib import metadata
from importlib import import_module


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="fphelp",
        description="List framepipes-cli commands.",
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
        help="Print quick usage examples for all framepipes-cli commands.",
    )
    parser.add_argument(
        "-a",
        "--all-help",
        action="store_true",
        help="Print help for all framepipes-cli commands.",
    )
    return parser


def _parse_args(argv: list[str]) -> argparse.Namespace:
    return build_parser().parse_args(argv)


def _list_commands() -> list[tuple[str, str]]:
    try:
        dist = metadata.distribution("framepipes-cli")
    except metadata.PackageNotFoundError:
        return []

    commands: list[tuple[str, str]] = []
    for entry in dist.entry_points:
        if entry.group != "console_scripts":
            continue
        if not entry.value.startswith("framepipes_cli."):
            continue
        commands.append((entry.name, entry.value))

    return sorted(commands, key=lambda item: item[0])


def _describe(command: str) -> str:
    descriptions = {
        "fprolling": "rolling time-window aggregation",
        "fpresample": "resample time-window aggregation",
        "fpgroupby": "groupby aggregation",
        "fpsort": "sort rows by column(s)",
        "fpdrop": "drop column(s)",
        "fpquery": "filter rows with a query expression",
        "fpround": "round float columns",
        "fpsqlread": "read SQL Server query results to CSV",
        "fpassign": "assign new columns from expressions",
        "fphelp": "list available framepipes-cli commands",
    }
    return descriptions.get(command, "framepipes-cli command")


def _example(command: str) -> str:
    examples = {
        "fprolling": "cat data.csv | fprolling 60min sum -t Time -v Value",
        "fpresample": "cat data.csv | fpresample 1D max -t Time -v Value",
        "fpgroupby": "cat data.csv | fpgroupby Category sum -v Value",
        "fpsort": "cat data.csv | fpsort Time",
        "fpdrop": "cat data.csv | fpdrop ColA,ColB",
        "fpquery": "cat data.csv | fpquery \"Value > 10\"",
        "fpround": "cat data.csv | fpround 2",
        "fpsqlread": "cat query.sql | fpsqlread --server HOST --database DB",
        "fpassign": "cat data.csv | fpassign Total=\"Revenue - Discount\"",
        "fphelp": "fphelp -a",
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
        print("fphelp: no framepipes-cli commands found", file=sys.stderr)
        return 2

    if args.examples:
        for name, _ in commands:
            if name == "fphelp":
                continue
            example = _example(name)
            if not example:
                continue
            print(f"{name}\t{example}")
        return 0

    if args.all_help:
        first = True
        for name, target in commands:
            if name == "fphelp":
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

    print("framepipes-cli commands:")
    for name, target in commands:
        if args.verbose:
            print(f"{name}\t{target}")
        else:
            print(f"{name}\t{_describe(name)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
