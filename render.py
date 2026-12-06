#!/usr/bin/env python3
"""Draw the Sunday 6 December 2026 front page (offline artwork step).

This script is run once by the author with Pillow available; it
writes entry.png next to itself. The shipped entrypoint main.py
needs no Pillow: it delivers that PNG unchanged. All news text is
baked in below; nothing is fetched at build time.

Layout: a cream broadsheet page. Masthead, one lead story with a
drawn night scene on the left, a two-story rail on the right,
three columns along the bottom, an "also today" band and a
sources footer. Every story names its source and the date
6 December 2026.
"""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 40
RIGHT = W - MARGIN

CREAM = (247, 243, 233)
INK = (26, 24, 22)
CRIMSON = (179, 32, 44)
NAVY = (31, 58, 95)
GOLD = (198, 145, 32)
GRAY = (96, 92, 84)
RULE = (60, 56, 50)
CARD = (255, 253, 247)
CARD_LINE = (205, 198, 182)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"

img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img, "RGBA")


def text_w(s, f):
    return d.textlength(s, font=f)


def wrap(s, f, max_w):
    lines, cur = [], ""
    for word in s.split():
        trial = word if not cur else cur + " " + word
        if text_w(trial, f) <= max_w:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def block(x, y, s, f, max_w, fill=INK, leading=1.28, align="left"):
    """Draw wrapped text; return the y just below the last line."""
    step = int(f.size * leading)
    for line in wrap(s, f, max_w):
        lx = x
        if align == "center":
            lx = x + (max_w - text_w(line, f)) / 2
        d.text((lx, y), line, font=f, fill=fill)
        y += step
    return y


def kicker(x, y, s, color=CRIMSON):
    f = font(SANS_B, 15)
    d.text((x, y), s, font=f, fill=color)
    return y + 22


def source_line(x, y, s, max_w):
    f = font(SANS, 13)
    return block(x, y, s, f, max_w, fill=GRAY, leading=1.25)


def hrule(y, color=RULE, width=2, x0=MARGIN, x1=RIGHT):
    d.line([(x0, y), (x1, y)], fill=color, width=width)


# ---------------------------------------------------------------- masthead
hrule(30, width=3)
mast = font(SERIF_B, 56)
title = "THE SUNDAY WORLD"
d.text(((W - text_w(title, mast)) / 2, 44), title, font=mast, fill=INK)
sub = "Sunday, 6 December 2026  ·  World news in one page  ·  All times UTC"
block(MARGIN, 116, sub, font(SANS, 17), RIGHT - MARGIN, fill=GRAY,
      align="center")
hrule(148, width=4)
hrule(156, width=1)

# ---------------------------------------------------------------- lead scene
def tanker(cx, base_y, scale, hull):
    """One flat tanker silhouette centred at cx, waterline base_y."""
    w = int(150 * scale)
    h = int(26 * scale)
    d.polygon([(cx - w // 2, base_y - h), (cx + w // 2, base_y - h),
               (cx + w // 2 - 18, base_y), (cx - w // 2 + 18, base_y)],
              fill=hull)
    d.rectangle([cx - w // 2 + 8, base_y - h - int(22 * scale),
                 cx - w // 2 + int(34 * scale), base_y - h], fill=hull)
    for i in range(3):
        tx = cx - int(28 * scale) + i * int(34 * scale)
        d.rectangle([tx, base_y - h - int(10 * scale),
                     tx + int(22 * scale), base_y - h], fill=hull)


def lead_scene(x, y, w, h):
    # night sky bands, sea, moon
    for i in range(h):
        t = i / h
        if t < 0.62:
            c = (int(16 + 26 * t), int(30 + 30 * t), int(58 + 34 * t))
        else:
            c = (14, 44, 66)
        d.line([(x, y + i), (x + w, y + i)], fill=c)
    d.ellipse([x + w - 92, y + 18, x + w - 52, y + 58], fill=(240, 234, 200))
    sea_y = y + int(h * 0.72)
    for i in range(4):
        yy = sea_y + 10 + i * 8
        d.line([(x + 14 + (i % 3) * 30, yy), (x + w - 30 - (i % 2) * 44, yy)],
               fill=(70, 120, 150), width=2)
    dark = (16, 22, 34)
    tanker(x + 150, sea_y + 16, 1.15, dark)
    tanker(x + 420, sea_y + 20, 1.35, dark)
    # lit portholes so the hulls read as ships, not blobs
    for hx in range(x + 96, x + 216, 18):
        d.ellipse([hx, sea_y + 2, hx + 5, sea_y + 7], fill=(250, 220, 140))
    for hx in range(x + 340, x + 500, 20):
        d.ellipse([hx, sea_y + 5, hx + 5, sea_y + 10], fill=(250, 220, 140))
    # transfer hose + flame between the two hulls
    d.line([(x + 225, sea_y - 6), (x + 330, sea_y - 2)], fill=(200, 200, 200),
           width=3)
    fx, fy = x + 282, sea_y - 2
    d.ellipse([fx - 52, fy + 12, fx + 52, fy + 30], fill=(240, 140, 32, 110))
    for s, c in [(1.0, (214, 74, 28)), (0.66, (240, 140, 32)),
                 (0.36, (252, 205, 84))]:
        d.polygon([(fx - 30 * s, fy + 6), (fx - 16 * s, fy - 18 * s),
                   (fx - 6 * s, fy - 44 * s), (fx + 4 * s, fy - 58 * s),
                   (fx + 12 * s, fy - 30 * s), (fx + 20 * s, fy - 16 * s),
                   (fx + 30 * s, fy + 6)], fill=c)
    for i, (sx, sy, r) in enumerate([(8, -50, 12), (24, -64, 15),
                                     (44, -74, 17)]):
        d.ellipse([fx + sx - r, fy + sy - r, fx + sx + r, fy + sy + r],
                  fill=(178, 175, 166, 210 - i * 40))
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=2)


# ---------------------------------------------------------------- lead story
LX, LW = MARGIN, 596
y = kicker(LX, 172, "MIDDLE EAST · LEAD STORY")
y = block(LX, y + 2, "Five tankers ablaze near Hormuz, Iran says",
          font(SERIF_B, 37), LW, leading=1.12)
y += 7
lead_scene(LX, y, LW, 146)
y += 146 + 9
y = block(LX, y, "Ship-to-ship oil transfer east of the Strait of Hormuz "
                 "(illustration).", font(SANS, 12), LW, fill=GRAY)
y += 6
y = block(LX, y,
          "Iran's Revolutionary Guards said five \"violating\" tankers "
          "exploded and caught fire east of the Strait of Hormuz during "
          "ship-to-ship oil transfers. Britain's UKMTO reported separate "
          "strikes off Fujairah; the claims are unverified.",
          font(SANS, 16), LW, leading=1.3)
y += 6
lead_end = source_line(LX, y,
                       "Sources: Al Jazeera · CGTN (01:09 UTC) — 6 Dec 2026",
                       LW)

# ---------------------------------------------------------------- right rail
RX, RW = 664, RIGHT - 664


def courthouse(x, y):
    d.polygon([(x, y + 12), (x + 18, y), (x + 36, y + 12)], fill=NAVY)
    for i in range(3):
        cx = x + 4 + i * 12
        d.rectangle([cx, y + 15, cx + 5, y + 32], fill=NAVY)
    d.rectangle([x, y + 34, x + 36, y + 38], fill=NAVY)


def bolt(x, y):
    d.ellipse([x, y, x + 36, y + 36], outline=GOLD, width=3)
    d.polygon([(x + 21, y + 6), (x + 12, y + 20), (x + 18, y + 20),
               (x + 15, y + 30), (x + 25, y + 16), (x + 19, y + 16)],
              fill=GOLD)


def rail_story(y, kick, head, body, src, icon):
    icon(RIGHT - 38, y)
    y = kicker(RX, y, kick, color=NAVY)
    y = block(RX, y + 2, head, font(SERIF_B, 21), RW - 44, leading=1.16)
    y += 4
    y = block(RX, y, body, font(SANS, 14), RW, leading=1.28)
    y += 5
    return source_line(RX, y, src, RW)


ry = rail_story(
    172, "AMERICAS",
    "First U.S. military execution since 1961",
    "A firing squad executed former Army major Nidal Hasan at Fort "
    "Hood, Texas (pronounced dead 19:17 GMT Saturday, Sunday in "
    "Asia) — the first U.S. military execution since 1961, first "
    "firing squad since 1945. Hasan killed 13 people in 2009.",
    "Source: Al Jazeera — 6 Dec 2026", courthouse)
ry += 12
hrule(ry, color=CARD_LINE, width=1, x0=RX, x1=RIGHT)
ry = rail_story(
    ry + 10, "EUROPE",
    "Zaporizhzhia plant back on the grid",
    "Europe's largest nuclear plant reconnected to Ukraine's grid "
    "at 15:46 UTC Saturday after 10 days on diesel generators, "
    "under the ninth IAEA-brokered ceasefire.",
    "Sources: Ukrinform · IAEA — 6 Dec 2026", bolt)

# vertical divider between lead and rail
d.line([(648, 172), (648, 566)], fill=CARD_LINE, width=1)
hrule(580, width=2)

# ---------------------------------------------------------------- bottom row
COLS = [(MARGIN, 300), (362, 300), (684, 300)]


def column(x, w, kick, head, body, src, extra=None):
    y = kicker(x, 596, kick, color=NAVY)
    y = block(x, y + 2, head, font(SERIF_B, 21), w, leading=1.18)
    y += 5
    y = block(x, y, body, font(SANS, 15), w, leading=1.3)
    if extra:
        y = extra(x, y + 8, w)
    y += 6
    return source_line(x, y, src, w)


def tunnel_icon(x, y, w):
    cx = x + 26
    d.pieslice([cx - 24, y, cx + 24, y + 40], 180, 360, fill=(70, 64, 58))
    d.rectangle([cx - 24, y + 20, cx + 24, y + 30], fill=(70, 64, 58))
    d.polygon([(cx - 6, y + 30), (cx + 6, y + 30), (cx + 12, y + 42),
               (cx - 12, y + 42)], fill=(120, 114, 104))
    d.text((cx + 34, y + 8), "58 vehicles trapped", font=font(SANS_B, 13),
           fill=CRIMSON)
    return y + 44


def vote_bars(x, y, w):
    rows = [("Barrow (NPP)", 38.1, NAVY), ("Darboe (UDP)", 26.6, CRIMSON),
            ("Bensouda (UNITE)", 24.5, GOLD)]
    f = font(SANS, 12)
    for name, pct, c in rows:
        d.text((x, y), name, font=f, fill=INK)
        bw = int((w - 58) * pct / 40.0)
        d.rectangle([x, y + 14, x + bw, y + 23], fill=c)
        d.text((x + bw + 6, y + 12), f"{pct:.1f}%", font=font(SANS_B, 12),
               fill=INK)
        y += 26
    d.text((x, y), "First 4 of 53 constituencies (IEC)",
           font=font(SANS, 11), fill=GRAY)
    return y + 14


def chess_icon(x, y, w):
    s = 13
    for r in range(2):
        for c in range(2):
            fill = INK if (r + c) % 2 == 0 else CARD
            d.rectangle([x + c * s, y + r * s, x + (c + 1) * s,
                         y + (r + 1) * s], fill=fill, outline=RULE)
    d.text((x + 34, y + 2), "Game 10 today, 14:00 UTC, Geneva",
           font=font(SANS_B, 12), fill=INK)
    d.text((x + 34, y + 18), "Sindarov leads Gukesh 5.5–3.5",
           font=font(SANS, 12), fill=GRAY)
    return y + 32


ends = []
ends.append(column(*COLS[0], "ASIA",
       "Five held after tunnel fire kills 26",
       "Fujian police held five people, including both drivers, "
       "after a burning truck trapped 58 vehicles in the Jikeng "
       "tunnel on the Shenyang–Haikou expressway. Twenty-six bus "
       "passengers died and 10 people were injured.",
       "Source: CGTN (01:36 UTC) — 6 Dec 2026", extra=tunnel_icon))
ends.append(column(*COLS[1], "AFRICA",
       "Barrow leads early Gambia count",
       "President Adama Barrow led the first four of 53 "
       "constituencies declared, ahead of Darboe and Bensouda, as "
       "he seeks a third term.",
       "Source: GambianNews (03:02 GMT) — 6 Dec 2026", extra=vote_bars))
ends.append(column(*COLS[2], "SPORT",
       "Celtic top again; chess decider looms",
       "Celtic beat St Johnstone 5–1 with five second-half goals to "
       "retake top spot in the Scottish Premiership. In Geneva, "
       "champion Gukesh, with White, must beat Sindarov in Game 10.",
       "Sources: Press Association · Chess.com — 6 Dec 2026",
       extra=chess_icon))
assert lead_end < 578 and ry < 578 and max(ends) < 894, (lead_end, ry, ends)

for vx in (346, 668):
    d.line([(vx, 596), (vx, 884)], fill=CARD_LINE, width=1)

# ---------------------------------------------------------------- ticker
TY = 900
d.rectangle([MARGIN, TY, RIGHT, TY + 44], fill=NAVY)
block(MARGIN + 14, TY + 6,
      "ALSO TODAY:  Pakistan mine attack kills 8, Barrick suspends Reko "
      "Diq work  ·  Australia braces for 44–45°C heat  ·  Israel seeks "
      "emergency UN Security Council meeting on Syria",
      font(SANS, 13), RIGHT - MARGIN - 28, fill=(255, 255, 255),
      leading=1.3)

# ---------------------------------------------------------------- footer
block(MARGIN, 962,
      "Sources: Al Jazeera · CGTN · Ukrinform · IAEA · GambianNews · "
      "Press Association · Chess.com — stories as reported on "
      "Sunday 6 December 2026 (UTC).",
      font(SANS, 12), RIGHT - MARGIN, fill=GRAY, align="center")
hrule(1000, width=1)

out = Path(__file__).resolve().parent / "entry.png"
img.save(out, format="PNG", optimize=True)
print(f"wrote {out} {img.size} lead_end={lead_end} rail_end={ry}")
