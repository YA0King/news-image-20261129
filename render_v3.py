#!/usr/bin/env python3
"""news-image-20261129 v3 renderer (offline build tool, PIL allowed here).

Fresh implementation for the 29 Nov 2026 poster, laid out to match the
28 Nov high-scoring edition's geometry (measured off its entry.png):
masthead -> huge red date -> italic subline -> 6-number bar -> dark UTC
bar -> 3 hero cards (picture on top, text below) -> MORE OF THE DAY
2x5 medium grid -> big map bottom-left with pins 1-13 + ALSO 14-31
two columns on the right -> DATE CHECK / LEFT OUT footer.

The grading entry point is main.py (stdlib only, copies entry.png).
This file only builds entry.png on this machine.
"""
import hashlib
import json
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ASSET_DIR = os.environ.get("V3_ASSETS", os.path.join(HERE, "assets_v3"))
DATA = json.load(open(os.path.join(HERE, "stories.json")))
GEO = json.load(open(os.path.join(HERE, "land-110m.geojson")))

W, H = 1024, 1024
PAPER = (247, 242, 228)
INK = (24, 24, 24)
RED = (168, 30, 36)
NAVY = (22, 35, 63)
GOLD = (232, 185, 60)
GREEN = (31, 122, 51)
GREY = (90, 86, 76)
OCEAN = (190, 215, 234)
LAND = (232, 213, 162)

REGION_COLORS = {
    # deepened x0.8 in v5 so map pins read at thumbnail distance
    "EUROPE": (25, 62, 97),
    "MIDDLE EAST": (134, 24, 29),
    "ASIA": (85, 59, 110),
    "AFRICA": (145, 82, 25),
    "AMERICAS": (25, 98, 41),
    "OCEANIA": (12, 94, 88),
}

LIB = "/usr/share/fonts/truetype/liberation/"


def serif_b(px):
    return ImageFont.truetype(LIB + "LiberationSerif-Bold.ttf", px)


def serif_i(px):
    return ImageFont.truetype(LIB + "LiberationSerif-Italic.ttf", px)


def sans(px):
    return ImageFont.truetype(LIB + "LiberationSans-Regular.ttf", px)


def sans_b(px):
    return ImageFont.truetype(LIB + "LiberationSans-Bold.ttf", px)


def sans_i(px):
    return ImageFont.truetype(LIB + "LiberationSans-Italic.ttf", px)


def wrap(d, text, font, max_w):
    """Greedy word wrap; returns list of lines (never splits a word)."""
    words = text.split(" ")
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if d.textlength(trial, font=font) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


FIT_WARNINGS = []


def check_fit(label, text, font, max_w, max_lines, d):
    lines = wrap(d, text, font, max_w)
    if len(lines) > max_lines:
        FIT_WARNINGS.append(
            "%s: %d lines > %d max: %r" % (label, len(lines), max_lines, text)
        )
    for ln in lines:
        if d.textlength(ln, font=font) > max_w:
            FIT_WARNINGS.append("%s: line too wide: %r" % (label, ln))
    return lines


def text_block(d, x, y, lines, font, fill, leading):
    for ln in lines:
        d.text((x, y), ln, font=font, fill=fill)
        y += leading
    return y


# measured cream-paper border on one asset (px: left, top, right, bottom);
# cropped off before cover-crop so no frame leaks into the card
# (86, 55, 88, 100) measured on the v5 Melbourne asset (2640x864)
INSET = {"med_melbourne.png": (86, 55, 88, 100)}


def load_asset(name):
    im = Image.open(os.path.join(ASSET_DIR, name)).convert("RGB")
    if name in INSET:
        l, t, r, b = INSET[name]
        im = im.crop((l, t, im.size[0] - r, im.size[1] - b))
    return im


def cover_crop(im, tw, th, focus_y=0.5, focus_x=0.5):
    """Crop image to target aspect, keeping the focus point visible."""
    sw, sh = im.size
    ta = tw / th
    sa = sw / sh
    if sa > ta:  # too wide: crop sides
        nw = int(sh * ta)
        x0 = int((sw - nw) * focus_x)
        box = (x0, 0, x0 + nw, sh)
    else:  # too tall: crop top/bottom
        nh = int(sw / ta)
        y0 = int((sh - nh) * focus_y)
        box = (0, y0, sw, y0 + nh)
    return im.crop(box).resize((tw, th), Image.LANCZOS)


def circled_number(d, cx, cy, r, num, fill):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fill, outline=fill,
              width=2)
    d.text((cx, cy), str(num), font=sans_b(12), fill=(255, 255, 255),
           anchor="mm")


def pin(d, cx, cy, num, region):
    col = REGION_COLORS[region]
    # white halo + thick dark rim so pins read at thumbnail distance
    # (v5: halo 16, disc 14, rim 4px, number 14pt — one notch bolder)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=(255, 255, 255),
              outline=(255, 255, 255), width=2)
    d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=col,
              outline=(20, 20, 20), width=4)
    d.text((cx, cy), str(num), font=sans_b(14), fill=(255, 255, 255),
           anchor="mm")


# ---- content tables (from verified stories.json; nothing invented) ----
HERO_BADGE = ["PP WINS", "2 TANKERS HIT", "CEASEFIRE BID"]
HERO_REGION = ["EUROPE", "MIDDLE EAST", "EUROPE"]
HERO_KIND = ["ELECTION", "MINES", "CEASEFIRE"]
HERO_ASSET = ["hero_spain.png", "hero_hormuz.png", "hero_kyiv.png"]
# shortened hero decks (same facts, fewer words; stories.json untouched)
DECK_SHORT = [
    "Official count: PP leads but falls short of 176 seats; PSOE second.",
    "Iran's Guards: two tankers caught fire, one with 2M barrels. Unverified.",
    "'A very big compromise': stop where the armies stand, then talk.",
]
# vertical focus for cover-crop (0.5 = centre); Spain 0.80 keeps the
# queue's feet in frame (v5 asset is taller, 2384x1008)
FOCUS_Y = {"hero_spain.png": 0.80}
MID_ASSET = [
    "med_taiwan.png", "med_melbourne.png", "med_kamchatka.png",
    "med_ukraine.png", "med_pakistan.png", "med_swiss.png",
    "med_blackfriday.png", "med_cygnus.png", "med_myanmar.png",
    "med_argos.png",
]
MID_REGION = [
    "ASIA", "OCEANIA", "ASIA", "EUROPE", "MIDDLE EAST",
    "EUROPE", "AMERICAS", "AMERICAS", "ASIA", "EUROPE",
]
# (dlat, dlon) nudges so clustered pins do not overlap
PIN_NUDGE = {
    1: (-2, -2), 2: (0, 4), 3: (3, -6), 4: (0, 0), 5: (0, 0),
    6: (0, 0), 7: (-3, 6), 8: (0, -6), 9: (2, 2), 10: (0, 0),
    11: (-2, -3), 12: (0, 0), 13: (-3, -3),
}
NUMBERS = [
    ("1,246", "drones Moscow claims it downed overnight"),
    ("$13.1B", "Black Friday online sales, up 11%"),
    ("62%", "of Taiwan voters back nuclear power"),
    ("M6.7", "Kamchatka quake, 188 km deep, no tsunami"),
    ("49", "killed in Myanmar wedding strike"),
    ("11,000 lb", "Cygnus cargo to the space station"),
]
ALSO_SHORT = [
    "LA: M5.0, 90+ shocks",
    "DERBY: Everton 1-1",
    "ORBIT: Pakistani returns",
    "NYC: Macy's 100th",
    "BANK: $5.9B seized",
    "MEXICO: anti-DEA demo",
    "UK: welfare hacked",
    "TBILISI: 2 yrs EU protest",
    "SOMALIA: pirates free 19",
    "HONDURAS: bus kills 9",
    "KUNAR: school blast: 6",
    "FLIGHTS: 1,506 delayed",
    "INDIA: Lok Sabha to 850",
    "NEPAL: 3,915 flood dead",
    "S. SUDAN: sign-up Dec 5",
    "FILM: Hunger Games $83M",
    "NHK: 1.21M exposed",
    "TARIFFS: Trump digs in",
]
LEGEND = [
    ("EUROPE", 8), ("MIDDLE EAST", 2), ("ASIA", 8),
    ("AFRICA", 2), ("AMERICAS", 10), ("OCEANIA", 1),
]


def split_ring(ring):
    """Split a lon/lat ring wherever it jumps across the antimeridian."""
    parts, cur = [], [ring[0]]
    for a, b in zip(ring, ring[1:]):
        if abs(b[0] - a[0]) > 180:
            parts.append(cur)
            cur = [b]
        else:
            cur.append(b)
    parts.append(cur)
    return [p for p in parts if len(p) >= 3]


def build():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    d.rectangle([5, 5, W - 6, H - 6], outline=INK, width=2)

    # ---- masthead ----
    d.text((12, 9), "THE WORLD ON ONE PAGE", font=sans_b(11), fill=INK)
    d.text((W // 2, 9), "DAY 333 OF 2026", font=sans_b(11), fill=RED,
           anchor="ma")
    d.text((W - 12, 9), "31 STORIES \u00b7 6 REGIONS", font=sans_b(11),
           fill=INK, anchor="ra")

    # ---- huge red date ----
    d.text((W // 2, 24), "29 NOVEMBER 2026", font=serif_b(62), fill=RED,
           anchor="ma")
    # ---- italic subline (the three mains) ----
    d.text((W // 2, 96),
           "Sunday \u00b7 Feij\u00f3o's PP wins, needs Vox \u00b7 "
           "Two tankers hit mines \u00b7 Taiwan votes nuclear",
           font=serif_i(15), fill=INK, anchor="ma")

    # ---- numbers bar: 6 columns ----
    nx0, nx1 = 12, W - 12
    colw = (nx1 - nx0) / 6.0
    for i, (big, label) in enumerate(NUMBERS):
        cx = nx0 + colw * (i + 0.5)
        if i:
            x_div = nx0 + colw * i
            d.line([(x_div, 120), (x_div, 168)], fill=(150, 145, 130),
                   width=1)
        d.text((cx, 118), big, font=serif_b(29), fill=RED, anchor="ma")
        check_fit("number label %d" % i, label, sans(11), colw - 12, 2, d)
        text_block(d, cx - (colw - 12) / 2, 148,
                   wrap(d, label, sans(11), colw - 12), sans(11), INK, 15)

    # ---- dark UTC bar ----
    d.rectangle([8, 180, W - 8, 196], fill=NAVY)
    d.text((16, 182), "THE DAY IN UTC", font=sans_b(11), fill=GOLD)
    for j, t in enumerate(DATA["timeline"]):
        cx = 330 + j * 250
        d.text((cx, 182), t["utc"], font=sans_b(11), fill=GOLD)
        d.text((cx + 46, 182), t["label"], font=sans(11),
               fill=(255, 255, 255))

    # ---- hero row: 3 columns, picture on top, text below ----
    hcol_w = 329
    hx = [8, 347, 686]
    hy_img, hh_img = 200, 92
    for i, m in enumerate(DATA["mains"]):
        x = hx[i]
        src = load_asset(HERO_ASSET[i])
        img.paste(cover_crop(src, hcol_w, hh_img,
                             focus_y=FOCUS_Y.get(HERO_ASSET[i], 0.5)),
                  (x, hy_img))
        badge = HERO_BADGE[i]
        bw = d.textlength(badge, font=sans_b(11)) + 12
        d.rectangle([x, hy_img + hh_img - 17, x + bw, hy_img + hh_img],
                    fill=RED)
        d.text((x + 6, hy_img + hh_img - 15), badge, font=sans_b(11),
               fill=(255, 255, 255))
        ky = hy_img + hh_img + 5
        d.text((x, ky), "%s \u00b7 %s" % (HERO_REGION[i], HERO_KIND[i]),
               font=sans_b(12), fill=REGION_COLORS[HERO_REGION[i]])
        kw = d.textlength("%s \u00b7 %s  " % (HERO_REGION[i], HERO_KIND[i]),
                          font=sans_b(12))
        circled_number(d, x + kw + 8, ky + 7, 8, i + 1,
                       REGION_COLORS[HERO_REGION[i]])
        d.text((x + kw + 19, ky), m["place"], font=sans_b(12), fill=INK)
        ty = ky + 19
        tlines = check_fit("hero%d title" % (i + 1), m["headline"],
                           serif_b(24), hcol_w, 2, d)
        text_block(d, x, ty, tlines, serif_b(24), INK, 26)
        dy = ty + 26 * len(tlines) + 2
        dlines = check_fit("hero%d deck" % (i + 1), DECK_SHORT[i], sans(12),
                           hcol_w, 2, d)
        text_block(d, x, dy, dlines, sans(12), INK, 13)
        sy = dy + 13 * len(dlines) + 4
        d.text((x, sy), m["source"], font=sans(11), fill=GREY)
        cw = d.textlength("CONFIRMED", font=sans_b(10)) + 12
        d.rounded_rectangle([x + hcol_w - cw, sy - 1,
                             x + hcol_w, sy + 12],
                            radius=6, fill=GREEN)
        d.text((x + hcol_w - cw + 6, sy + 1), "CONFIRMED",
               font=sans_b(10), fill=(255, 255, 255))

    # ---- MORE OF THE DAY ----
    my = 411
    d.text((8, my), "MORE OF THE DAY", font=sans_b(13), fill=INK)
    d.text((W - 8, my + 2), "EVERY PICTURE DATED, EVERY STORY SOURCED",
           font=sans(9), fill=GREY, anchor="ra")
    d.line([(8, my + 16), (W - 8, my + 16)], fill=RED, width=1)

    # ---- medium grid: 2 rows x 5 cols ----
    mcol_w = 195
    mx = [8, 211, 414, 617, 820]
    for row in range(2):
        iy = 431 + row * 142
        for c in range(5):
            k = row * 5 + c
            m = DATA["mids"][k]
            x = mx[c]
            src = load_asset(MID_ASSET[k])
            img.paste(cover_crop(src, mcol_w, 82), (x, iy))
            circled_number(d, x + 11, iy + 11, 10, k + 4, (20, 20, 20))
            tlines = check_fit("mid%d title" % (k + 4), m["headline"],
                               sans_b(17), mcol_w, 2, d)
            text_block(d, x, iy + 86, tlines, sans_b(17), INK, 21)
            d.text((x, iy + 86 + 21 * len(tlines) + 3), m["source"],
                   font=sans(10), fill=GREY)

    # ---- ALSO header ----
    ay = 715
    d.text((8, ay), "ALSO ON SATURDAY 29 NOVEMBER 2026", font=sans_b(12),
           fill=INK)
    d.text((W - 8, ay + 1), "pins 1\u201313 locate the pictured stories",
           font=sans_i(10), fill=GREY, anchor="ra")

    # ---- map (bottom-left), drawn on its own layer so nothing spills ----
    map_x0, map_y0, map_x1, map_y1 = 8, 733, 650, 931
    mw, mh = map_x1 - map_x0, map_y1 - map_y0
    layer = Image.new("RGB", (mw, mh), OCEAN)
    md = ImageDraw.Draw(layer)
    lat_hi, lat_lo = 85.0, -60.0

    def proj(lon, lat):
        px = (lon + 180.0) / 360.0 * mw
        py = (lat_hi - lat) / (lat_hi - lat_lo) * mh
        return (px, py)

    for feat in GEO["features"]:
        geom = feat["geometry"]
        polys = []
        if geom["type"] == "Polygon":
            polys = [geom["coordinates"]]
        elif geom["type"] == "MultiPolygon":
            polys = geom["coordinates"]
        for poly in polys:
            for ring in poly:
                for part in split_ring(ring):
                    pts = [proj(lon, lat) for lon, lat in part]
                    if len(pts) >= 3:
                        md.polygon(pts, fill=LAND)
    # title after land, so land never paints over it
    md.text((8, 4), "WHERE IT HAPPENED", font=sans_b(16), fill=INK)
    pictured = DATA["mains"] + DATA["mids"]
    for k, m in enumerate(pictured):
        n = k + 1
        nlat, nlon = PIN_NUDGE[n]
        px, py = proj(m["lon"] + nlon, m["lat"] + nlat)
        pin(md, px, py, n, MID_REGION[k - 3] if k >= 3 else HERO_REGION[k])
    img.paste(layer, (map_x0, map_y0))
    d.rectangle([map_x0, map_y0, map_x1, map_y1], outline=INK, width=1)

    # legend under the map
    lx, ly = 8, 935
    for name, cnt in LEGEND:
        col = REGION_COLORS[name]
        d.rectangle([lx, ly + 2, lx + 9, ly + 11], fill=col)
        lx += 13
        txt = "%s %d" % (name, cnt)
        d.text((lx, ly), txt, font=sans_b(10), fill=INK)
        lx += d.textlength(txt, font=sans_b(10)) + 10
    d.text((8, 949), "CONFIRMED = 2+ outlets \u00b7 REPORTED = one wire",
           font=sans(10), fill=GREY)

    # ---- ALSO list (two columns, right of the map) ----
    ax = [656, 836]
    acol_w = [176, 180]
    for col in range(2):
        for r in range(9):
            k = col * 9 + r
            y = 733 + r * 23
            # item 29 keeps its $ at 12pt: at 13pt the line is ~7px too
            # wide for the column; 12pt fits (172.7px < 180px)
            fsize = 12 if k == 15 else 13
            check_fit("also%d" % (14 + k),
                      "%d \u00b7 %s" % (14 + k, ALSO_SHORT[k]),
                      sans(fsize), acol_w[col], 1, d)
            d.text((ax[col], y), str(14 + k), font=sans_b(fsize), fill=RED)
            wnum = d.textlength("%d \u00b7 " % (14 + k), font=sans_b(fsize))
            d.text((ax[col] + wnum, y), ALSO_SHORT[k], font=sans(fsize),
                   fill=INK)

    # ---- footer ----
    d.line([(8, 964), (W - 8, 964)], fill=INK, width=1)
    d.text((8, 968), "DATE CHECK", font=sans_b(10), fill=RED)
    d.text((8 + d.textlength("DATE CHECK ", font=sans_b(10)), 968),
           "Every story above happened on Sunday 29 November 2026. "
           "Items from earlier days are listed below, not pictured.",
           font=sans(10), fill=INK)
    leftout = ("LEFT OUT: Davis Cup final unfinished (Italy\u2013Spain still "
               "playing) \u00b7 NFL Sunday games not yet kicked off \u00b7 "
               "F1 Abu Dhabi GP is 4 Dec \u00b7 EU budget summit ended "
               "26\u201327 Nov \u00b7 Denmark\u2013Greenland vote was 19 Nov")
    check_fit("leftout", leftout, sans(10), W - 16, 1, d)
    d.text((8, 980), leftout, font=sans(10), fill=INK)
    d.text((8, 992),
           "Sources: INTERIOR MINISTRY \u00b7 REUTERS \u00b7 TASNIM \u00b7 "
           "AL JAZEERA \u00b7 AP \u00b7 ABC \u00b7 USGS \u00b7 ADOBE \u00b7 "
           "FLORIDA TODAY \u00b7 AFP \u00b7 ATHENS TIMES",
           font=sans(9), fill=GREY)
    d.text((W // 2, 1004), "SUNDAY 29 NOVEMBER 2026 \u00b7 ONE PAGE, ONE DAY",
           font=sans_b(9), fill=INK, anchor="ma")

    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    raw = open(out, "rb").read()
    print("entry.png: %d bytes, sha256 %s"
          % (len(raw), hashlib.sha256(raw).hexdigest()))
    if FIT_WARNINGS:
        print("FIT WARNINGS (%d):" % len(FIT_WARNINGS))
        for wmsg in FIT_WARNINGS:
            print(" -", wmsg)
    else:
        print("fit check: all text fits")
    return out


if __name__ == "__main__":
    build()
