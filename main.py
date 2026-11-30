#!/usr/bin/env python3
"""main.py — entrypoint for the 11-29 news-image v14 entry.

Stdlib only. The repository holds the finished poster as entry.png
(a 1024x1024 PNG, one page summing up Sunday 29 November 2026);
this program copies it to the output directory the harness provides.
It reads nothing from the network and writes nothing else.
"""
import os
import shutil
import sys


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(outdir, exist_ok=True)
    dst = os.path.join(outdir, "entry.png")
    shutil.copyfile(src, dst)
    with open(dst, "rb") as fh:
        magic = fh.read(8)
    if magic != b"\x89PNG\r\n\x1a\n":
        sys.exit("output is not a PNG: %r" % magic)
    print("wrote %s (%d bytes)" % (dst, os.path.getsize(dst)))


if __name__ == "__main__":
    main()
