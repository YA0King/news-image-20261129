#!/usr/bin/env python3
"""render_v17fix.py — v17 fix: restore numbered map pins.

v17 (dev score pending) shrank the map to a 200x100 corner box with
colour dots only. The user stopped the submission: the map lost its
numbered pins, so a reader can no longer tell which story is where.
v16's map was a 641x172 band with a numbered pin per pictured story
("PINS = PICTURE NUMBERS") and the user wants that back, with the
numbers dark and readable on the light map.

Fix (bottom section only; everything above y=728 is v17 untouched):
- Map back to a bottom-left band, 512x172, with a numbered pin
  (dark region colour, white bold number, white ring) per pictured
  story, "PINS = PICTURE NUMBERS" top-right inside the map.
- Four pins would collide and are nudged off their true spot with a
  thin leader line: #5 (same spot as #4 Taipei), #8 (9px from #3
  Kyiv), #10 (same spot as #9 Athens), #15 (14px from #2 Hormuz).
- ALSO reflows to two columns right of the map (29 items, 10pt,
  15 + 14 rows); legend becomes one 8pt row under the map; DATE
  CHECK + footer shift up a few px. No story, fact, headline,
  illustration or stat is changed; data is still stories_v17.json.
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

BUILD = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(os.path.dirname(BUILD), "news-image-20261129")
OUT = os.path.join(BUILD, "entry_v17fix.png")
FIT_LOG = []

W, H = 1024, 1024
CREAM = (247, 241, 222)
INK = (26, 26, 26)
RED = (178, 32, 38)
NAVY = (22, 32, 58)
GREEN = (22, 100, 42)
AMBER = (178, 108, 22)
BROWN = (150, 90, 40)
OCEAN = (192, 222, 238)
LAND = (228, 208, 145)
GREY = (88, 88, 82)
SKY = (178, 214, 235)
SKYCREAM = (242, 227, 184)
GOLD = (232, 184, 74)
ORANGE = (232, 114, 28)
PURPLE = (122, 90, 168)
LILAC = (201, 168, 216)
SLATE = (58, 74, 106)

REGION_COLORS = {
    "WESTERN EUROPE": (24, 46, 128),
    "EASTERN EUROPE": (90, 60, 160),
    "MIDDLE EAST": (148, 38, 28),
    "EAST ASIA": (92, 40, 116),
    "SOUTH ASIA": (180, 90, 20),
    "SOUTHEAST ASIA": (20, 120, 110),
    "AFRICA": (128, 66, 14),
    "NORTH AMERICA": (22, 112, 60),
    "SOUTH AMERICA": (200, 120, 30),
    "OCEANIA": (12, 102, 84),
}


def find_font(*names):
    for n in names:
        p = os.path.join("/usr/share/fonts/truetype", n)
        if os.path.exists(p):
            return p
    raise FileNotFoundError("no font among %s" % (names,))


SERIF_B = find_font("dejavu/DejaVuSerif-Bold.ttf")
SERIF_I = find_font("liberation/LiberationSerif-Italic.ttf")
LIB_B = find_font("liberation/LiberationSerif-Bold.ttf")
LIB = find_font("liberation/LiberationSerif-Regular.ttf")
SANS = find_font("dejavu/DejaVuSans.ttf")
SANS_B = find_font("dejavu/DejaVuSans-Bold.ttf")


def F(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, font, width):
    words = text.split()
    lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, font, fill, leading):
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


def fit_headline(draw, text, sizes, width, max_lines, label):
    """Try sizes big->small; log if it still overflows."""
    for sz in sizes:
        f = F(LIB_B, sz)
        ln = wrap(draw, text, f, width)
        if len(ln) <= max_lines:
            return ln, f
    f = F(LIB_B, sizes[-1])
    ln = wrap(draw, text, f, width)
    FIT_LOG.append("OVERFLOW %s: %d lines (max %d): %r" % (label, len(ln), max_lines, text))
    return ln, f


def tag(dr, x, y, text):
    """Red pill, top-right anchored: caller passes right edge x."""
    f = F(SANS_B, 11)
    w = int(dr.textlength(text, font=f)) + 12
    dr.rounded_rectangle([x - w, y, x, y + 17], radius=4, fill=RED)
    dr.text((x - w + 6, y + 3), text, font=f, fill=(255, 255, 255))
    return w


def badge(dr, x_right, y, text):
    f = F(SANS_B, 10)
    w = int(dr.textlength(text, font=f)) + 12
    fill = GREEN if text == "CONFIRMED" else AMBER
    dr.rounded_rectangle([x_right - w, y, x_right, y + 16], radius=8, fill=fill)
    dr.text((x_right - w + 6, y + 3), text, font=f, fill=(255, 255, 255))
    return w


def pin_circle(dr, cx, cy, num, color, r=10):
    dr.ellipse([cx - r - 2, cy - r - 2, cx + r + 2, cy + r + 2], fill=(255, 255, 255))
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)
    f = F(SANS_B, 12 if num < 10 else 10)
    tw = dr.textlength(str(num), font=f)
    dr.text((cx - tw / 2, cy - 7), str(num), font=f, fill=(255, 255, 255))


def pin_dot(dr, cx, cy, color, r=4):
    dr.ellipse([cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1], fill=(255, 255, 255))
    dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color)


# ---------------------------------------------------------------- scenes
# All 15 scenes are AI illustrations pasted cover-fit into their slots.
# fx/fy = fraction of the excess crop taken from the left/top
# (0 = left/top-biased, 0.5 = centre, 1 = right/bottom-biased).
# Windows were fixed by viewing each source image:
#  H1 spain: ballot box far left -> left bias (keeps box + queue).
#  H2 hormuz: window x 400-2283/2736 keeps BOTH tankers + black smoke.
#  H3 kyiv: window x 555-2438/2736 keeps domes + parliament; dove moved
#  left of the top-right tag (tag spans slot x 86-190; dove would sit
#  behind it at fx=0.35 — verified by 4x zoom, only a wingtip showed).
#  #4 taiwan: steam tops touch y=0 -> top bias. #5 taipei_kmt: ballot
#  box sits on the bottom edge -> bottom bias. #9 athens_flood:
#  submerged car + sandbags sit on the bottom edge -> bottom bias.
#  #11 swiss: ballot box sits on the bottom edge -> bottom bias.
#  #12 blackfriday (2.37:1): courier feet + van wheels at bottom ->
#  bottom bias. #13 cygnus: rocket nose near y=0 -> top bias.
#  Others: centre.

V3 = os.path.join(REPO, "assets_v3")
FIX = os.path.join(BUILD, "assets_v14fix")
V16 = os.path.join(BUILD, "assets_v16")
V17 = os.path.join(BUILD, "assets_v17")

HERO_IMGS = [
    (os.path.join(V3, "hero_spain.png"), 0.00, 0.75),
    (os.path.join(V3, "hero_hormuz.png"), 0.47, 0.5),
    (os.path.join(V3, "hero_kyiv.png"), 0.65, 0.5),
]
# mids in story order #4..#15 (2 rows x 6 cols)
MID_IMGS = [
    (os.path.join(V3, "med_taiwan.png"), 0.5, 0.00),
    (os.path.join(V17, "med_taipei_kmt_v17.png"), 0.5, 1.00),
    (os.path.join(V16, "med_melbourne_v16.png"), 0.5, 0.5),
    (os.path.join(V16, "med_kamchatka_v16.png"), 0.5, 0.5),
    (os.path.join(V3, "med_ukraine.png"), 0.5, 0.5),
    (os.path.join(V17, "med_athens_flood_v17.png"), 0.5, 1.00),
    (os.path.join(V3, "med_argos.png"), 0.5, 0.5),
    (os.path.join(FIX, "med_swiss_fix.png"), 0.5, 1.00),
    (os.path.join(V3, "med_blackfriday.png"), 0.5, 1.00),
    (os.path.join(V3, "med_cygnus.png"), 0.5, 0.00),
    (os.path.join(FIX, "med_myanmar_fix.png"), 0.5, 0.5),
    (os.path.join(V3, "med_pakistan.png"), 0.5, 0.5),
]


def paste_cover(img, box, path, label, fx=0.5, fy=0.5):
    """Paste image covering box, crop window set by fx/fy."""
    x0, y0, x1, y1 = box
    bw, bh = x1 - x0, y1 - y0
    src = Image.open(path).convert("RGB")
    sw, sh = src.size
    scale = max(bw / sw, bh / sh)
    nw, nh = int(sw * scale + 0.5), int(sh * scale + 0.5)
    src = src.resize((nw, nh), Image.LANCZOS)
    cx = int((nw - bw) * fx + 0.5)
    cy = int((nh - bh) * fy + 0.5)
    img.paste(src.crop((cx, cy, cx + bw, cy + bh)), (x0, y0))
    FIT_LOG.append("img %s %dx%d -> box %dx%d fx=%.2f fy=%.2f crop=(%d,%d)"
                   % (label, sw, sh, bw, bh, fx, fy, cx, cy))

# ---------------------------------------------------------------- layout

def main():
    with open(os.path.join(BUILD, "stories_v17.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    mains, mids, also = d["mains"], d["mids"], d["also"]
    numbers, timeline, legend = d["numbers"], d["timeline"], d["legend"]
    assert len(also) == 29 and len(mains) == 3 and len(mids) == 12
    assert sum(c for _, c in legend) == 44
    sports = [s for s in also if s.split(":")[0] in
              ("DAVIS CUP", "F1", "GIANTS", "TEXANS", "49ERS", "PATS",
               "ARSENAL", "BARCA", "COMO", "ROMA")]
    assert len(sports) <= 6, sports

    img = Image.new("RGB", (W, H), CREAM)
    dr = ImageDraw.Draw(img)

    # ---------- top line ----------
    f_top = F(SANS_B, 11)
    dr.text((8, 8), "THE WORLD ON ONE PAGE", font=f_top, fill=INK)
    s = "DAY 333 OF 2026"
    dr.text(((W - dr.textlength(s, font=f_top)) / 2, 8), s, font=f_top, fill=RED)
    s = "44 STORIES \u00b7 10 REGIONS"
    dr.text((W - 8 - dr.textlength(s, font=f_top), 8), s, font=f_top, fill=INK)

    # ---------- masthead (72pt, bigger than v16's 64pt) ----------
    f_mast = F(SERIF_B, 72)
    s = "29 NOVEMBER 2026"
    dr.text(((W - dr.textlength(s, font=f_mast)) / 2, 24), s, font=f_mast, fill=RED)

    # ---------- subtitle ----------
    f_sub = F(SERIF_I, 17)
    s = ("Sunday \u00b7 PP wins most seats, needs Vox \u00b7 "
         "Two tankers hit mines \u00b7 Taiwan votes nuclear")
    dr.text(((W - dr.textlength(s, font=f_sub)) / 2, 102), s, font=f_sub, fill=INK)

    # ---------- stats row (8 cells, was 6) ----------
    y0, y1 = 122, 176
    cw = (W - 16) / 8
    for i, n in enumerate(numbers):
        x0 = 8 + i * cw
        if i:
            dr.line([x0 - 4, y0 + 6, x0 - 4, y1 - 6], fill=(185, 172, 140), width=1)
        f_big = F(SERIF_B, 32)
        b = n["big"]
        dr.text((x0 + (cw - dr.textlength(b, font=f_big)) / 2, y0), b,
                font=f_big, fill=RED)
        lab = wrap(dr, n["label"], F(SANS, 11), cw - 8)
        ly = y0 + 38
        for ln in lab[:2]:
            tw = dr.textlength(ln, font=F(SANS, 11))
            dr.text((x0 + (cw - tw) / 2, ly), ln, font=F(SANS, 11), fill=INK)
            ly += 13
        if len(lab) > 2:
            FIT_LOG.append("OVERFLOW stats label %r: %d lines" % (n["label"], len(lab)))

    # ---------- UTC bar ----------
    dr.rectangle([0, 188, W, 203], fill=NAVY)
    f_utc = F(SANS_B, 12)
    dr.text((8, 190), "THE DAY IN UTC", font=f_utc, fill=(255, 255, 255))
    x = 150
    for t in timeline[:3]:
        s1, s2 = t["utc"], t["label"]
        dr.text((x, 190), s1, font=f_utc, fill=(255, 180, 90))
        x += dr.textlength(s1, font=f_utc) + 8
        dr.text((x, 190), s2, font=f_utc, fill=(255, 255, 255))
        x += dr.textlength(s2, font=f_utc) + 18
    FIT_LOG.append("UTC bar ends x=%.0f (limit 1016)" % x)

    # ---------- heroes: 3 columns (328px), image 94px tall ----------
    hx = [8, 344, 680]
    hw = 328
    for i, m in enumerate(mains):
        x0 = hx[i]
        _p, _fx, _fy = HERO_IMGS[i]
        paste_cover(img, (x0, 208, x0 + hw, 302), _p, "hero%d" % (i + 1), _fx, _fy)
        pin_circle(dr, x0 + 12, 222, i + 1, INK, r=10)   # 1/2/3 top-left corner
        tag(dr, x0 + hw - 4, 212, m["tag"])              # red pill top-right
        f_reg = F(SANS_B, 10)
        rl = m["region"] + " \u2014 " + m["place"]
        if dr.textlength(rl, font=f_reg) > hw:
            FIT_LOG.append("OVERFLOW hero%d region: %.0f > %d" % (i + 1, dr.textlength(rl, font=f_reg), hw))
        dr.text((x0, 306), rl, font=f_reg, fill=INK)
        ln, f_hl = fit_headline(dr, m["headline"], (22, 20, 18), hw, 2,
                                "hero%d headline" % (i + 1))
        y = draw_lines(dr, x0, 320, ln, f_hl, INK, f_hl.size + 2)
        f_dk = F(LIB, 13)
        dl = wrap(dr, m["deck"], f_dk, hw)
        if len(dl) > 2:
            FIT_LOG.append("OVERFLOW hero%d deck: %d lines" % (i + 1, len(dl)))
        draw_lines(dr, x0, 372, dl[:2], f_dk, INK, 15)
        f_src = F(SANS, 10)
        dr.text((x0, 406), m["source"], font=f_src, fill=GREY)
        badge(dr, x0 + hw, 404, m["badge"])

    # ---------- MORE OF THE DAY ----------
    dr.line([8, 430, W - 8, 430], fill=RED, width=2)
    dr.text((8, 434), "MORE OF THE DAY", font=F(SANS_B, 12), fill=INK)
    s = "15 PICTURED STORIES PINNED ON THE MAP"
    dr.text((W - 8 - dr.textlength(s, font=F(SANS_B, 11)), 434),
            s, font=F(SANS_B, 11), fill=RED)

    # ---------- mid grid: 6 cols x 2 rows (12 mids, was 5x2=10) ----------
    mx = [8, 176, 344, 512, 680, 848]
    mw = 160
    rows = [(450, 500), (588, 638)]
    for r, (iy0, iy1) in enumerate(rows):
        for c in range(6):
            k = r * 6 + c
            m = mids[k]
            x0 = mx[c]
            _p, _fx, _fy = MID_IMGS[k]
            paste_cover(img, (x0, iy0, x0 + mw, iy1), _p, "mid%d" % (k + 4), _fx, _fy)
            pin_circle(dr, x0 + 12, iy0 + 12, k + 4, INK, r=10)
            ln, f_mh = fit_headline(dr, m["headline"], (15, 14, 13), mw, 2,
                                    "mid%d headline" % (k + 4))
            hy = iy1 + 4
            draw_lines(dr, x0, hy, ln, f_mh, INK, f_mh.size + 2)
            by = hy + len(ln) * (f_mh.size + 2) + 2
            f_bd = F(LIB, 11)
            bl = wrap(dr, m["deck"], f_bd, mw)
            if len(bl) > 2:
                FIT_LOG.append("OVERFLOW mid%d body: %d lines" % (k + 4, len(bl)))
            draw_lines(dr, x0, by, bl[:2], f_bd, INK, 13)
            sy = by + len(bl[:2]) * 13 + 2
            dr.text((x0, sy), m["source"], font=F(SANS, 10), fill=GREY)

    # ---------- ALSO: two columns right of the map (29 items) ----------
    dr.text((8, 728), "ALSO ON %s 29 NOVEMBER 2026" % d.get("also_heading", "SUNDAY"),
            font=F(SANS_B, 12), fill=INK)
    s = "EVERY PICTURE DATED, EVERY STORY SOURCED"
    dr.text((W - 8 - dr.textlength(s, font=F(SANS_B, 11)), 728),
            s, font=F(SANS_B, 11), fill=RED)
    col_x = [528, 776]
    col_w = 240
    col_counts = [15, 14]
    f_al = F(SANS, 10)
    f_alb = F(SANS_B, 10)
    idx = 0
    for ci, cnt in enumerate(col_counts):
        y = 742
        for j in range(cnt):
            s = also[idx]
            num = 16 + idx
            dr.text((col_x[ci], y), "%d." % num, font=f_alb, fill=RED)
            dr.text((col_x[ci] + 24, y), s, font=f_al, fill=INK)
            w = dr.textlength(s, font=f_al)
            if w > col_w - 24:
                FIT_LOG.append("OVERFLOW ALSO %d %r width %.0f > %d"
                               % (num, s, w, col_w - 24))
            y += 11.5
            idx += 1
        FIT_LOG.append("ALSO col %d ends y=%.0f" % (ci, y))

    # ---------- map (bottom-left band, v16 style restored: 512x172) ----------
    map_x0, map_y0, map_x1, map_y1 = 8, 742, 520, 914
    dr.rectangle([map_x0, map_y0, map_x1, map_y1], fill=OCEAN)
    with open(os.path.join(REPO, "land-110m.geojson"), encoding="utf-8") as fh:
        gj = json.load(fh)

    def proj(lon, lat):
        return (map_x0 + (lon + 180.0) / 360.0 * (map_x1 - map_x0),
                map_y0 + (90.0 - lat) / 180.0 * (map_y1 - map_y0))

    for feat in gj["features"]:
        geom = feat["geometry"]
        polys = []
        if geom["type"] == "Polygon":
            polys = [geom["coordinates"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["coordinates"]
        for poly in polys:
            for ring in poly:
                pts = [proj(lon, lat) for lon, lat in ring]
                dr.polygon(pts, fill=LAND)
    dr.rectangle([map_x0, map_y0, map_x1, map_y1], outline=INK, width=1)
    dr.text((map_x0 + 6, map_y0 + 4), "WHERE IT HAPPENED",
            font=F(SANS_B, 14), fill=INK)
    f_pin_note = F(SANS_B, 9)
    s = "PINS = PICTURE NUMBERS"
    dr.text((map_x1 - 6 - dr.textlength(s, font=f_pin_note), map_y0 + 6),
            s, font=f_pin_note, fill=INK)
    pictured = mains + mids
    # Pins that would collide are nudged off their true spot with a
    # thin leader line: #5 (same spot as #4 Taipei), #8 (9px from #3
    # Kyiv), #10 (same spot as #9 Athens), #15 (14px from #2 Hormuz).
    PIN_OFF = {5: (20, -14), 8: (18, -16), 10: (-20, 14), 15: (-14, 12)}
    pts = []
    for i, m in enumerate(pictured):
        cx, cy = proj(m["lon"], m["lat"])
        pts.append((int(cx), int(cy)))
    # pass 1: leader lines + true-spot dots for nudged pins
    for i, m in enumerate(pictured):
        if (i + 1) in PIN_OFF:
            dx, dy = PIN_OFF[i + 1]
            tx, ty = pts[i]
            px, py = tx + dx, ty + dy
            dr.line([tx, ty, px, py], fill=(70, 70, 70), width=1)
            dr.ellipse([tx - 3, ty - 3, tx + 3, ty + 3],
                       fill=REGION_COLORS[m["region"]], outline=(255, 255, 255))
    # pass 2: numbered pins (dark region colour, white bold number)
    for i, m in enumerate(pictured):
        tx, ty = pts[i]
        dx, dy = PIN_OFF.get(i + 1, (0, 0))
        pin_circle(dr, tx + dx, ty + dy, i + 1, REGION_COLORS[m["region"]], r=10)
    # legend: one row of ten, 8pt, under the map + ALSO. Names are
    # abbreviated: full names at 8pt run past the 1016 edge.
    SHORT = {"WESTERN EUROPE": "W. EUROPE", "EASTERN EUROPE": "E. EUROPE",
             "MIDDLE EAST": "MIDDLE EAST", "EAST ASIA": "EAST ASIA",
             "SOUTH ASIA": "SOUTH ASIA", "SOUTHEAST ASIA": "SE ASIA",
             "AFRICA": "AFRICA", "NORTH AMERICA": "N. AMERICA",
             "SOUTH AMERICA": "S. AMERICA", "OCEANIA": "OCEANIA"}
    f_lg = F(SANS_B, 8)
    lx = 8
    for name, cnt in legend:
        dr.rectangle([lx, 919, lx + 7, 926], fill=REGION_COLORS[name])
        lx += 10
        t = "%s %d" % (SHORT[name], cnt)
        dr.text((lx, 918), t, font=f_lg, fill=INK)
        lx += dr.textlength(t, font=f_lg) + 8
    FIT_LOG.append("legend ends x=%.0f (limit 790)" % lx)
    f_conf = F(SANS, 9)
    s = "CONFIRMED = 2+ OUTLETS \u00b7 CLAIM = 1 SOURCE"
    dr.text((W - 8 - dr.textlength(s, font=f_conf), 918),
            s, font=f_conf, fill=GREY)

    # ---------- DATE CHECK + footer ----------
    dr.rectangle([8, 930, W - 8, 976], outline=RED, width=2)
    f_dc = F(SANS_B, 11)
    for li, s in enumerate(d["datecheck"]):
        dr.text(((W - dr.textlength(s, font=f_dc)) / 2, 934 + li * 13),
                s, font=f_dc, fill=RED)
    dr.text((8, 980), "SOURCES: " + d["sources"], font=F(SANS, 9), fill=GREY)
    f_close = F(SANS_B, 11)
    s = "SUNDAY 29 NOVEMBER 2026 \u00b7 ONE PAGE, ONE DAY"
    dr.text(((W - dr.textlength(s, font=f_close)) / 2, 994), s,
            font=f_close, fill=INK)

    img.save(OUT)
    print("saved", OUT, os.path.getsize(OUT), "bytes")
    with open(os.path.join(BUILD, "fit-v17fix.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(FIT_LOG) + "\n")
    print("fit log:")
    print("\n".join(FIT_LOG))


if __name__ == "__main__":
    main()
