from __future__ import annotations

import argparse
import sys
from importlib import metadata


def _parse_args(argv: list[str]) -> argparse.Namespace:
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
    return parser.parse_args(argv)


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
        "dphelp": "list available datapipes-cli commands",
    }
    return descriptions.get(command, "datapipes-cli command")


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv or sys.argv[1:])
    commands = _list_commands()

    if not commands:
        print("dphelp: no datapipes-cli commands found", file=sys.stderr)
        return 2

    print("datapipes-cli commands:")
    for name, target in commands:
        if args.verbose:
            print(f"{name}\t{target}")
        else:
            print(f"{name}\t{_describe(name)}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
