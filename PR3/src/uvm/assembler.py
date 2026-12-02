"""Translate UTF-8 CSV instructions into an intermediate program."""

import csv
import re
from typing import TextIO

from .isa import LAYOUTS, Field, Instruction, Opcode

DECIMAL = re.compile(r"[0-9]+")


class AssemblerError(ValueError):
    """Report invalid assembly source."""


def parse_operand(text: str, field: Field) -> int:
    """Read an unsigned decimal operand within its field width."""
    value_text = text.strip()
    if not DECIMAL.fullmatch(value_text):
        raise AssemblerError(f"{field.name}: expected a decimal integer")
    digits = value_text.lstrip("0") or "0"
    maximum = field.maximum
    if len(digits) > len(str(maximum)) or int(digits) > maximum:
        raise AssemblerError(f"{field.name}: expected 0..{maximum}")
    return int(digits)


def parse_instruction(row: list[str]) -> Instruction:
    """Translate a CSV record into one validated instruction."""
    mnemonic = row[0].strip().upper()
    try:
        opcode = Opcode[mnemonic]
    except KeyError:
        raise AssemblerError(f"unknown instruction {mnemonic!r}") from None
    fields = LAYOUTS[opcode].fields
    if len(row) != len(fields) + 1:
        raise AssemblerError(f"{mnemonic}: expected {len(fields)} operands")
    operands = tuple(
        parse_operand(text, field) for text, field in zip(row[1:], fields)
    )
    return Instruction(opcode, operands)


def parse_source(source: TextIO) -> list[Instruction]:
    """Parse CSV input and include the source line in error messages."""
    reader = csv.reader(source, strict=True, skipinitialspace=True)
    instructions = []
    try:
        for row in reader:
            if not row or (len(row) == 1 and not row[0].strip()):
                continue
            instructions.append(parse_instruction(row))
    except (csv.Error, AssemblerError) as error:
        raise AssemblerError(f"line {reader.line_num}: {error}") from None
    return instructions
