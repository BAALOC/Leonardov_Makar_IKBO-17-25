"""Verify the documented command-line workflow and its XML output."""

import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

PROJECT = Path(__file__).resolve().parents[1]
EXAMPLES = PROJECT / "examples"


def invoke(*arguments) -> subprocess.CompletedProcess:
    """Run the same launcher used for the documented examples."""
    return subprocess.run(
        [PROJECT / "run.sh", *arguments],
        capture_output=True,
        text=True,
        check=False,
    )


class CliTests(unittest.TestCase):
    """Check application output and errors through the launcher."""

    def test_reference_binary(self):
        """Check the test-mode output and the resulting binary file."""
        with TemporaryDirectory() as directory:
            binary = Path(directory) / "sample.bin"
            result = invoke(
                "assemble", EXAMPLES / "specification.csv", binary, "--test"
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(
                result.stdout.splitlines(),
                [
                    "Assembled instructions: 4",
                    "0xDB, 0x8F, 0x00",
                    "0x14, 0x70, 0x00, 0x00",
                    "0x8F, 0xD7, 0x05",
                    "0x4E, 0x01",
                ],
            )
            self.assertEqual(
                binary.read_bytes(),
                bytes.fromhex("DB8F00 14700000 8FD705 4E01"),
            )

    def execute_example(
        self, name: str, start: int, end: int
    ) -> ElementTree.Element:
        """Run an example through the CLI and parse its XML dump."""
        with TemporaryDirectory() as directory:
            binary = Path(directory) / f"{name}.bin"
            dump = Path(directory) / f"{name}.xml"
            source = EXAMPLES / f"{name}.csv"
            assembled = invoke("assemble", source, binary)
            self.assertEqual(assembled.returncode, 0, assembled.stderr)
            result = invoke("interpret", binary, dump, str(start), str(end))
            self.assertEqual(result.returncode, 0, result.stderr)
            return ElementTree.parse(dump).getroot()

    def test_copy_array(self):
        """Verify the source and copied arrays in the XML dump."""
        memory = self.execute_example("copy", 256, 275)
        self.assertEqual(memory.tag, "memory")
        self.assertEqual(memory.attrib, {"start": "256", "end": "275"})
        self.assertEqual(
            [cell.attrib["address"] for cell in memory.findall("cell")],
            list(map(str, range(256, 276))),
        )
        values = ["7", "203", "0", "4095"]
        expected = values + ["0"] * 12 + values
        self.assertEqual([cell.text for cell in memory], expected)

    def test_multiply_in_memory(self):
        """Write the full product to the original cell."""
        memory = self.execute_example("multiply", 256, 257)
        self.assertEqual([cell.text for cell in memory], ["2100735", "17"])

    def test_scale_vectors_in_place(self):
        """Check all nine products at their original addresses."""
        examples = {
            "vector_sequential": (1, 2, 3, 4, 5, 6, 7, 8, 9),
            "vector_with_zeros": (0, 12, 0, 45, 128, 255, 256, 512, 1024),
            "vector_wide": (4095, 4094, 2048, 1023, 99, 3, 7, 224, 1),
        }
        for name, vector in examples.items():
            with self.subTest(example=name):
                memory = self.execute_example(name, 255, 265)
                actual = {
                    int(cell.attrib["address"]): int(cell.text)
                    for cell in memory
                }
                expected = {
                    address: value * 224
                    for address, value in enumerate(vector, start=256)
                }
                self.assertEqual(actual, {255: 0, **expected, 265: 0})

    def test_invalid_source(self):
        """Report invalid CSV before modifying the output binary."""
        with TemporaryDirectory() as directory:
            source = Path(directory) / "bad.csv"
            binary = Path(directory) / "existing.bin"
            source.write_text("LOAD,0,0\nNOP\n", encoding="utf-8")
            binary.write_bytes(b"existing")
            result = invoke("assemble", source, binary)
            self.assertEqual(result.returncode, 1)
            self.assertIn(
                "bad.csv: line 2: unknown instruction", result.stderr
            )
            self.assertEqual(binary.read_bytes(), b"existing")

    def test_invalid_range(self):
        """Reject an invalid range before reading the binary."""
        for start, end in [("10", "9"), ("-1", "9")]:
            with self.subTest(start=start, end=end):
                result = invoke(
                    "interpret", "input.bin", "out.xml", start, end
                )
                self.assertEqual(result.returncode, 2)
                self.assertIn("0 <= start <= end", result.stderr)

    def test_invalid_binary(self):
        """Preserve the output file when an opcode is invalid."""
        with TemporaryDirectory() as directory:
            binary = Path(directory) / "bad.bin"
            dump = Path(directory) / "existing.xml"
            binary.write_bytes(b"\x00")
            dump.write_text("existing", encoding="utf-8")
            result = invoke("interpret", binary, dump, "0", "9")
            self.assertEqual(result.returncode, 1)
            self.assertIn("address 0: invalid opcode 0", result.stderr)
            self.assertEqual(dump.read_text(encoding="utf-8"), "existing")
