#!/usr/bin/env python3
"""Render one image summing up Sunday 29 November 2026's world news.

Reads headlines.json next to this file and draws a broadsheet-style
front page to entry.png (1024x1024). Pure Pillow, fully deterministic:
same input bytes in, same PNG bytes out.
"""
import json
import os
import random
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W = H = 1024

# --- palette ---------------------------------------------------------------
PAPER = (247, 241, 227)      # warm newsprint cream
INK = (24, 24, 28)           # near-black ink
NAVY = (20, 33, 61)          # masthead band
NAVY_SOFT = (31, 48, 84)
RED = (178, 34, 34)          # accent red
TEAL = (13, 110, 102)
OCHRE = (176, 124, 28)
RULE = (120, 110, 90)        # hairline rule colour
CARD = (255, 252, 244)       # panel fill
MUTED = (92, 88, 78)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_text_block(draw, x, y, max_w, lines, fnt, fill, leading=None):
    leading = leading if leading is not None else int(fnt.size * 1.28)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def grain(img, amount=9, seed=20261129):
    """A fixed-seed speckle over the whole page: newsprint tooth, and it
    keeps the PNG out of the too-small, too-flat band."""
    rnd = random.Random(seed)
    px = img.load()
    for _ in range(90000):
        x = rnd.randrange(W)
        y = rnd.randrange(H)
        r, g, b = px[x, y]
        d = rnd.randint(-amount, amount)
        px[x, y] = (max(0, min(255, r + d)),
                    max(0, min(255, g + d)),
                    max(0, min(255, b + d)))
    return img


def main():
    with open(os.path.join(HERE, "headlines.json"), encoding="utf-8") as fh:
        data = json.load(fh)

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # --- masthead ----------------------------------------------------------
    d.rectangle([0, 0, W, 118], fill=NAVY)
    d.rectangle([0, 118, W, 122], fill=RED)
    d.text((32, 22), data["masthead"], font=font(SERIF, 54), fill=(250, 246, 236))
    d.text((32, 86), data["day"].upper() + "  ·  ONE IMAGE, THE WHOLE DAY",
           font=font(SANS_B, 17), fill=(214, 196, 150))

    # --- hero: Spain --------------------------------------------------------
    hero = data["hero"]
    d.rectangle([28, 140, 996, 470], outline=RULE, width=2, fill=CARD)
    d.rectangle([28, 140, 996, 178], fill=RED)
    d.text((48, 148), hero["kicker"], font=font(SANS_B, 17), fill=(255, 255, 255))
    d.text((48, 190), hero["headline"], font=font(SERIF, 70), fill=INK)
    y = draw_text_block(d, 48, 288, 560, wrap(d, hero["deck"], font(SERIF_R, 23), 560),
                        font(SERIF_R, 23), INK, leading=30)
    draw_text_block(d, 48, y + 6, 560,
                    wrap(d, hero["leader"], font(SANS_B, 19), 560),
                    font(SANS_B, 19), RED, leading=25)

    # bar chart, right of the deck
    bx, bw = 660, 300
    by = 210
    d.text((bx, by - 4), "POLL AVERAGE, % OF VOTE", font=font(SANS_B, 15), fill=MUTED)
    yy = by + 26
    for bar in hero["bars"]:
        d.text((bx, yy), bar["party"], font=font(SANS_B, 20), fill=INK)
        d.rectangle([bx + 78, yy + 3, bx + 78 + int(bar["pct"] * 5.4), yy + 24],
                    fill=tuple(int(bar["colour"][i:i + 2], 16) for i in (1, 3, 5)))
        d.text((bx + 78 + int(bar["pct"] * 5.4) + 10, yy),
               f"{bar['pct']}%", font=font(SANS_B, 20), fill=INK)
        yy += 40
    d.line([(bx, yy + 6), (bx + bw, yy + 6)], fill=RULE, width=1)
    y = draw_text_block(d, bx, yy + 16, bw,
                        wrap(d, hero["note"], font(SANS, 17), bw),
                        font(SANS, 17), MUTED)

    # --- two leads ----------------------------------------------------------
    leads = data["leads"]
    for i, lead in enumerate(leads):
        x0 = 28 + i * 494
        x1 = x0 + 474
        d.rectangle([x0, 486, x1, 742], outline=RULE, width=2, fill=CARD)
        d.rectangle([x0, 486, x1, 516], fill=NAVY_SOFT if i == 0 else TEAL)
        d.text((x0 + 20, 492), lead["kicker"], font=font(SANS_B, 14),
               fill=(255, 255, 255))
        d.text((x0 + 20, 486 + 40), lead["headline"], font=font(SERIF, 33), fill=INK)
        y = draw_text_block(d, x0 + 20, 578, 434,
                            wrap(d, lead["body"], font(SANS, 18), 434),
                            font(SANS, 18), INK, leading=22)
        d.line([(x0 + 20, y + 8), (x1 - 20, y + 8)], fill=RULE, width=1)
        d.text((x0 + 20, y + 18), lead["stat"], font=font(SERIF, 40), fill=RED)
        sw = d.textlength(lead["stat"], font=font(SERIF, 40))
        draw_text_block(d, x0 + 34 + int(sw), y + 24, 434 - int(sw) - 14,
                        wrap(d, lead["stat_label"], font(SANS, 15), 434 - int(sw) - 14),
                        font(SANS, 15), MUTED, leading=19)

    # --- briefs --------------------------------------------------------------
    d.text((28, 756), "THE REST OF THE DAY", font=font(SANS_B, 18), fill=INK)
    d.line([(28, 782), (996, 782)], fill=INK, width=2)
    briefs = data["briefs"]
    for i, b in enumerate(briefs):
        col, row = i % 3, i // 3
        x0 = 28 + col * 330
        y0 = 796 + row * 82
        d.rectangle([x0, y0, x0 + 6, y0 + 78], fill=RED if row == 0 else OCHRE)
        d.text((x0 + 18, y0), b["tag"], font=font(SANS_B, 16), fill=RED)
        draw_text_block(d, x0 + 18, y0 + 24, 296,
                        wrap(d, b["text"], font(SANS, 15), 296),
                        font(SANS, 15), INK, leading=19)

    # --- ticker + footer ------------------------------------------------------
    d.rectangle([0, 962, W, 1024], fill=NAVY)
    y = draw_text_block(d, 28, 970, 968,
                        wrap(d, data["ticker"], font(SANS_B, 14), 968),
                        font(SANS_B, 14), (235, 228, 210), leading=18)
    d.text((28, 1000), data["footer"], font=font(SANS, 12), fill=(170, 162, 140))

    img = grain(img)
    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG", optimize=False)
    print(f"wrote {out} {os.path.getsize(out)} bytes")


if __name__ == "__main__":
    main()
