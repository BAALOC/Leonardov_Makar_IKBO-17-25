"""Encode intermediate instructions using the variant 12 bit layout."""

from .isa import LAYOUTS, Instruction

BYTE_ORDER = "little"


def encode_instruction(instruction: Instruction) -> bytes:
    """Pack the opcode and operands into a little-endian byte string."""
    layout = LAYOUTS[instruction.opcode]
    word = int(instruction.opcode)
    for field, value in zip(layout.fields, instruction.operands):
        word |= value << field.offset
    return word.to_bytes(layout.size, BYTE_ORDER)
