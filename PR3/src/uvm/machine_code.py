"""Encode and decode instructions using the variant 12 bit layout."""

from collections.abc import Mapping

from .isa import LAYOUTS, Instruction, Opcode

BYTE_ORDER = "little"
OPCODE_MASK = 0b111
MAX_BYTE_VALUE = 0xFF
NON_BYTE_CELL = "instruction contains a non-byte cell"


class MachineCodeError(ValueError):
    """Report an instruction that cannot be decoded or executed."""


def encode_instruction(instruction: Instruction) -> bytes:
    """Pack the opcode and operands into a little-endian byte string."""
    layout = LAYOUTS[instruction.opcode]
    word = int(instruction.opcode)
    for field, value in zip(layout.fields, instruction.operands):
        word |= value << field.offset
    return word.to_bytes(layout.size, BYTE_ORDER)


def decode_instruction(
    memory: Mapping[int, int], address: int, program_size: int
) -> Instruction:
    """Decode an instruction at a program address in shared memory."""
    first_byte = memory[address]
    if not 0 <= first_byte <= MAX_BYTE_VALUE:
        raise MachineCodeError(NON_BYTE_CELL)
    opcode_value = first_byte & OPCODE_MASK
    try:
        opcode = Opcode(opcode_value)
    except ValueError:
        raise MachineCodeError(f"invalid opcode {opcode_value}") from None
    layout = LAYOUTS[opcode]
    end = address + layout.size
    if end > program_size:
        raise MachineCodeError("truncated instruction")
    try:
        raw = bytes(memory[index] for index in range(address, end))
    except ValueError:
        raise MachineCodeError(NON_BYTE_CELL) from None
    word = int.from_bytes(raw, BYTE_ORDER)
    operands = tuple(
        (word >> field.offset) & field.maximum for field in layout.fields
    )
    return Instruction(opcode, operands)
