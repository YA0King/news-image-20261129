#!/usr/bin/env python3
"""main_v17fix.py — entrypoint for the 29 November 2026 front page (v17fix).

The poster is a finished image, committed next to this file as
entry.png. This program only copies that file into the directory the
grader names, then proves the copy is byte-identical by SHA-256.
Nothing is drawn here and nothing is fetched: the run is pure
standard library, no network, no third-party packages, no writes
outside the output directory. All drawing happened at build time in
render_v17.py (workspace only, needs PIL); its output is the entry.png
this file carries.

v17fix restores the numbered map pins v17 dropped: the map is back
to a 512x172 bottom-left band with one numbered pin per pictured
story ("PINS = PICTURE NUMBERS"), the ALSO list reflows to two
columns right of the map, and the legend is one row under the map.
No story, fact, headline, illustration or statistic changed.
"""
import hashlib
import os
import shutil
import sys

EXPECTED_SHA256 = "be58895bd4bf6de72e48802657667784ba9ed12b07c165ab80d6b33b2106c576"
FILENAME = "entry.png"


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as fh:
        while True:
            chunk = fh.read(1 << 20)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    src = os.path.join(here, FILENAME)
    if not os.path.isfile(src):
        print("main.py: %s not found next to %s" % (FILENAME, __file__),
              file=sys.stderr)
        return 1
    if _sha256(src) != EXPECTED_SHA256:
        print("main.py: committed %s does not match its pinned SHA-256"
              % FILENAME, file=sys.stderr)
        return 1
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dst = os.path.join(out_dir, FILENAME)
    shutil.copyfile(src, dst)
    if _sha256(dst) != EXPECTED_SHA256:
        print("main.py: copied %s failed its SHA-256 check" % FILENAME,
              file=sys.stderr)
        return 1
    print("main.py: wrote %s (sha256 %s)" % (dst, EXPECTED_SHA256))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
