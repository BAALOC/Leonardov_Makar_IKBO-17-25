"""Write an inclusive address range from memory as XML."""

from collections.abc import Mapping
from pathlib import Path


def write_dump(
    output: Path, memory: Mapping[int, int], start: int, end: int
) -> None:
    """Stream ordered address-value cells to a UTF-8 XML document."""
    with output.open("w", encoding="utf-8", newline="\n") as stream:
        stream.write('<?xml version="1.0" encoding="utf-8"?>\n')
        stream.write(f'<memory start="{start}" end="{end}">\n')
        for address in range(start, end + 1):
            value = memory.get(address, 0)
            stream.write(f'  <cell address="{address}">{value}</cell>\n')
        stream.write("</memory>\n")
