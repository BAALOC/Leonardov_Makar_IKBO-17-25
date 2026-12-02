"""Parse command-line arguments and report user-facing errors."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .assembler import AssemblerError, parse_source


def build_parser() -> argparse.ArgumentParser:
    """Configure command-line arguments for the assembler."""
    parser = argparse.ArgumentParser(prog="uvm")
    commands = parser.add_subparsers(dest="command", required=True)
    assemble = commands.add_parser("assemble", help="translate a CSV program")
    assemble.add_argument("source", type=Path, help="input CSV file")
    assemble.add_argument("output", type=Path, help="output binary file")
    assemble.add_argument("--test", action="store_true", help="show fields")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    """Run the requested operation and return its exit status."""
    args = build_parser().parse_args(argv)
    try:
        with args.source.open(encoding="utf-8-sig", newline="") as source:
            instructions = parse_source(source)
    except (OSError, UnicodeError, AssemblerError) as error:
        print(f"uvm: {args.source}: {error}", file=sys.stderr)
        return 1
    if args.test:
        for instruction in instructions:
            print(instruction.format_fields())
    return 0
