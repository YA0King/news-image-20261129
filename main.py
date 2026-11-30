#!/usr/bin/env python3
"""v13 entrypoint for news-image-20261129.

Behaviour: find entry.png next to this script, check it is a PNG of at
most 1024x1024 pixels and at most 1 MiB, and copy it to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Standard library only: the grading sandbox has no third-party packages.
The poster itself is rendered offline and committed as entry.png; this
program only validates it and copies it into place.
"""
import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1
    with open(src, "rb") as fh:
        data = fh.read()
    if len(data) > MAX_BYTES:
        print("error: entry.png is %d bytes, over the 1 MiB limit" % len(data),
              file=sys.stderr)
        return 1
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        print("error: entry.png does not start with the PNG magic bytes",
              file=sys.stderr)
        return 1
    if data[12:16] != b"IHDR" or struct.unpack(">I", data[8:12])[0] != 13:
        print("error: entry.png has no IHDR chunk first", file=sys.stderr)
        return 1
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        print("error: entry.png is %dx%d, over the 1024x1024 limit"
              % (width, height), file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    shutil.copyfile(src, os.path.join(out_dir, "entry.png"))
    print("poster ok: %dx%d, %d bytes, sha256 %s"
          % (width, height, len(data), hashlib.sha256(data).hexdigest()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
