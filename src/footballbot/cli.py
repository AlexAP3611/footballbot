"""Command-line entry point.

For now it only prints the version. The real commands (e.g. ``footballbot predict``)
will be added in later roadmap phases. See docs/roadmap.md.
"""

import argparse

from footballbot import __version__


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="footballbot",
        description="Predict over/under total-goals probabilities for football matches.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    parser.parse_args(argv)
    parser.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
