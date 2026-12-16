#!/usr/bin/env python3
"""Sofa Fluff Denial — make.fun program/v1 entry.

Writes the entry image to /output/entry.png. The artwork ships in this
repository as sofa_fluff_denial.jpg (1024x1024 JPEG, under the 1 MiB gate;
the gate accepts a whole PNG or JPEG at that path). The copy is byte-for-byte,
so repeated runs produce identical output.

Before copying, the program verifies the shipped artwork against the gate's
own terms — JPEG dimensions of exactly 1024x1024, at most 1 MiB, and a pinned
SHA-256 — and refuses to write anything if the file in the repository is not
the inspected artwork.
"""

import hashlib
import sys
from pathlib import Path

EXPECTED_SHA256 = "6c2e944831c1595613b42df5ff9c93bc6b31a9f598826a0593b1a27cec54fad8"
MAX_BYTES = 1_048_576
EXPECTED_SIZE = (1024, 1024)


def jpeg_dimensions(data: bytes) -> tuple[int, int]:
    """Read (width, height) from a JPEG's start-of-frame segment."""
    if len(data) < 4 or data[0] != 0xFF or data[1] != 0xD8:
        raise ValueError("artwork is not a JPEG (missing SOI marker)")
    pos = 2
    while pos + 4 <= len(data):
        if data[pos] != 0xFF:
            raise ValueError(f"malformed JPEG marker at offset {pos}")
        marker = data[pos + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0 / SOF1 / SOF2
            height = int.from_bytes(data[pos + 5 : pos + 7], "big")
            width = int.from_bytes(data[pos + 7 : pos + 9], "big")
            return width, height
        if marker == 0xD9 or marker == 0xDA:  # EOI / SOS: no frame header found
            break
        segment_length = int.from_bytes(data[pos + 2 : pos + 4], "big")
        pos += 2 + segment_length
    raise ValueError("no JPEG start-of-frame segment found")


def verify(data: bytes) -> None:
    if len(data) > MAX_BYTES:
        raise ValueError(f"artwork is {len(data)} bytes, over the {MAX_BYTES} cap")
    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        raise ValueError(f"artwork sha256 {digest} is not the pinned artwork")
    size = jpeg_dimensions(data)
    if size != EXPECTED_SIZE:
        raise ValueError(f"artwork is {size[0]}x{size[1]}, expected 1024x1024")


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "sofa_fluff_denial.jpg"
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/output/entry.png")
    data = source.read_bytes()
    verify(data)
    target.parent.mkdir(parents=True, exist_ok=True)
    # Write beside the target, then rename over it: a run interrupted
    # mid-copy never leaves a partial entry.png for the gate to read.
    staging = target.with_name(target.name + ".part")
    staging.write_bytes(data)
    staging.replace(target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
