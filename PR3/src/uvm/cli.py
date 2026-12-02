"""Parse command-line arguments and report user-facing errors."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .assembler import AssemblerError, parse_source
from .dump import write_dump
from .interpreter import VirtualMachine
from .machine_code import MachineCodeError, encode_instruction


def build_parser() -> argparse.ArgumentParser:
    """Configure commands for assembling and executing programs."""
    parser = argparse.ArgumentParser(prog="uvm")
    commands = parser.add_subparsers(dest="command", required=True)
    assemble = commands.add_parser("assemble", help="translate a CSV program")
    assemble.add_argument("source", type=Path, help="input CSV file")
    assemble.add_argument("output", type=Path, help="output binary file")
    assemble.add_argument("--test", action="store_true", help="show bytes")
    interpret = commands.add_parser("interpret", help="run a binary program")
    interpret.add_argument("source", type=Path, help="input binary file")
    interpret.add_argument("output", type=Path, help="output XML dump")
    interpret.add_argument("start", type=int, help="first dump address")
    interpret.add_argument("end", type=int, help="last dump address")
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
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "interpret" and not 0 <= args.start <= args.end:
        parser.error("memory range must satisfy 0 <= start <= end")
    try:
        if args.command == "assemble":
            assemble_program(args.source, args.output, args.test)
        else:
            machine = VirtualMachine(args.source.read_bytes())
            machine.run()
            write_dump(args.output, machine.memory, args.start, args.end)
    except (OSError, AssemblerError, MachineCodeError) as error:
        print(f"uvm: {error}", file=sys.stderr)
        return 1
    return 0
