#!/usr/bin/env python3
"""Entry point for news-image-20261129.

Standard library only. Finds entry.png next to this script, validates it,
and copies it to $MAKEFUN_OUTPUT_DIR/entry.png (default /output).
"""
import hashlib
import os
import shutil
import struct
import sys

MAX_BYTES = 1048576
MAX_DIM = 1024


def fail(msg):
    print("error: %s" % msg, file=sys.stderr)
    return 1


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        return fail("entry.png not found next to main.py")
    size = os.path.getsize(src)
    if size > MAX_BYTES:
        return fail("entry.png is %d bytes, over the 1 MiB limit" % size)
    with open(src, "rb") as fh:
        data = fh.read()
    if len(data) < 33 or data[:8] != b"\x89PNG\r\n\x1a\n":
        return fail("entry.png does not start with the PNG magic bytes")
    # First chunk must be IHDR: 4-byte length, 4-byte type, 13-byte payload.
    length = struct.unpack(">I", data[8:12])[0]
    ctype = data[12:16]
    if ctype != b"IHDR" or length != 13:
        return fail("entry.png has no IHDR chunk first")
    width, height = struct.unpack(">II", data[16:24])
    if width > MAX_DIM or height > MAX_DIM:
        return fail("entry.png is %dx%d, over the 1024x1024 limit"
                    % (width, height))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except OSError as exc:
        return fail("cannot create output dir %s: %s" % (out_dir, exc))
    dst = os.path.join(out_dir, "entry.png")
    try:
        shutil.copyfile(src, dst)
    except OSError as exc:
        return fail("cannot copy entry.png to %s: %s" % (dst, exc))
    sha = hashlib.sha256(data).hexdigest()
    print("poster ok: %dx%d, %d bytes, sha256 %s" % (width, height, size, sha))
    return 0


if __name__ == "__main__":
    sys.exit(main())
