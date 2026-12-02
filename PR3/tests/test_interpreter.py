"""Check decoding, shared memory and execution of memory commands."""

import unittest
from io import StringIO

from uvm.assembler import parse_source
from uvm.interpreter import VirtualMachine
from uvm.machine_code import MachineCodeError, encode_instruction


def run_program(source: str) -> VirtualMachine:
    """Assemble inline CSV and run it using the actual machine code."""
    instructions = parse_source(StringIO(source))
    program = b"".join(map(encode_instruction, instructions))
    machine = VirtualMachine(program)
    machine.run()
    return machine


class InterpreterTests(unittest.TestCase):
    """Exercise instruction fetches and sparse memory operations."""

    def test_shared_memory(self):
        """Read a code byte and change an upcoming instruction."""
        machine = run_program(
            "LOAD,16,0\nLOAD,59,1\nWRITE,0,1,0\n"
            "READ,2,0\nLOAD,1,3\nLOAD,0,4\n"
        )
        self.assertEqual(machine.registers[2], 0x83)
        self.assertEqual(machine.memory[16], 59)
        self.assertEqual(machine.registers[4], 7)
        self.assertEqual(machine.pc, machine.program_size)

    def test_high_address(self):
        """Read and write near the upper bounds of encoded fields."""
        machine = run_program(
            "READ,2,67108863\nLOAD,4095,1\nLOAD,78,3\n"
            "WRITE,1,3,16383\nREAD,4,20478\n"
        )
        self.assertEqual(machine.registers[2], 0)
        self.assertEqual(machine.registers[4], 78)

    def test_bad_program(self):
        """Show the address when a machine instruction is invalid."""
        cases = {
            b"\x00": "address 0: invalid opcode 0",
            b"\x04\x00": "address 0: truncated instruction",
            b"\x03\x00\x00\x07": "address 3: truncated instruction",
        }
        for program, message in cases.items():
            with self.subTest(program=program):
                with self.assertRaises(MachineCodeError) as raised:
                    VirtualMachine(program).run()
                self.assertEqual(str(raised.exception), message)

    def test_non_byte_instruction(self):
        """Reject a code cell overwritten with a wide data value."""
        source = "LOAD,9,0\nLOAD,300,1\nWRITE,0,1,1\nLOAD,0,2\n"
        with self.assertRaisesRegex(
            MachineCodeError, "address 9: instruction contains a non-byte"
        ):
            run_program(source)
