"""Execute a program in a machine with shared code and data memory."""

from .isa import LAYOUTS, REGISTER_COUNT, Instruction, Opcode
from .machine_code import MachineCodeError, decode_instruction


class VirtualMachine:
    """Hold the registers, shared memory and program counter."""

    def __init__(self, program: bytes):
        """Load code at address zero and clear the registers."""
        self.memory = dict(enumerate(program))
        self.registers = [0] * REGISTER_COUNT
        self.pc = 0
        self.program_size = len(program)

    def run(self) -> None:
        """Fetch and execute instructions until the program ends."""
        while self.pc < self.program_size:
            try:
                instruction = decode_instruction(
                    self.memory, self.pc, self.program_size
                )
                self.execute(instruction)
            except MachineCodeError as error:
                raise MachineCodeError(
                    f"address {self.pc}: {error}"
                ) from None
            self.pc += LAYOUTS[instruction.opcode].size

    def execute(self, instruction: Instruction) -> None:
        """Apply one decoded instruction to registers and memory."""
        operands = instruction.operands
        if instruction.opcode is Opcode.LOAD:
            value, destination = operands
            self.registers[destination] = value
        elif instruction.opcode is Opcode.READ:
            destination, address = operands
            self.registers[destination] = self.memory.get(address, 0)
        elif instruction.opcode is Opcode.WRITE:
            base, source, offset = operands
            self.memory[self.registers[base] + offset] = (
                self.registers[source]
            )
        elif instruction.opcode is Opcode.MUL:
            multiplier, pointer = operands
            address = self.registers[pointer]
            value = self.memory.get(address, 0)
            self.memory[address] = value * self.registers[multiplier]
