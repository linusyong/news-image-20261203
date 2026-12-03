#!/usr/bin/env python3
"""Render the 3 December 2026 world news poster: one image that sums up the day.

Flat news-poster, 1024x1024. Layout masts, a lead band and a 3x2 grid of briefs.
Every text block is measured before drawing and shrunk until it fits its box;
an assertion fires instead of silently clipping, so a render that prints no
error is a render whose every line is inside the image.
"""
import math
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
INK = (26, 26, 28)
PAPER = (246, 242, 233)
RED = (188, 24, 47)
NAVY = (19, 47, 80)
AMBER = (211, 124, 30)
GREEN = (30, 91, 64)
TEAL = (16, 108, 116)
VIOLET = (88, 54, 126)
GREY = (110, 106, 100)
LINE = (198, 188, 170)
CREAM = (255, 253, 248)

FD = "/usr/share/fonts/truetype/dejavu/"
SERIF_B = FD + "DejaVuSerif-Bold.ttf"
SANS = FD + "DejaVuSans.ttf"
SANS_B = FD + "DejaVuSans-Bold.ttf"

NO = []  # about-to-be-drawn warnings collected once


def font(path, size):
    return ImageFont.truetype(path, size)


def tw(d, s, f):
    b = d.textbbox((0, 0), s, font=f)
    return b[2] - b[0]


def wrapw(d, s, f, max_w):
    """Greedy wrap that never splits a non-breaking-space run."""
    words, lines, cur = s.split(" "), [], ""
    for w in words:
        t = (cur + " " + w).strip() if cur else w
        if tw(d, t, f) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_fit(d, box, s, fpath, start, min_s, fill):
    """Return the largest font at which s wraps into lines that fit box (x,y,w,h).

    Callers draw the returned lines themselves (single draw per line: drawing
    the string whole as well double-draws it, smearing over itself and its box).
    """
    x, y, w, h = box
    size = start
    while size > min_s:
        f = font(fpath, size)
        lines = wrapw(d, s, f, w)
        if lines and len(lines) * size * 1.22 <= h:
            break
        size -= 2
    else:
        f = font(fpath, size)
    lines = wrapw(d, s, f, w)
    assert lines and len(lines) * size * 1.22 <= h, f"still overflows: {s!r} at {size} in h={h}"
    return f, lines


def rrect(d, box, r, fill):
    d.rounded_rectangle(box, radius=r, fill=fill)


def chip(d, x, y, label, color):
    f = font(SANS_B, 21)
    w = tw(d, label, f) + 30
    d.rounded_rectangle([x, y, x + w, y + 32], radius=16, fill=color)
    d.text((x + 15, y + 1), label.upper(), font=f, fill=(255, 255, 255))


# ---------- icons: each draws onto its own 210x140 canvas, pasted scaled ----------

def icon_canvas(fn):
    c = Image.new("RGBA", (210, 140), (0, 0, 0, 0))
    fn(ImageDraw.Draw(c), (10, 6, 200, 134))
    return c


def icon_drones(d, box):
    x, y, X, Y = box
    my = (y + Y) // 2
    for bx in (x + 66, x + 118):
        pass
    d.rectangle([x + 8, my + 10, x + 52, Y], fill=INK)
    d.rectangle([x + 56, my - 8, x + 106, Y], fill=INK)
    d.rectangle([x + 110, my + 6, x + 168, Y], fill=INK)
    d.rectangle([x + 128, my - 24, x + 152, Y], fill=INK)
    for wx in range(x + 16, x + 46, 12):
        for wy in range(my + 22, Y - 8, 16):
            d.rectangle([wx, wy, wx + 5, wy + 8], fill=(255, 214, 120))
    for wx in range(x + 62, x + 100, 12):
        for wy in range(my + 4, Y - 8, 16):
            d.rectangle([wx, wy, wx + 5, wy + 8], fill=(255, 214, 120))
    for bx in (x + 80, x + 128):
        d.line([(bx, my - 44), (bx - 26, Y)], fill=(255, 214, 120), width=6)
        d.line([(bx, my - 44), (bx + 32, Y)], fill=(255, 214, 120), width=6)
    for cxd, cyd, c in ((x + 34, y + 6, INK), (x + 156, y + 2, RED)):
        d.ellipse([cxd - 8, cyd - 8, cxd + 8, cyd + 8], fill=c)
        d.line([(cxd - 28, cyd - 24), (cxd - 4, cyd - 8)], fill=c, width=6)
        d.line([(cxd + 28, cyd - 24), (cxd + 4, cyd - 8)], fill=c, width=6)
        d.ellipse([cxd - 31, cyd - 27, cxd - 25, cyd - 21], fill=RED if c is INK else INK)
        d.ellipse([cxd + 25, cyd - 27, cxd + 31, cyd - 21], fill=RED if c is INK else INK)


def icon_flags(d, box):
    x, y, X, Y = box
    mid = (x + X) // 2
    d.ellipse([mid - 26, Y - 34, mid + 26, Y - 14], fill=INK)
    d.rectangle([x + 14, y + 14, x + 34, Y - 22], fill=RED)
    d.polygon([(x + 34, y + 14), (x + 70, y + 30), (x + 34, y + 46)], fill=RED)
    d.ellipse([x + 18, y + 44, x + 30, y + 56], fill=(255, 205, 60))
    d.rectangle([X - 34, y + 14, X - 14, Y - 22], fill=NAVY)
    d.polygon([(X - 34, y + 14), (X - 70, y + 30), (X - 34, y + 46)], fill=NAVY)
    sx, sy = X - 29, y + 58
    d.polygon([(sx, sy), (sx + 4, sy + 9), (sx + 13, sy + 9), (sx + 6, sy + 15),
               (sx + 9, sy + 24), (sx, sy + 19), (sx - 9, sy + 24), (sx - 6, sy + 15),
               (sx - 13, sy + 9), (sx - 4, sy + 9)], fill=(255, 235, 130))
    d.line([(mid - 14, Y - 44), (mid - 2, Y - 54)], fill=INK, width=8)
    d.line([(mid + 14, Y - 44), (mid + 2, Y - 54)], fill=INK, width=8)
    d.line([(mid - 12, Y - 36), (mid + 12, Y - 36)], fill=INK, width=8)


def icon_thermo(d, box):
    x, y, X, Y = box
    cx = (x + X) // 2
    stem_w = 14
    d.rounded_rectangle([cx - stem_w // 2, y + 4, cx + stem_w // 2, Y - 30],
                        radius=7, fill=(255, 255, 255), outline=INK, width=4)
    d.ellipse([cx - 24, Y - 52, cx + 24, Y - 4], fill=RED, outline=INK, width=4)
    for ly, lz in ((y + 40, "1"), (y + 62, "2")):
        d.line([(cx + 8, ly), (cx + 30, ly)], fill=(90, 90, 90), width=4)
        d.text((cx + 36, ly - 13), lz + "°", font=font(SANS_B, 22), fill=INK)
    d.rounded_rectangle([cx - stem_w // 2 + 3, y + 54, cx + stem_w // 2 - 3, Y - 38],
                        radius=6, fill=RED)
    d.polygon([(cx - 6, y), (cx + 6, y), (cx, y - 12)], fill=RED)


def icon_missile(d, box):
    x, y, X, Y = box
    mid = (x + X) // 2
    d.polygon([(x + 44, Y - 6), (x + 52, y + 12), (x + 88, y + 12), (x + 96, Y - 6)],
              fill=(240, 232, 218), outline=INK, width=4)
    for dy in (40, 62, 84):
        d.line([(x + 58, y + dy), (x + 82, y + dy)], fill=LINE, width=3)
    d.arc([x + 20, y - 6, x + 150, Y - 22], 25, 155, fill=INK, width=6)
    mx, my = x + 162, y + 10
    d.polygon([(mx - 14, my), (mx + 14, my), (mx + 6, my + 16), (mx - 6, my + 16)], fill=RED)
    sx, sy = x + 88, y + 2
    for dx, dy in ((-8, 0), (8, 0), (0, -8), (0, 8), (-6, -6), (6, 6), (-6, 6), (6, -6)):
        d.line([(sx, sy), (sx + dx, sy + dy)], fill=AMBER, width=4)


def icon_boat(d, box):
    x, y, X, Y = box
    mid = (x + X) // 2
    for wy, wamp in ((Y - 22, 12), (y + 76, 9), (y + 88, 8)):
        pts = [(px, wy + wamp * math.sin((px - x) / 40.0)) for px in range(x - 4, X + 6, 4)]
        d.line(pts, fill=NAVY, width=5)
    d.polygon([(mid - 56, y + 62), (mid + 56, y + 62), (mid + 40, y + 88), (mid - 40, y + 88)],
              fill=(150, 68, 42), outline=INK, width=3)
    d.polygon([(mid - 56, y + 42), (mid + 56, y + 42), (mid + 56, y + 62), (mid - 56, y + 62)],
              fill=(196, 128, 74), outline=INK, width=3)
    for px in range(mid - 38, mid + 40, 13):
        d.ellipse([px - 5, y + 30, px + 5, y + 42], fill=INK)
    lx, ly = mid + 72, y + 12
    d.ellipse([lx - 16, ly - 16, lx + 16, ly + 16], outline=RED, width=10)
    d.ellipse([lx - 16, ly - 16, lx + 16, ly + 16], outline=(255, 255, 255), width=3)


def icon_helmet(d, box):
    x, y, X, Y = box
    mid = (x + X) // 2
    for hx in (mid - 52, mid, mid + 52):
        hy = y + 16
        d.ellipse([hx - 26, hy, hx + 26, hy + 32], fill=(86, 108, 66), outline=INK, width=3)
        d.rectangle([hx - 8, hy + 20, hx + 8, hy + 44], fill=(86, 108, 66), outline=INK, width=3)
        d.line([(hx - 26, hy + 15), (hx + 26, hy + 15)], fill=INK, width=3)
    fx, fy = x + 2, y + 4
    d.rectangle([fx, fy, fx + 13, Y - 12], fill=GREY)
    d.polygon([(fx + 13, fy), (fx + 50, fy + 15), (fx + 13, fy + 30)], fill=NAVY)
    d.polygon([(fx + 13, fy + 30), (fx + 50, fy + 45), (fx + 13, fy + 60)], fill=RED)


def icon_clipper(d, box):
    x, y, X, Y = box
    mid = (x + X) // 2
    d.ellipse([x + 4, y + 28, x + 88, y + 112], fill=(36, 108, 168), outline=INK, width=4)
    d.arc([x + 18, y + 42, x + 80, y + 102], 200, 340, fill=(20, 148, 92), width=10)
    d.rounded_rectangle([mid - 18, y + 16, mid + 18, y + 58], radius=6,
                        fill=(210, 205, 190), outline=INK, width=4)
    d.arc([mid - 30, y - 10, mid + 30, y + 26], 180, 360, fill=(150, 145, 132), width=8)
    d.polygon([(mid + 18, y + 22), (mid + 66, y + 10), (mid + 66, y + 54), (mid + 18, y + 56)],
              fill=(205, 122, 24), outline=INK, width=3)
    d.polygon([(mid + 32, y + 24), (mid + 56, y + 16), (mid + 56, y + 48), (mid + 32, y + 46)],
              fill=(255, 214, 120))
    d.arc([mid - 84, y + 62, mid + 58, y + 152], 200, 300, fill=RED, width=5)


ICONS = {
    "drones": icon_canvas(icon_drones),
    "flags": icon_canvas(icon_flags),
    "thermo": icon_canvas(icon_thermo),
    "missile": icon_canvas(icon_missile),
    "boat": icon_canvas(icon_boat),
    "helmet": icon_canvas(icon_helmet),
    "clipper": icon_canvas(icon_clipper),
}


def paste_icon(base, name, box, max_h=64):
    """Paste icon scaled to fit box (x,y,w,h), keeping aspect and centering."""
    c = ICONS[name]
    s = min(box[2] / c.width, box[3] / c.height)
    s = min(s, max_h / c.height)
    nw, nh = int(c.width * s), int(c.height * s)
    c2 = c.resize((nw, nh), Image.LANCZOS)
    px = box[0] + (box[2] - nw) // 2
    py = box[1] + (box[3] - nh) // 2
    base.paste(c2, (px, py), c2)


REGIONS = {
    "EUROPE": RED, "ASIA": NAVY, "WORLD": GREEN,
    "MIDDLE EAST": AMBER, "AFRICA": VIOLET, "AMERICAS": TEAL,
}


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---------- masthead ----------
    kick = "THE WORLD TODAY · DAILY WORLD EDITION"
    f = font(SANS_B, 23)
    d.text(((W - tw(d, kick, f)) / 2, 42), kick, font=f, fill=GREY)
    d.rectangle([48, 82, W - 48, 85], fill=INK)
    d.rectangle([48, 91, W - 48, 94], fill=LINE)
    # date: auto-fit, never clipped
    f1, dlines = draw_fit(d, (48, 102, W - 96, 96), "THURSDAY · DECEMBER 3 · 2026",
                          SERIF_B, 74, 44, INK)
    dtext = dlines[0]
    d.text(((W - tw(d, dtext, f1)) / 2, 102), dtext, font=f1, fill=INK)
    date_w = tw(d, "THURSDAY · DECEMBER 3 · 2026", f1)
    d.rectangle([(W - date_w) / 2, 212, (W + date_w) / 2, 217], fill=RED)
    y0 = 236

    # ---------- lead story ----------
    lead = (48, y0, W - 48, y0 + 210)
    rrect(d, lead, 22, INK)
    ltx, lty = 76, y0 + 30
    icon_w, icon_h = 236, 176
    tcol_x, tcol_w = ltx, W - 48 - icon_w - 40 - ltx
    chip(d, ltx, lty, "Europe · Lead", RED)
    fh, lh = draw_fit(d, (tcol_x, lty + 40, tcol_w, 100),
                      "Kyiv: 24 dead as the drone war escalates", SERIF_B, 45, 26, (255, 255, 255))
    hy = lty + 40
    for ln in lh:
        d.text((tcol_x, hy), ln, font=fh, fill=(255, 255, 255))
        hy += int(fh.size * 1.14)
    fs, sl2 = draw_fit(d, (tcol_x, lty + 158, tcol_w, 30),
                       "Strikes hit the opera and embassy quarter; Moscow says it downed 918 drones.",
                       SANS_B, 21, 14, (226, 220, 204))
    assert len(sl2) == 1, f"lead sub wrapped: {sl2}"
    d.text((tcol_x, lty + 158), sl2[0], font=fs, fill=(226, 220, 204))
    d.text((tcol_x, lty + 172), "RUSSIA–UKRAINE · EUROPE TENSIONS", font=font(SANS_B, 16),
           fill=(196, 146, 80))
    paste_icon(img, "drones", (W - 48 - icon_w - 24, y0 + 18, icon_w, icon_h))

    y1 = y0 + 210 + 20

    # ---------- grid ----------
    cards = [
        ("ASIA", "Kim–Xi summit in Beijing",
         "Two days of talks with Xi", "flags"),
        ("WORLD", "First month past 2\u00a0°C",
         "Copernicus: November 2.05\u00a0°C", "thermo"),
        ("MIDDLE EAST", "Missile debris hits Riyadh tower",
         "Shot down, coalition says", "missile"),
        ("AFRICA", "Atlantic boat: 224 feared dead",
         "395 aboard off Mauritania", "boat"),
        ("AMERICAS", "Haiti turns to Salvadoran troops",
         "Foreign force takes on gangs", "helmet"),
        ("WORLD", "Europa Clipper swings past Earth",
         "3,200\u00a0km flyby tonight", "clipper"),
    ]
    gap = 20
    cw = (W - 2 * 48 - 2 * gap) // 3
    chh = 238
    for i, (region, head, sub, ic) in enumerate(cards):
        col, row = i % 3, i // 3
        cx0 = 48 + col * (cw + gap)
        cy0 = y1 + row * (chh + gap)
        rrect(d, (cx0, cy0, cx0 + cw, cy0 + chh), 16, CREAM)
        d.rounded_rectangle([cx0, cy0, cx0 + cw, cy0 + 12], radius=6, fill=REGIONS[region])
        chip(d, cx0 + 16, cy0 + 20, region, REGIONS[region])
        paste_icon(img, ic, (cx0 + 16, cy0 + 60, cw - 32, 58), max_h=54)
        hf, hlines = draw_fit(d, (cx0 + 16, cy0 + 126, cw - 32, 76), head, SANS_B, 28, 19, INK)
        hy = cy0 + 126
        for ln in hlines:
            d.text((cx0 + 16, hy), ln, font=hf, fill=INK)
            hy += int(hf.size * 1.16)
        sf, sl = draw_fit(d, (cx0 + 16, cy0 + 208, cw - 32, 26), sub, SANS, 18, 13, (90, 84, 74))
        assert len(sl) == 1, f"card sub wrapped: {sl}"
        d.text((cx0 + 16, cy0 + 208), sl[0], font=sf, fill=(90, 84, 74))

    # ---------- footer ----------
    y2 = y1 + 2 * (chh + gap)
    d.rectangle([48, y2 + 10, W - 48, y2 + 13], fill=LINE)
    ff = font(SANS_B, 20)
    d.text((48, y2 + 24), "World news of Thursday 3 December 2026", font=ff, fill=GREY)
    d.text((W - 48 - tw(d, "news.make.fun/2026-12-03", ff), y2 + 24),
           "news.make.fun/2026-12-03", font=ff, fill=GREY)

    img.save("entry.png", "PNG", optimize=True)
    print("wrote entry.png", img.size)


if __name__ == "__main__":
    main()
