#!/usr/bin/env python3
"""Draw the 6 December 2026 world-news front page (1024x1024 PNG).

Every pixel is drawn here from code with Pillow: no downloaded images, no
network. Run: python3 draw.py  ->  writes entry.png beside this file.
Deterministic: fixed layout, fixed fonts, no timestamps, no randomness.

Stories are real news reported on Sunday 6 December 2026 (UTC), each card
naming its source and the date 6 December 2026:
  LEAD  Tunnel fire kills 26 in Fujian, China ......... CCTV / Xinhua / AFP
  1     Gunmen kill 8 at Barrick's Reko Diq mine ....... CNN / AP
  2     US F-16 crashes near Strait of Hormuz .......... US Central Command
  3     Trump names Mike Waltz press secretary ......... AP
  4     China water-cannons Philippine vessel .......... Philippine Coast Guard
  5     Gukesh draws Game 8, World Chess C'ship ........ FIDE / The Daily Jagran
  6     Henna joins UNESCO heritage list ............... UNESCO
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 234)      # warm newsprint
INK = (20, 33, 61)           # deep navy ink
RED = (178, 34, 34)          # headline red
CARD = (255, 255, 255)       # card white
MUTED = (90, 96, 110)        # grey-blue for summaries
LINE = (20, 33, 61)
ACCENTS = [
    (200, 40, 60),    # pakistan crimson
    (31, 120, 180),   # hormuz blue
    (120, 72, 160),   # washington purple
    (0, 130, 140),    # south china sea teal
    (46, 125, 90),    # chess green
    (242, 153, 0),    # henna gold
]

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
SANS_REG = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    """Greedy word wrap to pixel width; returns list of lines."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ icons
def icon_mine(d, x, y, s, accent):
    # mountain + mine-shaft arch + gold nugget
    d.polygon([(x, y + s), (x + s / 2, y + 6), (x + s, y + s)], fill=(90, 96, 110))
    d.polygon([(x + s * 0.28, y + s), (x + s / 2, y + s * 0.42),
               (x + s * 0.72, y + s)], fill=(20, 33, 61))
    d.ellipse([x + s / 2 - 9, y + s * 0.58, x + s / 2 + 9, y + s * 0.58 + 18],
              fill=(242, 153, 0))


def icon_plane(d, x, y, s, accent):
    cx, cy = x + s / 2, y + s / 2 + 4
    d.polygon([(x + 4, cy + 4), (x + s - 16, cy - 10), (x + s - 2, cy - 2),
               (x + s - 16, cy + 10), (x + 4, cy + 12)], fill=accent)
    d.polygon([(x + s * 0.38, cy), (x + s * 0.56, cy - 30),
               (x + s * 0.66, cy - 30), (x + s * 0.56, cy)], fill=accent)
    d.polygon([(x + 6, cy), (x + 20, cy - 24), (x + 30, cy - 24),
               (x + 26, cy)], fill=accent)
    for i in range(3):
        d.ellipse([x + 24 + i * 13, cy - 5, x + 31 + i * 13, cy + 2],
                  fill=(255, 255, 255))


def icon_flag(d, x, y, s, accent):
    # US flag on a pole
    d.line([x + 10, y + 4, x + 10, y + s - 4], fill=INK, width=4)
    for i in range(7):
        yy = y + 10 + i * 8
        d.rectangle([x + 12, yy, x + s - 4, yy + 4],
                    fill=(178, 34, 34) if i % 2 == 0 else (255, 255, 255))
    d.rectangle([x + 12, y + 10, x + 12 + 30, y + 34], fill=(20, 33, 61))
    for r in range(2):
        for c in range(3):
            d.ellipse([x + 17 + c * 8, y + 15 + r * 8,
                       x + 21 + c * 8, y + 19 + r * 8], fill=(255, 255, 255))


def icon_waves(d, x, y, s, accent):
    # three waves + spray
    for i, yy in enumerate([y + 22, y + 40, y + 58]):
        d.arc([x + 4, yy, x + s - 4, yy + 26], start=180, end=360,
              fill=accent, width=6)
    for cx, cy, r in [(x + s - 12, y + 12, 4), (x + s - 24, y + 6, 3),
                      (x + s - 4, y + 22, 3)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=accent)


def icon_chess(d, x, y, s, accent):
    # 2x2 board + pawn
    q = s // 2
    d.rectangle([x, y, x + q, y + q], fill=INK)
    d.rectangle([x + q, y + q, x + s, y + s], fill=INK)
    d.rectangle([x + q, y, x + s, y + q], outline=INK, width=2)
    d.rectangle([x, y + q, x + q, y + s], outline=INK, width=2)
    cx, cy = x + s / 2, y + s / 2
    d.ellipse([cx - 11, cy - 22, cx + 11, cy], fill=accent)
    d.polygon([(cx - 16, cy + 18), (cx - 6, cy - 2), (cx + 6, cy - 2),
               (cx + 16, cy + 18)], fill=accent)
    d.rectangle([cx - 20, cy + 18, cx + 20, cy + 24], fill=accent)


def icon_temple(d, x, y, s, accent):
    # classical temple: pediment + columns (heritage)
    cx = x + s / 2
    d.polygon([(cx - 30, y + 24), (cx, y + 4), (cx + 30, y + 24)], fill=accent)
    d.rectangle([x + 4, y + 24, x + s - 4, y + 30], fill=accent)
    for i in range(3):
        px = x + 12 + i * 22
        d.rectangle([px, y + 34, px + 9, y + s - 20], fill=accent)
    d.rectangle([x + 4, y + s - 20, x + s - 4, y + s - 12], fill=accent)
    d.rectangle([x, y + s - 10, x + s, y + s - 4], fill=accent)


ICONS = [icon_mine, icon_plane, icon_flag, icon_waves, icon_chess, icon_temple]

STORIES = [
    ("PAKISTAN", "Gunmen kill 8 at Barrick mine",
     "Gunmen storm the Reko Diq copper-gold camp in Balochistan, kill eight hostages and seize dozens more.",
     "CNN / AP"),
    ("MIDDLE EAST", "US F-16 crashes near Hormuz",
     "The fighter jet goes down near the Strait of Hormuz; the pilot is rescued by an unmanned boat.",
     "US Central Command"),
    ("WASHINGTON", "Trump names Waltz press secretary",
     "President Trump picks UN Ambassador Mike Waltz as his next White House press secretary.",
     "AP"),
    ("SOUTH CHINA SEA", "China water-cannons Philippine vessel",
     "Chinese coast guard ships fire water cannon twice at a Philippine vessel in Manila's EEZ.",
     "Philippine Coast Guard"),
    ("SPORT", "Gukesh draws Game 8 at World Chess C'ship",
     "World champion D Gukesh holds Uzbekistan's Javokhir Sindarov to a draw in the eighth game.",
     "FIDE / Daily Jagran"),
    ("CULTURE", "Henna joins UNESCO heritage list",
     "Henna is recognised by UNESCO as Intangible Cultural Heritage, taking India's total to 17.",
     "UNESCO"),
]


def draw_lead_scene(d, x, y, w, h):
    """Tunnel at night: dark arch, road, flames and smoke."""
    d.rectangle([x, y, x + w, y + h], fill=(24, 28, 40))
    # tunnel arch opening
    d.pieslice([x + 14, y + 10, x + w - 14, y + h + 60], start=180, end=360,
               fill=(44, 50, 66))
    # road
    d.polygon([(x + 40, y + h), (x + w - 40, y + h),
               (x + w - 90, y + h - 66), (x + 90, y + h - 66)],
              fill=(60, 64, 78))
    d.line([x + w // 2 - 2, y + h - 60, x + w // 2 - 2, y + h - 6],
           fill=(242, 200, 60), width=4)
    # bus silhouette trapped behind the fire
    bx, by = x + w - 150, y + h - 108
    d.rounded_rectangle([bx, by, bx + 118, by + 52], radius=8, fill=(20, 33, 61))
    for i in range(4):
        d.rectangle([bx + 10 + i * 28, by + 10, bx + 30 + i * 28, by + 26],
                    fill=(247, 243, 234))
    d.ellipse([bx + 16, by + 44, bx + 34, by + 62], fill=(10, 10, 14))
    d.ellipse([bx + 84, by + 44, bx + 102, by + 62], fill=(10, 10, 14))
    # flames (teardrop)
    fx = x + 62
    d.polygon([(fx + 10, y + h - 58), (fx + 2, y + h - 92),
               (fx + 16, y + h - 108), (fx + 26, y + h - 140),
               (fx + 34, y + h - 152), (fx + 44, y + h - 118),
               (fx + 58, y + h - 96), (fx + 60, y + h - 58)],
              fill=(230, 90, 20))
    d.polygon([(fx + 22, y + h - 58), (fx + 18, y + h - 88),
               (fx + 30, y + h - 104), (fx + 36, y + h - 122),
               (fx + 44, y + h - 100), (fx + 50, y + h - 58)],
              fill=(255, 200, 60))
    # smoke
    for cx, cy, r in [(x + 90, y + 34, 26), (x + 130, y + 22, 20),
                      (x + 170, y + 40, 18), (x + 210, y + 26, 14)]:
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(120, 124, 134))


def draw_card(d, x, y, w, h, kicker, headline, summary, source, accent, icon_fn):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=CARD,
                        outline=LINE, width=2)
    d.rounded_rectangle([x, y, x + w, y + 32], radius=10, fill=accent)
    d.rectangle([x, y + 22, x + w, y + 32], fill=accent)
    d.text((x + 12, y + 16), kicker, font=font(SANS, 15),
           fill=(255, 255, 255), anchor="lm")
    icon_fn(d, x + 12, y + 46, 62, accent)
    tx = x + 88
    tw = w - 88 - 14
    hl = font(SERIF, 23)
    lines = wrap(d, headline, hl, tw)[:2]
    ly = y + 46
    for ln in lines:
        d.text((tx, ly), ln, font=hl, fill=INK)
        ly += 28
    sm = font(SANS_REG, 15)
    slines = wrap(d, summary, sm, tw)[:2]
    ly += 4
    for ln in slines:
        d.text((tx, ly), ln, font=sm, fill=MUTED)
        ly += 19
    d.text((tx, y + h - 22), f"Source: {source}  |  6 December 2026",
           font=font(SANS, 12), fill=RED)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ---
    d.rectangle([0, 0, W, 8], fill=RED)
    d.text((W / 2, 62), "THE WORLD IN ONE DAY", font=font(SERIF, 58),
           fill=INK, anchor="mm")
    d.text((W / 2, 110), "SUNDAY, 6 DECEMBER 2026",
           font=font(SANS, 28), fill=RED, anchor="mm")
    d.line([36, 136, W - 36, 136], fill=INK, width=3)
    d.line([36, 142, W - 36, 142], fill=INK, width=1)

    # --- lead story: full width ---
    lx, ly, lw, lh = 36, 158, 952, 236
    d.rounded_rectangle([lx, ly, lx + lw, ly + lh], radius=10, fill=CARD,
                        outline=LINE, width=2)
    draw_lead_scene(d, lx + 14, ly + 40, 330, lh - 54)
    tx = lx + 364
    tw = lw - 364 - 20
    d.text((tx, ly + 22), "LEAD STORY  —  CHINA", font=font(SANS, 17),
           fill=RED)
    hl = font(SERIF, 34)
    lines = wrap(d, "Tunnel fire kills 26 in Fujian", hl, tw)[:2]
    y = ly + 50
    for ln in lines:
        d.text((tx, y), ln, font=hl, fill=INK)
        y += 40
    sm = font(SANS_REG, 18)
    summary = ("A truck tyre catches fire late on Friday inside the Jikeng "
               "tunnel on the Shenyang-Haikou expressway, filling the bore "
               "with thick smoke and trapping a bus behind it. Twenty-two "
               "people die at the scene and four more in hospital.")
    slines = wrap(d, summary, sm, tw)[:4]
    y += 6
    for ln in slines:
        d.text((tx, y), ln, font=sm, fill=MUTED)
        y += 23
    d.text((tx, ly + lh - 26),
           "Source: CCTV / Xinhua / AFP  |  6 December 2026",
           font=font(SANS, 14), fill=RED)

    # --- story grid: 2 cols x 3 rows ---
    mx, my = 36, 410
    cw, ch, gap = 468, 176, 16
    for i, (kicker, headline, summary, source) in enumerate(STORIES):
        cx = mx + (i % 2) * (cw + gap)
        cy = my + (i // 2) * (ch + gap)
        draw_card(d, cx, cy, cw, ch, kicker, headline, summary, source,
                  ACCENTS[i], ICONS[i])

    # --- footer ---
    fy = my + 3 * ch + 2 * gap + 12
    d.line([36, fy, W - 36, fy], fill=INK, width=2)
    d.text((W / 2, fy + 20),
           "Sources: CCTV, Xinhua, AFP, CNN, AP, US Central Command, Philippine Coast Guard, FIDE, UNESCO  |  6 December 2026",
           font=font(SANS_REG, 14), fill=MUTED, anchor="mm")

    img.save("entry.png", format="PNG", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
