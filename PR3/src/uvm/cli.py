"""Parse command-line arguments and report user-facing errors."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .assembler import AssemblerError, parse_source
from .machine_code import encode_instruction


def build_parser() -> argparse.ArgumentParser:
    """Configure command-line arguments for the assembler."""
    parser = argparse.ArgumentParser(prog="uvm")
    commands = parser.add_subparsers(dest="command", required=True)
    assemble = commands.add_parser("assemble", help="translate a CSV program")
    assemble.add_argument("source", type=Path, help="input CSV file")
    assemble.add_argument("output", type=Path, help="output binary file")
    assemble.add_argument("--test", action="store_true", help="show bytes")
    return parser


def assemble_program(source_path: Path, output_path: Path, test: bool) -> None:
    """Translate a CSV file and report the resulting machine code."""
    try:
        with source_path.open(encoding="utf-8-sig", newline="") as source:
            instructions = parse_source(source)
    except (UnicodeError, AssemblerError) as error:
        raise AssemblerError(f"{source_path}: {error}") from None
    encoded = [encode_instruction(item) for item in instructions]
    output_path.write_bytes(b"".join(encoded))
    print(f"Assembled instructions: {len(encoded)}")
    if test:
        for chunk in encoded:
            print(", ".join(f"0x{byte:02X}" for byte in chunk))


def main(argv: Optional[list[str]] = None) -> int:
    """Run the requested operation and return its exit status."""
    args = build_parser().parse_args(argv)
    try:
        assemble_program(args.source, args.output, args.test)
    except (OSError, AssemblerError) as error:
        print(f"uvm: {error}", file=sys.stderr)
        return 1
    return 0
