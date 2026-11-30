#!/usr/bin/env python3
"""Render the 29 November 2026 world-news poster (1024x1024 PNG) from stories.json.

v2: every scene is an illustration (assets/, one per story, each its own
composition and palette in one flat vector editorial style), pasted into its
frame. Layout, map, numbers and all 31 stories are unchanged from v1.
"""
import json
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

ASSETS = os.path.join(HERE, "assets")
# One illustration per scene, each its own composition and palette.
_SCENE_FILES = {
    "ballot": "hero_spain.png",
    "strait": "hero_hormuz.png",
    "parliament": "hero_kyiv.png",
    "nuclear": "med_taiwan.png",
    "court": "med_melbourne.png",
    "quake": "med_kamchatka.png",
    "city_fire": "med_ukraine.png",
    "desert": "med_pakistan.png",
    "snow": "med_swiss.png",
    "market": "med_blackfriday.png",
    "rocket": "med_cygnus.png",
    "village": "med_myanmar.png",
    "storm": "med_argos.png",
}
# Cygnus art is 2736x912; the rocket runs nose cone (y~71) to flame
# tip (y~709). Trim the empty sky above and the ground below so a
# contain-fit keeps the whole rocket inside the wide, short mid strip.
_ROCKET_CROP = (0, 55, 2736, 725)
_IMG_CACHE = {}


def _load_scene(name):
    if name not in _IMG_CACHE:
        _IMG_CACHE[name] = Image.open(
            os.path.join(ASSETS, _SCENE_FILES[name])).convert("RGB")
    return _IMG_CACHE[name]

# ---------------------------------------------------------------- palette
PAPER = (251, 245, 233)
PAPER2 = (246, 238, 220)
INK = (26, 26, 26)
INK_SOFT = (74, 68, 60)
RED = (193, 39, 45)
RED_DK = (150, 26, 32)
BLUE = (31, 78, 121)
TEAL = (14, 124, 123)
GOLD = (233, 164, 38)
CREAM = (255, 250, 238)
RULE = (26, 26, 26)
HAIR = (178, 168, 152)

# ---------------------------------------------------------------- fonts
FD = "/usr/share/fonts/truetype/dejavu"
FN = "/usr/share/fonts/truetype/noto"


def font(path, size):
    return ImageFont.truetype(path, size)


SERIF = os.path.join(FD, "DejaVuSerif.ttf")
SERIF_B = os.path.join(FD, "DejaVuSerif-Bold.ttf")
SANS = os.path.join(FD, "DejaVuSans.ttf")
SANS_B = os.path.join(FD, "DejaVuSans-Bold.ttf")
SANS_XB = os.path.join(FN, "NotoSans-Black.ttf")
SANS_SB = os.path.join(FN, "NotoSans-Bold.ttf")


def F_SERIF_B(s):
    return font(SERIF_B, s)


def F_SERIF(s):
    return font(SERIF, s)


def F_B(s):
    return font(SANS_B, s)


def F_R(s):
    return font(SANS, s)


def F_XB(s):
    return font(SANS_XB, s)


# ---------------------------------------------------------------- text helpers
def text_w(draw, s, fnt):
    return draw.textlength(s, font=fnt)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, text, fnt, x, y, max_w, fill, leading=None, max_lines=None,
                 align="left"):
    lines = wrap(draw, text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading if leading is not None else int(fnt.size * 1.22)
    for i, ln in enumerate(lines):
        if align == "center":
            lx = x + (max_w - draw.textlength(ln, font=fnt)) / 2
        else:
            lx = x
        draw.text((lx, y + i * lh), ln, font=fnt, fill=fill)
    return y + len(lines) * lh


def fit_text(draw, text, fnt, max_w, min_size=8):
    """Shrink font until text fits (for one-line labels)."""
    size = fnt.size
    while size > min_size and draw.textlength(text, font=fnt) > max_w:
        size -= 1
        fnt = ImageFont.truetype(fnt.path, size)
    return fnt


# ---------------------------------------------------------------- scenes
# Scenes are illustrations now (assets/, one per story). The old
# code-drawn painters were removed; paint_scene() pastes the art.




















def paint_scene(img, draw, name, box):
    """Paste one illustration into the scene box, cover-cropped so the
    frame is filled edge to edge; the subject sits in the centre band of
    every illustration, so the crop keeps it in view at any box shape.
    Exception: the rocket runs almost the full height of its art, so a
    centre cover-crop to this wide, short strip would cut its nose cone
    off; it is contain-fitted instead, over a blurred cover of the
    same art, so the whole rocket stays in view."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    src = _load_scene(name)
    if name == "rocket":
        src = src.crop(_ROCKET_CROP)
        bg = src.resize((w, h), Image.LANCZOS).filter(
            ImageFilter.GaussianBlur(3))
        img.paste(bg, (x0, y0))
        scale = min(w / src.width, h / src.height)
        nw = max(1, int(src.width * scale))
        nh = max(1, int(src.height * scale))
        img.paste(src.resize((nw, nh), Image.LANCZOS),
                  (x0 + (w - nw) // 2, y0 + (h - nh) // 2))
        draw.rectangle(box, outline=INK, width=1)
        return
    sw, sh = src.size
    target = w / h
    if sw / sh > target:  # too wide: trim the sides
        cw = int(sh * target)
        x = (sw - cw) // 2
        src = src.crop((x, 0, x + cw, sh))
    else:  # too tall: trim top and bottom
        ch = int(sw / target)
        y = (sh - ch) // 2
        src = src.crop((0, y, sw, y + ch))
    img.paste(src.resize((w, h), Image.LANCZOS), (x0, y0))
    draw.rectangle(box, outline=INK, width=1)

# ---------------------------------------------------------------- world map
def load_land():
    with open(os.path.join(HERE, "land-110m.geojson"), encoding="utf-8") as fh:
        gj = json.load(fh)
    polys = []
    for feat in gj["features"]:
        geom = feat["geometry"]
        if geom["type"] == "Polygon":
            polys.append(geom["coordinates"])
        elif geom["type"] == "MultiPolygon":
            polys.extend(geom["coordinates"])
    return polys


def draw_map(draw, box, dots):
    """Equirectangular world map; dots = [(lon, lat, label, color)]."""
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(188, 216, 230))
    # graticule
    for lon in range(-150, 181, 30):
        gx = x0 + (lon + 180) / 360 * (x1 - x0)
        draw.line([(gx, y0), (gx, y1)], fill=(205, 226, 238), width=1)
    for lat in (-60, -30, 0, 30, 60):
        gy = y0 + (90 - lat) / 150 * (y1 - y0)
        draw.line([(x0, gy), (x1, gy)], fill=(205, 226, 238), width=1)
    # land (lat cropped to +84..-58)
    for poly in load_land():
        for ring in poly:
            pts = []
            for lon, lat in ring:
                if lat > 84 or lat < -58:
                    continue
                px = x0 + (lon + 180) / 360 * (x1 - x0)
                py = y0 + (90 - lat) / 150 * (y1 - y0)
                pts.append((px, py))
            if len(pts) >= 3:
                draw.polygon(pts, fill=(238, 222, 182),
                             outline=(176, 158, 122))
    # dots: numbered red dots for the mains, plain blue dots for the mids
    for lon, lat, label, color in dots:
        px = x0 + (lon + 180) / 360 * (x1 - x0)
        py = y0 + (90 - lat) / 150 * (y1 - y0)
        if label:
            r = 9
            draw.ellipse([px - r, py - r, px + r, py + r], fill=color,
                         outline=(255, 255, 255), width=2)
            f = F_B(11)
            tw = draw.textlength(label, font=f)
            draw.text((px - tw / 2, py - 7), label, font=f,
                      fill=(255, 255, 255))
        else:
            r = 6
            draw.ellipse([px - r, py - r, px + r, py + r], fill=color,
                         outline=(255, 255, 255), width=2)
    draw.rectangle(box, outline=INK, width=1)


# ---------------------------------------------------------------- layout
M = 24           # page margin
CW = W - 2 * M   # 976 content width
GAP = 6


def rule(draw, y, w=2, color=RULE):
    draw.line([(M, y), (M + CW, y)], fill=color, width=w)


def kicker_tag(draw, x, y, text, fill=RED):
    f = F_B(10)
    draw.text((x, y), text.upper(), font=f, fill=fill)
    return draw.textlength(text, font=f)


def card_frame(draw, box, fill=PAPER2):
    draw.rectangle(box, fill=fill, outline=INK, width=1)


def render(data):
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mains = data["mains"]
    mids = data["mids"]
    also = data["also"]
    y = 20

    # ---- top kicker line
    f_kick = F_B(10)
    d.text((M, y), "ONE DAY  •  ONE PAGE  •  THE WORLD IN PICTURES",
           font=f_kick, fill=INK_SOFT)
    right = "SUNDAY EDITION  •  No. 334"
    d.text((M + CW - d.textlength(right, font=f_kick), y), right,
           font=f_kick, fill=INK_SOFT)
    y += 16

    # ---- nameplate
    name = "THE WORLD TODAY"
    f_name = F_SERIF_B(52)
    nw = d.textlength(name, font=f_name)
    d.text(((W - nw) / 2, y), name, font=f_name, fill=INK)
    y += 62
    # red rule under nameplate
    d.line([(M, y), (M + CW, y)], fill=RED, width=3)
    y += 8

    # ---- big date line (spacing lesson: ~10px above, ~8px below)
    f_date = F_XB(30)
    date = "SUNDAY, NOVEMBER 29, 2026"
    dw = d.textlength(date, font=f_date)
    d.text(((W - dw) / 2, y), date, font=f_date, fill=RED_DK)
    y += 36
    rule(d, y, w=1, color=HAIR)
    y += 6

    # ---- number strip + UTC timeline
    f_strip = F_B(12)
    left = "%d STORIES  •  %d SCENES  •  1 WORLD MAP  •  DATE-CHECKED" % (
        len(mains) + len(mids) + len(also),
        len(mains) + len(mids))
    d.text((M, y), left, font=f_strip, fill=INK)
    tl = data.get("timeline", [])
    tx = M + CW
    f_tl = F_B(10)
    for item in reversed(tl):
        lab = "%s %s" % (item["utc"], item["label"])
        tw = d.textlength(lab, font=f_tl)
        tx -= tw
        d.text((tx, y + 1), lab, font=f_tl, fill=BLUE)
        tx -= 14
    y += 20
    rule(d, y, w=2)
    y += GAP

    # ---- hero (main 1): scene left, text right
    hero_h = 150
    hb = (M, y, M + CW, y + hero_h)
    card_frame(d, hb, fill=CREAM)
    scene_w = 560
    paint_scene(img, d, mains[0]["scene"], (M + 1, y + 1, M + scene_w, y + hero_h - 1))
    tx = M + scene_w + 16
    tw = M + CW - 14 - tx
    kicker_tag(d, tx, y + 10, "1  •  " + mains[0]["place"])
    yy = draw_wrapped(d, mains[0]["headline"], F_SERIF_B(24), tx, y + 26, tw,
                      INK, leading=27, max_lines=2)
    yy = draw_wrapped(d, mains[0]["deck"], F_R(13), tx, yy + 6, tw, INK_SOFT,
                      leading=16, max_lines=2)
    d.text((tx, y + hero_h - 22), mains[0]["source"], font=F_B(10), fill=HAIR)
    y += hero_h + GAP

    # ---- mains 2 & 3 side by side
    mh = 124
    mw = (CW - GAP) // 2
    for i, m in enumerate(mains[1:]):
        x = M + i * (mw + GAP)
        card_frame(d, (x, y, x + mw, y + mh), fill=CREAM)
        sw = 150
        paint_scene(img, d, m["scene"], (x + 1, y + 1, x + sw, y + mh - 1))
        tx = x + sw + 12
        tw = mw - 10 - (sw + 12)
        kicker_tag(d, tx, y + 8, "%d  •  %s" % (i + 2, m["place"]))
        yy = draw_wrapped(d, m["headline"], F_SERIF_B(18), tx, y + 24, tw, INK,
                          leading=20, max_lines=2)
        draw_wrapped(d, m["deck"], F_R(11), tx, yy + 4, tw, INK_SOFT,
                     leading=14, max_lines=2)
        d.text((tx, y + mh - 16), m["source"], font=F_B(9), fill=HAIR)
    y += mh + GAP

    # ---- map row: big map + numbers box
    map_h = 138
    map_w = 480
    dots = []
    for i, m in enumerate(mains):
        dots.append((m["lon"], m["lat"], str(i + 1), RED))
    for i, m in enumerate(mids):
        dots.append((m["lon"], m["lat"], None, BLUE))
    draw_map(d, (M, y, M + map_w, y + map_h), dots)
    # numbers box
    nx = M + map_w + GAP
    nw = M + CW - nx
    card_frame(d, (nx, y, nx + nw, y + map_h), fill=(26, 26, 26))
    d.text((nx + 14, y + 10), "THE DAY IN NUMBERS", font=F_B(11), fill=GOLD)
    nums = data["numbers"]
    nh = (map_h - 34) // 2
    for i, n in enumerate(nums[:4]):
        cx = nx + 14 + (i % 2) * (nw // 2)
        cy = y + 32 + (i // 2) * nh
        d.text((cx, cy), n["big"], font=F_XB(24), fill=(255, 250, 238))
        draw_wrapped(d, n["label"], F_R(10.5), cx, cy + 28, nw // 2 - 24,
                     (200, 194, 182), leading=13, max_lines=2)
    y += map_h + GAP

    # ---- mid cards: 2 rows x 5
    mc_w = (CW - 4 * GAP) // 5
    mc_h = 116
    for row in range(2):
        for col in range(5):
            i = row * 5 + col
            if i >= len(mids):
                break
            m = mids[i]
            x = M + col * (mc_w + GAP)
            yy0 = y + row * (mc_h + GAP)
            card_frame(d, (x, yy0, x + mc_w, yy0 + mc_h), fill=CREAM)
            paint_scene(img, d, m["scene"], (x + 1, yy0 + 1, x + mc_w - 1, yy0 + 42))
            # number chip on the scene
            chip = str(i + 4)
            d.ellipse([x + 6, yy0 + 6, x + 22, yy0 + 22], fill=RED)
            cf = F_B(11)
            cw = d.textlength(chip, font=cf)
            d.text((x + 14 - cw / 2, yy0 + 7), chip, font=cf,
                   fill=(255, 255, 255))
            tx = x + 8
            tw = mc_w - 16
            kicker_tag(d, tx, yy0 + 46, m["place"])
            yy = draw_wrapped(d, m["headline"], F_B(13.5), tx, yy0 + 58, tw, INK,
                              leading=15, max_lines=2)
            draw_wrapped(d, m["deck"], F_R(10), tx, yy + 1, tw, INK_SOFT,
                         leading=12, max_lines=2)
    y += 2 * mc_h + GAP + GAP

    # ---- ALSO: 3 columns x 6
    f_also_h = F_B(12)
    d.text((M, y), "ALSO  •  IN BRIEF", font=f_also_h, fill=INK)
    d.text((M + CW - d.textlength("14–31", font=f_also_h), y), "14–31",
           font=f_also_h, fill=HAIR)
    y += 17
    col_w = (CW - 2 * 14) // 3
    f_also = F_R(11)
    for col in range(3):
        for r in range(6):
            i = col * 6 + r
            if i >= len(also):
                break
            a = also[i]
            ax = M + col * (col_w + 14)
            ay = y + r * 14
            d.rectangle([ax, ay + 3, ax + 6, ay + 9], fill=RED)
            draw_wrapped(d, a, f_also, ax + 10, ay, col_w - 10, INK,
                         leading=13, max_lines=1)
    y += 6 * 14 + GAP

    # ---- footer: DATE CHECK box, loosened rows, gap to bottom edge
    rule(d, y, w=1, color=HAIR)
    y += 7
    f_foot = F_B(11)
    d.text((M, y), "DATE CHECK — Every story on this page happened, or was first "
                   "reported, on Sunday 29 November 2026.",
           font=f_foot, fill=INK)
    y += 15
    d.text((M, y), "Dates and figures verified against the original reports; "
                   "full sources in stories.json.  •  THE WORLD TODAY",
           font=F_R(10.5), fill=INK_SOFT)
    y += 14
    d.text((M, y), "31 stories from wire and newspaper reports around the world.",
           font=F_R(10.5), fill=INK_SOFT)
    y += 14
    print("layout: final y =", y, "page height =", H, "bottom margin =", H - y)
    return img


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)
    img = render(data)
    out = os.path.join(HERE, "entry.png")
    img.save(out, optimize=True)
    print("wrote", out, img.size,
          os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
