#!/usr/bin/env python3
"""news-image-20261129 entry program (Python 3.13, standard library only).

The poster is the entry.png beside this file. The program copies it to
/output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png outside the grader).
No network, no third-party packages, deterministic: the same bytes every run.
"""
import os
import shutil
import struct
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "entry.png")
OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
DST = os.path.join(OUT_DIR, "entry.png")
MAX_BYTES = 1048576
MAX_W = 1024
MAX_H = 1024


def png_size(path):
    with open(path, "rb") as fh:
        head = fh.read(33)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    w, h = struct.unpack(">II", head[16:24])
    return w, h


def main():
    size = png_size(SRC)
    nbytes = os.path.getsize(SRC)
    problems = []
    if size is None:
        problems.append("entry.png is not a PNG")
    else:
        if size[0] > MAX_W or size[1] > MAX_H:
            problems.append(
                "entry.png is %dx%d pixels (max %dx%d)"
                % (size[0], size[1], MAX_W, MAX_H)
            )
    if nbytes > MAX_BYTES:
        problems.append("entry.png is %d bytes (max %d)" % (nbytes, MAX_BYTES))
    os.makedirs(OUT_DIR, exist_ok=True)
    shutil.copyfile(SRC, DST)
    if problems:
        for p in problems:
            print("main.py: gate would refuse entry.png: " + p, file=sys.stderr)
    else:
        print(
            "main.py: copied entry.png (%d bytes, %dx%d pixels) to %s"
            % (nbytes, size[0], size[1], DST)
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
