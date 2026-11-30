#!/usr/bin/env python3
"""main.py — entrypoint for the 29 November 2026 front page (v16).

The entry is a finished image held in this repository as entry.png.
All this program does is copy it to the output directory the grader
names (MAKEFUN_OUTPUT_DIR, default /output/entry.png), so the run is
a plain stdlib-only copy: no network, no third-party packages, no
drawing at grade time. The drawing itself happened at build time in
render_v16.py (workspace only, PIL), whose output is the committed
entry.png this file copies.
"""

import hashlib
import os
import shutil
import sys


def _digest(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, "entry.png")
    if not os.path.isfile(src):
        print("main.py: entry.png not found next to %s" % __file__,
              file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, "entry.png")
    shutil.copyfile(src, dst)
    if _digest(src) != _digest(dst):
        print("main.py: copy mismatch for entry.png", file=sys.stderr)
        return 1
    print("main.py: wrote %s (%d bytes)"
          % (dst, os.path.getsize(dst)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
