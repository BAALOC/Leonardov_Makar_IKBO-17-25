"""Check CSV parsing against the specification and validate errors."""

import unittest
from io import StringIO
from pathlib import Path

from uvm.assembler import AssemblerError, parse_source

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


class AssemblerTests(unittest.TestCase):
    """Verify translation from CSV into instruction fields."""

    def test_reference_fields(self):
        """Match every field in the four examples from the manual."""
        with (EXAMPLES / "specification.csv").open(newline="") as source:
            program = parse_source(source)
        self.assertEqual(
            [instruction.format_fields() for instruction in program],
            [
                "A=3, B=507, C=1",
                "A=4, B=2, C=448",
                "A=7, B=1, C=6, D=747",
                "A=6, B=1, C=5",
            ],
        )

    def test_spacing_and_case(self):
        """Allow blank lines, whitespace and lowercase names."""
        source = StringIO('\n   \n load , 0007 , "2"\n')
        instruction, = parse_source(source)
        self.assertEqual(instruction.operands, (7, 2))

    def test_field_boundaries(self):
        """Accept zero and the upper bounds of the operand fields."""
        source = StringIO("LOAD,4095,7\nREAD,7,67108863\nWRITE,0,0,16383\n")
        self.assertEqual(
            [instruction.operands for instruction in parse_source(source)],
            [(4095, 7), (7, 67108863), (0, 0, 16383)],
        )

    def test_invalid_source(self):
        """Report the line number and reason for invalid source."""
        cases = {
            "NOP": "unknown instruction 'NOP'",
            "LOAD,1": "LOAD: expected 2 operands",
            "MUL,0,1,2": "MUL: expected 2 operands",
            "MUL,0,-1": "C: expected a decimal integer",
            "MUL,0,": "C: expected a decimal integer",
            "LOAD,4096,0": "B: expected 0..4095",
            "LOAD,0,8": "C: expected 0..7",
            "READ,2,67108864": "C: expected 0..67108863",
            "WRITE,0,0,16384": "D: expected 0..16383",
            'LOAD,"1,0': "unexpected end of data",
        }
        for row, message in cases.items():
            with self.subTest(row=row):
                source = StringIO(f"LOAD,0,0\n{row}\n")
                with self.assertRaises(AssemblerError) as raised:
                    parse_source(source)
                self.assertEqual(str(raised.exception), f"line 2: {message}")


if __name__ == "__main__":
    unittest.main()
