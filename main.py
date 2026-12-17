#!/usr/bin/env python3
"""Write the robot-bake entry picture to entry.png.

The picture ships next to this program as entry.jpg (1024x1024 JPEG,
under the 1 MiB gate cap). This program validates those bytes and
copies them to <output>/entry.png, which the gate accepts as PNG or
JPEG bytes. Standard library only.
"""

import sys
from pathlib import Path

MAX_BYTES = 1048576  # 1 MiB


def jpeg_dimensions(data):
    """Read (width, height) from the JPEG start-of-frame segment."""
    i = 2  # skip the FFD8 start marker
    while i + 4 <= len(data):
        if data[i] != 0xFF:
            break
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0, SOF1, SOF2
            height = int.from_bytes(data[i + 5 : i + 7], "big")
            width = int.from_bytes(data[i + 7 : i + 9], "big")
            return width, height
        length = int.from_bytes(data[i + 2 : i + 4], "big")
        i += 2 + length
    raise SystemExit("entry.jpg has no JPEG start-of-frame segment")


def main(argv):
    here = Path(__file__).resolve().parent
    source = here / "entry.jpg"
    out_dir = Path(argv[1]) if len(argv) > 1 else Path("/output")

    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.jpg is {len(data)} bytes, over the 1 MiB cap")
    if not data.startswith(b"\xff\xd8"):
        raise SystemExit("entry.jpg does not start with the JPEG marker FFD8")
    if not data.endswith(b"\xff\xd9"):
        raise SystemExit("entry.jpg does not end with the JPEG marker FFD9")
    width, height = jpeg_dimensions(data)
    if (width, height) != (1024, 1024):
        raise SystemExit(f"entry.jpg is {width}x{height}, expected 1024x1024")

    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.png"
    target.write_bytes(data)
    print(f"wrote {target} ({len(data)} bytes)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
