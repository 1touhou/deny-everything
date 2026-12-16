#!/usr/bin/env python3
"""Write the committed entry image to /output/entry.png.

Standard library only. The image beside this file is validated as a
1024x1024 PNG under 1 MiB before it is copied, and the written bytes
are verified against the source afterwards.
"""

import hashlib
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
EXPECTED_SIZE = (1024, 1024)


def validate_png(data: bytes) -> None:
    if len(data) >= MAX_BYTES:
        raise ValueError(f"entry.png is {len(data)} bytes, must be under {MAX_BYTES}")
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("entry.png does not start with the PNG signature")
    # The first chunk after the signature must be IHDR; its payload
    # begins with width and height as big-endian 32-bit integers.
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("entry.png is missing its IHDR chunk")
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise ValueError(f"entry.png is {width}x{height}, expected 1024x1024")


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    data = source.read_bytes()
    validate_png(data)

    destination = Path("/output/entry.png")
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(data)

    written = destination.read_bytes()
    if hashlib.sha256(written).digest() != hashlib.sha256(data).digest():
        raise ValueError("written /output/entry.png does not match the source")
    print(f"wrote {destination} ({len(data)} bytes, 1024x1024)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
