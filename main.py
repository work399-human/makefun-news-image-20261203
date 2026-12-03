#!/usr/bin/env python3
"""news-image-20261203 entry (Python 3, standard library only).

The entry is the entry.png shipped beside this file, composed by
draw.py from artwork generated fresh for this round. This program
validates it against the competition's image limits and copies it to
the output directory, so both grader runs produce identical bytes.

Outside the grader's container, MAKEFUN_OUTPUT_DIR stands in for
/output:

    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""
import os
import shutil
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def read_png_size(path):
    """(width, height) from a PNG's IHDR chunk, or None if not a PNG."""
    with open(path, "rb") as fh:
        head = fh.read(24)
    if len(head) < 24:
        return None
    if head[:8] != b"\x89PNG\r\n\x1a\n" or head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def check(src):
    """Return a list of limit violations for the entry image."""
    problems = []
    if src.stat().st_size > MAX_BYTES:
        problems.append(
            f"entry.png is {src.stat().st_size} bytes (max {MAX_BYTES})")
    size = read_png_size(src)
    if size is None:
        problems.append("entry.png is not a PNG whose size can be read")
    elif size[0] > MAX_WIDTH or size[1] > MAX_HEIGHT:
        problems.append(
            f"entry.png is {size[0]}x{size[1]} "
            f"(max {MAX_WIDTH}x{MAX_HEIGHT})")
    return problems


def main():
    src = HERE / "entry.png"
    for problem in check(src):
        print(f"main.py: {problem}", file=sys.stderr)
    OUT.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, OUT / "entry.png")
    print(f"main.py: wrote {OUT / 'entry.png'} "
          f"({src.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
