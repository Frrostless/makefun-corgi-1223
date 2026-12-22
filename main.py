#!/usr/bin/env python3
"""One square image: a corgi astronaut slurping ramen in zero gravity.

The picture ships beside this file as corgi.png. When the program
runs, it copies that PNG unchanged to entry.png inside the folder
named by MAKEFUN_OUTPUT_DIR (falling back to /output), and that
copy is the single image the judges compare.

The moment has to read at a glance: a cheerful corgi in a tiny
astronaut spacesuit floating beside a window overlooking Earth,
wrestling instant ramen noodles and chopsticks while weightless.
"""

import os
import sys
from pathlib import Path

# Which entered version of the artwork this commit carries.
ARTWORK_VERSION = "v1 noodle ring around the corgi"

# Every PNG file begins with this fixed eight-byte signature.
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

# The artwork sits next to this script in the repository.
SOURCE = Path(__file__).resolve().parent / "corgi.png"


def load_artwork() -> bytes:
    """Read corgi.png and check that it really is a PNG image."""
    if not SOURCE.is_file():
        raise FileNotFoundError(f"artwork missing: {SOURCE}")
    data = SOURCE.read_bytes()
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("corgi.png does not start with a PNG signature")
    if len(data) < 1024:
        raise ValueError("corgi.png is suspiciously small for an entry")
    # The gate asks for exactly 1024x1024; the PNG IHDR chunk stores
    # width and height as big-endian integers at bytes 16..24.
    width = int.from_bytes(data[16:20], "big")
    height = int.from_bytes(data[20:24], "big")
    if (width, height) != (1024, 1024):
        raise ValueError(f"corgi.png must be 1024x1024, got {width}x{height}")
    if len(data) > 1048576:
        raise ValueError(f"corgi.png must be at most 1 MiB, got {len(data)}")
    return data


def destination() -> Path:
    """Return the entry.png path, creating its folder if needed."""
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "entry.png"


def main() -> int:
    """Copy the verified artwork to entry.png and report it."""
    data = load_artwork()
    target = destination()
    target.write_bytes(data)
    written = target.stat().st_size
    if written != len(data):
        raise IOError(f"short write: {written} of {len(data)} bytes")
    print(f"wrote entry.png ({ARTWORK_VERSION}, {written} bytes)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
