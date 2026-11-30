#!/usr/bin/env python3
"""Entry point for the 29 November 2026 one-page news poster.

The poster image (entry.png) lives next to this script. This program
checks that the image is a real PNG inside the competition limits and
copies it to the output directory, so the grader can pick it up.

Rules it follows:
- Python standard library only, no network access, no third-party code.
- The output directory comes from MAKEFUN_OUTPUT_DIR, default /output.
- Copying is a plain byte copy, so running it twice gives identical bytes.
"""

import os
import shutil
import struct
import sys

PNG_MAGIC = b"\x89PNG\r\n\x1a\n"
LIMIT_SIDE = 1024
LIMIT_BYTES = 1 << 20


def poster_file():
    """Absolute path of the entry.png sitting beside this script."""
    folder = os.path.dirname(os.path.realpath(__file__))
    return os.path.join(folder, "entry.png")


def png_dimensions(path):
    """Return (width, height) of a PNG, or None if the file is not one."""
    with open(path, "rb") as stream:
        head = stream.read(33)
    if len(head) < 24 or head[:8] != PNG_MAGIC:
        return None
    if head[12:16] != b"IHDR":
        return None
    return struct.unpack(">II", head[16:24])


def entry():
    source = poster_file()
    faults = []

    size = png_dimensions(source)
    if size is None:
        faults.append("entry.png is not a valid PNG image")
        width, height = 0, 0
    else:
        width, height = size
        if width > LIMIT_SIDE or height > LIMIT_SIDE:
            faults.append(
                "entry.png is %d x %d px, larger than the %d x %d limit"
                % (width, height, LIMIT_SIDE, LIMIT_SIDE)
            )

    nbytes = os.path.getsize(source)
    if nbytes > LIMIT_BYTES:
        faults.append(
            "entry.png is %d bytes, larger than the %d byte limit"
            % (nbytes, LIMIT_BYTES)
        )

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)

    if faults:
        for fault in faults:
            print("entry rejected: " + fault, file=sys.stderr)
    else:
        print(
            "entry ready: %d bytes, %d x %d px, copied to %s"
            % (nbytes, width, height, target)
        )
    return 0


if __name__ == "__main__":
    sys.exit(entry())
