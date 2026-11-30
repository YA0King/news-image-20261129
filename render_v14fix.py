#!/usr/bin/env python3
"""render_v14fix.py — v14 rework: same v14 layout, all 13 scenes pasted
from AI illustrations instead of code-drawn pictograms.
Runs in the workspace with PIL; NOT the entrypoint. The entrypoint
(main.py, stdlib only) just copies the committed entry.png.
Crop windows were chosen by eye from each source image so the key
element lands in the visible band (see IMG_CROPS).
"""
import json, os
from PIL import Image, ImageDraw, ImageFont

BUILD = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.join(os.path.dirname(BUILD), "news-image-20261129")
OUT = os.path.join(BUILD, "entry_v14.png")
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
    "EUROPE": (24, 46, 128), "MIDDLE EAST": (148, 38, 28),
    "ASIA": (92, 40, 116), "AFRICA": (128, 66, 14),
    "AMERICAS": (22, 112, 60), "OCEANIA": (12, 102, 84),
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


class Box:
    """Normalized-coordinate drawing surface inside one picture box."""

    def __init__(self, dr, x0, y0, x1, y1):
        self.dr = dr
        self.x0, self.y0, self.x1, self.y1 = x0, y0, x1, y1
        self.w, self.h = x1 - x0, y1 - y0

    def X(self, u):
        return self.x0 + u * self.w

    def Y(self, v):
        return self.y0 + v * self.h

    def rect(self, u0, v0, u1, v1, fill):
        self.dr.rectangle([self.X(u0), self.Y(v0), self.X(u1), self.Y(v1)], fill=fill)

    def poly(self, pts, fill):
        self.dr.polygon([(self.X(u), self.Y(v)) for u, v in pts], fill=fill)

    def ellipse(self, u0, v0, u1, v1, fill):
        self.dr.ellipse([self.X(u0), self.Y(v0), self.X(u1), self.Y(v1)], fill=fill)

    def line(self, pts, fill, width=2):
        self.dr.line([(self.X(u), self.Y(v)) for u, v in pts], fill=fill, width=width)

    def disc(self, cu, cv, rpx, fill):
        cx, cy = self.X(cu), self.Y(cv)
        self.dr.ellipse([cx - rpx, cy - rpx, cx + rpx, cy + rpx], fill=fill)

    def person(self, cu, cv, s, shirt, pants=INK):
        """Tiny flat person: head disc + body rect + two leg lines.
        (cu, cv) = feet position in normalized coords; s = height in px."""
        cx, cy = self.X(cu), self.Y(cv)
        hr = max(2, s * 0.14)
        self.dr.ellipse([cx - hr, cy - s + 0, cx + hr, cy - s + 2 * hr], fill=(222, 178, 140))
        bw = max(3, s * 0.16)
        self.dr.rectangle([cx - bw, cy - s + 2 * hr, cx + bw, cy - s * 0.28], fill=shirt)
        self.dr.line([cx - bw * 0.5, cy - s * 0.28, cx - bw * 0.6, cy], fill=pants, width=2)
        self.dr.line([cx + bw * 0.5, cy - s * 0.28, cx + bw * 0.6, cy], fill=pants, width=2)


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


# ---------------------------------------------------------------- scenes
# All 13 scenes are AI illustrations pasted cover-fit into their slots.
# fx/fy = fraction of the excess crop taken from the left/top
# (0 = left/top-biased, 0.5 = centre, 1 = right/bottom-biased).
# Windows were fixed by viewing each source image:
#  H1 spain: ballot box far left -> left bias (keeps box + queue).
#  H2 hormuz: window x 400-2283/2736 keeps BOTH tankers + black smoke.
#  H3 kyiv: window x 555-2438/2736 keeps domes + parliament; dove moved
#  left of the top-right tag (tag spans slot x 86-190; dove would sit
#  behind it at fx=0.35 — verified by 4x zoom, only a wingtip showed).
#  #4 taiwan: steam tops touch y=0 -> top bias. #9 swiss: ballot box
#  sits on the bottom edge -> bottom bias. #10 blackfriday (2.37:1):
#  courier feet + van wheels at bottom -> bottom bias. #11 cygnus:
#  rocket nose near y=0 -> top bias. Others: centre.

V3 = os.path.join(REPO, "assets_v3")
FIX = os.path.join(BUILD, "assets_v14fix")

HERO_IMGS = [
    (os.path.join(V3, "hero_spain.png"), 0.00, 0.5),
    (os.path.join(V3, "hero_hormuz.png"), 0.47, 0.5),
    (os.path.join(V3, "hero_kyiv.png"), 0.65, 0.5),
]
# mids in story order #4..#13
MID_IMGS = [
    (os.path.join(V3, "med_taiwan.png"), 0.5, 0.00),
    (os.path.join(FIX, "med_melbourne_fix.png"), 0.5, 0.5),
    (os.path.join(FIX, "med_kamchatka_fix.png"), 0.5, 0.5),
    (os.path.join(V3, "med_ukraine.png"), 0.5, 0.5),
    (os.path.join(V3, "med_pakistan.png"), 0.5, 0.5),
    (os.path.join(FIX, "med_swiss_fix.png"), 0.5, 1.00),
    (os.path.join(V3, "med_blackfriday.png"), 0.5, 1.00),
    (os.path.join(V3, "med_cygnus.png"), 0.5, 0.00),
    (os.path.join(FIX, "med_myanmar_fix.png"), 0.5, 0.5),
    (os.path.join(V3, "med_argos.png"), 0.5, 0.5),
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
    with open(os.path.join(BUILD, "stories_v14.json"), encoding="utf-8") as fh:
        d = json.load(fh)
    mains, mids, also = d["mains"], d["mids"], d["also"]
    numbers, timeline, legend = d["numbers"], d["timeline"], d["legend"]
    assert len(also) == 27 and len(mains) == 3 and len(mids) == 10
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
    s = "40 STORIES \u00b7 6 REGIONS"
    dr.text((W - 8 - dr.textlength(s, font=f_top), 8), s, font=f_top, fill=INK)

    # ---------- masthead ----------
    f_mast = F(SERIF_B, 64)
    s = "29 NOVEMBER 2026"
    dr.text(((W - dr.textlength(s, font=f_mast)) / 2, 24), s, font=f_mast, fill=RED)

    # ---------- subtitle ----------
    f_sub = F(SERIF_I, 17)
    s = ("Sunday \u00b7 PP wins most seats, needs Vox \u00b7 "
         "Two tankers hit mines \u00b7 Taiwan votes nuclear")
    dr.text(((W - dr.textlength(s, font=f_sub)) / 2, 92), s, font=f_sub, fill=INK)

    # ---------- stats row (6 cells) ----------
    y0, y1 = 112, 168
    cw = (W - 16) / 6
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
    dr.rectangle([0, 181, W, 196], fill=NAVY)
    f_utc = F(SANS_B, 12)
    dr.text((8, 183), "THE DAY IN UTC", font=f_utc, fill=(255, 255, 255))
    x = 150
    for t in timeline:
        s1, s2 = t["utc"], t["label"]
        dr.text((x, 183), s1, font=f_utc, fill=(255, 180, 90))
        x += dr.textlength(s1, font=f_utc) + 8
        dr.text((x, 183), s2, font=f_utc, fill=(255, 255, 255))
        x += dr.textlength(s2, font=f_utc) + 18
    FIT_LOG.append("UTC bar ends x=%.0f (limit 1016)" % x)

    # ---------- heroes: 3 columns left (194px), map top-right (410x200) ----------
    hx = [8, 208, 408]
    hw = 194
    for i, m in enumerate(mains):
        x0 = hx[i]
        _p, _fx, _fy = HERO_IMGS[i]
        paste_cover(img, (x0, 200, x0 + hw, 294), _p, "hero%d" % (i + 1), _fx, _fy)
        pin_circle(dr, x0 + 12, 214, i + 1, INK, r=10)   # 1/2/3 top-left corner
        tag(dr, x0 + hw - 4, 204, m["tag"])              # red pill top-right
        f_reg = F(SANS_B, 10)
        rl = m["region"] + " \u2014 " + m["place"]
        if dr.textlength(rl, font=f_reg) > hw:
            FIT_LOG.append("OVERFLOW hero%d region: %.0f > %d" % (i + 1, dr.textlength(rl, font=f_reg), hw))
        dr.text((x0, 298), rl, font=f_reg, fill=INK)
        ln, f_hl = fit_headline(dr, m["headline"], (20, 19, 17), hw, 3,
                                "hero%d headline" % (i + 1))
        y = draw_lines(dr, x0, 312, ln, f_hl, INK, f_hl.size + 2)
        f_dk = F(LIB, 13)
        dl = wrap(dr, m["deck"], f_dk, hw)
        if len(dl) > 2:
            FIT_LOG.append("OVERFLOW hero%d deck: %d lines" % (i + 1, len(dl)))
        draw_lines(dr, x0, 380, dl[:2], f_dk, INK, 15)
        f_src = F(SANS, 10)
        dr.text((x0, 412), m["source"], font=f_src, fill=GREY)
        badge(dr, x0 + hw, 410, m["badge"])

    # ---------- map (top-right) ----------
    map_x0, map_y0, map_x1, map_y1 = 606, 200, 1016, 400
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
    true_xy = {}
    for i, m in enumerate(pictured):
        true_xy[i + 1] = proj(m["lon"], m["lat"])
    # declutter: 7 pins crowd into one 80x60 box in Europe; spread them on a
    # 30px grid with leader lines. Display positions hand-checked >=30px apart.
    disp_xy = dict(true_xy)
    disp_xy.update({
        9: (806, 228), 3: (836, 228), 7: (866, 228),
        1: (806, 258), 13: (836, 258), 2: (866, 258), 8: (851, 288),
        11: (712, 284), 4: (958, 272),
    })
    for n in sorted(true_xy):
        if disp_xy[n] != true_xy[n]:
            dr.line([true_xy[n], disp_xy[n]], fill=(255, 255, 255), width=3)
            dr.line([true_xy[n], disp_xy[n]], fill=INK, width=1)
    for n in sorted(disp_xy):
        cx, cy = disp_xy[n]
        pin_circle(dr, int(cx), int(cy), n,
                   REGION_COLORS[pictured[n - 1]["region"]], r=13)
    # legend: two lines, pure black (user: map labels must be dark)
    f_lg = F(SANS_B, 11)
    for li, row in enumerate((legend[:3], legend[3:])):
        lx, ly = map_x0, map_y1 + 4 + li * 14
        for name, cnt in row:
            dr.rectangle([lx, ly + 2, lx + 9, ly + 11], fill=REGION_COLORS[name])
            lx += 12
            t = "%s %d" % (name, cnt)
            dr.text((lx, ly), t, font=f_lg, fill=INK)
            lx += dr.textlength(t, font=f_lg) + 10
        FIT_LOG.append("legend line %d ends x=%.0f (limit 1016)" % (li, lx))

    # ---------- MORE OF THE DAY ----------
    dr.line([8, 432, W - 8, 432], fill=RED, width=2)
    dr.text((8, 436), "MORE OF THE DAY", font=F(SANS_B, 12), fill=INK)
    s = "PINS 1\u201313 LOCATE THE PICTURED STORIES"
    dr.text((W - 8 - dr.textlength(s, font=F(SANS_B, 11)), 436),
            s, font=F(SANS_B, 11), fill=RED)

    # ---------- mid grid: 5 cols x 2 rows, each with 2-line body ----------
    mx = [8, 209, 410, 611, 812]
    mw = 190
    rows = [(452, 510), (588, 646)]
    for r, (iy0, iy1) in enumerate(rows):
        for c in range(5):
            k = r * 5 + c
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

    # ---------- ALSO: full-width 3 columns ----------
    dr.text((8, 724), "ALSO ON %s 29 NOVEMBER 2026" % d.get("also_heading", "SUNDAY"),
            font=F(SANS_B, 12), fill=INK)
    s = "EVERY PICTURE DATED, EVERY STORY SOURCED"
    dr.text((W - 8 - dr.textlength(s, font=F(SANS_B, 11)), 724),
            s, font=F(SANS_B, 11), fill=RED)
    col_x = [8, 346, 684]
    col_w = 330
    f_al = F(SANS, 11)
    f_alb = F(SANS_B, 11)
    for ci in range(3):
        y = 742
        for j in range(9):
            idx = ci * 9 + j
            s = also[idx]
            num = 14 + idx
            dr.text((col_x[ci], y), "%d." % num, font=f_alb, fill=RED)
            dr.text((col_x[ci] + 24, y), s, font=f_al, fill=INK)
            w = dr.textlength(s, font=f_al)
            if w > col_w - 24:
                FIT_LOG.append("OVERFLOW ALSO %d %r width %.0f > %d"
                               % (num, s, w, col_w - 24))
            y += 20
        FIT_LOG.append("ALSO col %d ends y=%d" % (ci, y))

    # ---------- DATE CHECK (kevin-style: list what was left out) + footer ----------
    dr.rectangle([8, 926, W - 8, 970], outline=RED, width=2)
    f_dc = F(SANS_B, 11)
    for li, s in enumerate(d["datecheck"]):
        dr.text(((W - dr.textlength(s, font=f_dc)) / 2, 931 + li * 14),
                s, font=f_dc, fill=RED)
    dr.text((8, 976), "SOURCES: " + d["sources"], font=F(SANS, 9), fill=GREY)
    f_close = F(SANS_B, 11)
    s = "SUNDAY 29 NOVEMBER 2026 \u00b7 ONE PAGE, ONE DAY"
    dr.text(((W - dr.textlength(s, font=f_close)) / 2, 990), s,
            font=f_close, fill=INK)

    img.save(OUT)
    print("saved", OUT, os.path.getsize(OUT), "bytes")
    with open(os.path.join(BUILD, "fit-v14.log"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(FIT_LOG) + "\n")
    print("fit log:")
    print("\n".join(FIT_LOG))


if __name__ == "__main__":
    main()
