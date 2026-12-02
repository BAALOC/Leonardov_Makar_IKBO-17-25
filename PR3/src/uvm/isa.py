"""Describe the instruction set and intermediate representation."""

from dataclasses import dataclass
from enum import IntEnum


class Opcode(IntEnum):
    """Identify instructions by their three-bit operation code."""

    LOAD = 3
    READ = 4
    MUL = 6
    WRITE = 7


@dataclass(frozen=True)
class Field:
    """Describe one operand field within an instruction."""

    name: str
    offset: int
    width: int

    @property
    def maximum(self) -> int:
        """Return the largest unsigned value of this field."""
        return (1 << self.width) - 1


@dataclass(frozen=True)
class Layout:
    """Describe an instruction's byte length and operand fields."""

    size: int
    fields: tuple[Field, ...]


REGISTER_BITS = 3
REGISTER_COUNT = 1 << REGISTER_BITS
REGISTER_B = Field("B", 3, REGISTER_BITS)
REGISTER_C = Field("C", 6, REGISTER_BITS)

LAYOUTS = {
    Opcode.LOAD: Layout(
        3, (Field("B", 3, 12), Field("C", 15, REGISTER_BITS))
    ),
    Opcode.READ: Layout(4, (REGISTER_B, Field("C", 6, 26))),
    Opcode.WRITE: Layout(3, (REGISTER_B, REGISTER_C, Field("D", 9, 14))),
    Opcode.MUL: Layout(2, (REGISTER_B, REGISTER_C)),
}


@dataclass(frozen=True)
class Instruction:
    """Represent a decoded operation and its operands in field order."""

    opcode: Opcode
    operands: tuple[int, ...]

    def format_fields(self) -> str:
        """Render the instruction using the manual's field notation."""
        fields = LAYOUTS[self.opcode].fields
        parts = [f"A={int(self.opcode)}"]
        parts.extend(
            f"{field.name}={value}"
            for field, value in zip(fields, self.operands)
        )
        return ", ".join(parts)
