#!/usr/bin/env python3
"""Check every text element fits its allotted box before rendering."""
import json
import sys

sys.path.insert(0, "/home/hatch/workspace/makefun/news-image-20261129")
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

import render as R  # noqa: E402

data = json.load(open("/home/hatch/workspace/makefun/news-image-20261129/stories.json"))
img = Image.new("RGB", (1024, 1024))
d = ImageDraw.Draw(img)
bad = []


def check(label, text, fnt, max_w, max_lines):
    lines = R.wrap(d, text, fnt, max_w)
    if len(lines) > max_lines:
        bad.append("%s: %d lines > %d max: %r -> %s" % (label, len(lines), max_lines, text, lines))
    for ln in lines:
        w = d.textlength(ln, font=fnt)
        if w > max_w:
            bad.append("%s: line too wide (%d > %d): %r" % (label, w, max_w, ln))


# hero: text width 386
check("hero headline", data["mains"][0]["headline"], R.F_SERIF_B(24), 386, 2)
check("hero deck", data["mains"][0]["deck"], R.F_R(13), 386, 2)
# mains 2/3: text width ~313
for i, m in enumerate(data["mains"][1:], 2):
    check("main%d headline" % i, m["headline"], R.F_SERIF_B(18), 313, 2)
    check("main%d deck" % i, m["deck"], R.F_R(11), 313, 2)
# mids: text width 172
for i, m in enumerate(data["mids"], 4):
    check("mid%d headline" % i, m["headline"], R.F_B(13.5), 172, 2)
    check("mid%d deck" % i, m["deck"], R.F_R(10), 172, 2)
    check("mid%d place" % i, m["place"], R.F_B(10), 172, 1)
# also: text width 306, one line
for i, a in enumerate(data["also"], 14):
    check("also%d" % i, a, R.F_R(11), 306, 1)
# numbers labels
for n in data["numbers"]:
    check("number label", n["label"], R.F_R(10.5), 218, 2)

if bad:
    print("TEXT FIT FAILURES (%d):" % len(bad))
    for b in bad:
        print(" -", b)
    sys.exit(1)
print("TEXT FIT OK: all %d mains/mids/also elements fit" %
      (3 + 10 + len(data["also"])))
