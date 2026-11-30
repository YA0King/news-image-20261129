#!/usr/bin/env python3
"""news-image-20261129 entry point (standard library only).

The scoring machine runs this file with no third-party packages, so
everything here uses the stdlib. It checks the poster produced by the
build step and copies it to the grading output directory:

  * entry.png must live next to this file
  * it must be a real PNG (magic bytes + IHDR chunk)
  * it must be at most 1024 x 1024 pixels
  * it must be at most 1 MiB on disk

On success it prints the byte size and SHA-256 and exits 0. Any
failed check prints the reason to stderr and exits 1.
"""
import hashlib
import os
import shutil
import struct
import sys

MAX_SIDE = 1024
MAX_BYTES = 1024 * 1024
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def fail(message):
    print("error: %s" % message, file=sys.stderr)
    return 1


def png_dimensions(path):
    """Return (width, height) from the IHDR chunk, or None if invalid."""
    with open(path, "rb") as handle:
        head = handle.read(33)
    if len(head) < 33 or head[:8] != PNG_MAGIC:
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    if not os.path.isfile(source):
        return fail("entry.png not found next to main.py")

    size = os.path.getsize(source)
    if size > MAX_BYTES:
        return fail("entry.png is %d bytes, over the 1 MiB limit" % size)

    dims = png_dimensions(source)
    if dims is None:
        return fail("entry.png is not a valid PNG")
    width, height = dims
    if width > MAX_SIDE or height > MAX_SIDE:
        return fail("poster is %dx%d, over the 1024x1024 limit"
                    % (width, height))

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.png")
    shutil.copyfile(source, target)

    digest = hashlib.sha256(open(target, "rb").read()).hexdigest()
    print("poster ok: %dx%d, %d bytes, sha256 %s"
          % (width, height, size, digest))
    return 0


if __name__ == "__main__":
    sys.exit(main())
