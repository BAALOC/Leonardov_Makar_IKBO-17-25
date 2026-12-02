"""Verify binary encoding against the four reference instructions."""

import unittest
from pathlib import Path

from uvm.assembler import parse_source
from uvm.machine_code import encode_instruction

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"
REFERENCE_BYTES = (
    bytes.fromhex("DB 8F 00"),
    bytes.fromhex("14 70 00 00"),
    bytes.fromhex("8F D7 05"),
    bytes.fromhex("4E 01"),
)


class MachineCodeTests(unittest.TestCase):
    """Check that the machine code satisfies the specified format."""

    def test_reference_bytes(self):
        """Match every reference instruction byte for byte."""
        with (EXAMPLES / "specification.csv").open(newline="") as source:
            program = parse_source(source)
        self.assertEqual(tuple(map(encode_instruction, program)),
                         REFERENCE_BYTES)


if __name__ == "__main__":
    unittest.main()
