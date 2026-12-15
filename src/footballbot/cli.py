"""Command-line entry point.

Commands available so far:

* ``footballbot data build``: download, clean, validate and store match data.

More commands (e.g. ``footballbot predict``) will be added in later roadmap
phases. See docs/roadmap.md.
"""

import argparse
import logging
from pathlib import Path

from footballbot import __version__
from footballbot.data.seasons import DEFAULT_SEASONS, LEAGUES, Season


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="footballbot",
        description="Predict over/under total-goals probabilities for football matches.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command")

    data = commands.add_parser("data", help="Manage match data.")
    data_commands = data.add_subparsers(dest="data_command", required=True)
    build = data_commands.add_parser(
        "build", help="Download (if needed), clean, validate and store match data."
    )
    build.add_argument(
        "--league",
        action="append",
        choices=sorted(LEAGUES),
        help="League to include (repeatable). Default: all.",
    )
    build.add_argument(
        "--season",
        action="append",
        type=Season.parse,
        help="Season such as 2018-19 (repeatable). Default: the phase 1 seasons.",
    )
    build.add_argument(
        "--refresh",
        action="store_true",
        help="Download again even if a finished season is already saved locally.",
    )
    build.add_argument("--data-dir", type=Path, default=Path("data"), help="Default: ./data")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "data" and args.data_command == "build":
        return _data_build(args)
    parser.print_help()
    return 0


def _data_build(args: argparse.Namespace) -> int:
    # Imported here so that `footballbot --help` stays fast (pandas is heavy).
    from footballbot.data.pipeline import build_matches, load_matches

    logging.basicConfig(level=logging.INFO, format="%(message)s")
    leagues = args.league or sorted(LEAGUES)
    seasons = args.season or [Season.parse(s) for s in DEFAULT_SEASONS]
    build_matches(leagues, seasons, args.data_dir, refresh=args.refresh)
    matches = load_matches(args.data_dir)
    summary = matches.groupby(["league", "season"]).size().unstack(0)
    print(f"\n{len(matches)} matches stored. Matches per season:\n{summary}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
