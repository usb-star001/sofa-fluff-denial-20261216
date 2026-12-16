#!/usr/bin/env python3
"""Sofa Fluff Denial — make.fun program/v1 entry.

Writes the entry image to /output/entry.png. The artwork ships in this
repository as sofa_fluff_denial.jpg (1024x1024 JPEG, under the 1 MiB gate;
the gate accepts a whole PNG or JPEG at that path). The copy is byte-for-byte,
so repeated runs produce identical output.
"""

import shutil
import sys
from pathlib import Path


def main() -> int:
    here = Path(__file__).resolve().parent
    source = here / "sofa_fluff_denial.jpg"
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("/output/entry.png")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
