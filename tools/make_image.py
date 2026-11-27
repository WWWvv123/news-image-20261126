#!/usr/bin/env python3
"""Draw the front page of The Daily Chronicle for Thursday 26 November 2026.

Reads nothing from disk except the font files, writes entry.png (1024x1024)
next to this script's parent directory. Fully deterministic: no timestamps,
no randomness, no network access.
"""

import os
import textwrap

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ENTRY_DIR = os.path.dirname(HERE)
OUT_PATH = os.path.join(ENTRY_DIR, "entry.png")

W, H = 1024, 1024
PAPER = (247, 242, 231)   # off-white newsprint
INK = (18, 18, 18)        # near-black ink
GREY = (90, 86, 78)
PANEL = (26, 26, 30)      # dark panel for the lead illustration
PANEL_SKY = (58, 58, 66)
MOON = (247, 242, 231)

FONT_DIR = "/usr/share/fonts/truetype/noto"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


F_MASTHEAD = font("NotoSerifDisplay-Black.ttf", 86)
F_META = font("NotoSans-Regular.ttf", 15)
F_META_B = font("NotoSans-Bold.ttf", 15)
F_DATE = font("NotoSans-Bold.ttf", 21)
F_KICKER = font("NotoSans-Bold.ttf", 16)
F_HEAD = font("NotoSerif-Bold.ttf", 52)
F_SUBHEAD = font("NotoSerif-Bold.ttf", 29)
F_GRID_HEAD = font("NotoSerif-Bold.ttf", 24)
F_BODY = font("NotoSerif-Regular.ttf", 21)
F_GRID_BODY = font("NotoSerif-Regular.ttf", 17)
F_CAPTION = font("NotoSerif-Italic.ttf", 15)
F_FOOT = font("NotoSans-Regular.ttf", 13)


def wrap(text, fnt, width):
    """Greedy word wrap using real pixel widths."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if fnt.getlength(trial) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, lines, fnt, x, y, lh, fill=INK):
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def rule(draw, x0, x1, y, weight=1):
    draw.rectangle([x0, y, x1, y + weight - 1], fill=INK)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    M = 36                      # page margin
    R = W - M                   # right edge of content

    # Outer border
    d.rectangle([10, 10, W - 11, H - 11], outline=INK, width=2)

    # --- Top meta line -------------------------------------------------
    d.text((M, 26), "EST. 1892  •  VOL. CXXXIV — No. 330", font=F_META, fill=GREY)
    price = "PRICE: ONE DOLLAR"
    d.text((R - F_META.getlength(price), 26), price, font=F_META, fill=GREY)

    # --- Masthead ------------------------------------------------------
    name = "The Daily Chronicle"
    d.text((W // 2, 40), name, font=F_MASTHEAD, fill=INK, anchor="ma")
    rule(d, M, R, 140, 4)
    rule(d, M, R, 148, 1)

    # --- Dateline ------------------------------------------------------
    date_line = "THURSDAY, 26 NOVEMBER 2026"
    d.text((W // 2, 160), date_line, font=F_DATE, fill=INK, anchor="ma")
    rule(d, M, R, 190, 1)

    # --- Lead story ----------------------------------------------------
    y = 204
    d.text((M, y), "MIDDLE EAST  —  KUWAIT CITY", font=F_KICKER, fill=INK)
    y += 30
    lead_head = ["DRONE STRIKE IN KUWAIT", "KILLS TWO ITALIANS"]
    y = draw_lines(d, lead_head, F_HEAD, M, y, 58)
    y += 10
    lead_body = (
        "Two Italian technicians working for Rheinmetall Italia were killed on "
        "Thursday when Iranian drones struck an air-defence station in Kuwait, "
        "Italy said. Tehran denies any role."
    )
    y = draw_lines(d, wrap(lead_body, F_BODY, R - M), F_BODY, M, y, 27)
    rule(d, M, R, 424, 1)

    # --- Middle band: illustration (left) + tariffs story (right) -----
    photo_x0, photo_y0 = M, 438
    photo_x1, photo_y1 = 600, 606
    d.rectangle([photo_x0, photo_y0, photo_x1, photo_y1], fill=PANEL)
    # moon
    d.ellipse([photo_x0 + 430, photo_y0 + 18, photo_x0 + 486, photo_y0 + 74],
              fill=MOON)
    # skyline silhouette
    skyline = [(0, 168), (46, 168), (46, 108), (92, 108), (92, 132),
               (150, 132), (150, 84), (196, 84), (196, 120), (252, 120),
               (252, 96), (300, 96), (300, 140), (360, 140), (360, 102),
               (420, 102), (420, 132), (470, 132), (470, 168), (564, 168)]
    # build skyline as a filled polygon in panel coordinates
    poly = [(photo_x0, photo_y1)]
    for x, yy in skyline:
        poly.append((photo_x0 + x, photo_y0 + yy))
    poly.append((photo_x1, photo_y1))
    d.polygon(poly, fill=PANEL_SKY)
    # three small drones with dashed trails
    for dx, dy in [(90, 40), (210, 26), (330, 48)]:
        cx, cy = photo_x0 + dx, photo_y0 + dy
        d.line([cx - 12, cy, cx + 12, cy], fill=MOON, width=2)
        d.line([cx, cy - 5, cx, cy + 5], fill=MOON, width=2)
        d.ellipse([cx - 3, cy - 3, cx + 3, cy + 3], fill=MOON)
        for i in range(6):
            sx = cx - 14 - i * 9
            if sx > photo_x0 + 4:
                d.line([sx, cy + 14, sx + 4, cy + 14], fill=MOON, width=2)
    caption = ("Smoke rises over Kuwait City after Thursday's drone strike, "
               "which Rome blames on Iran. — Reuters")
    draw_lines(d, wrap(caption, F_CAPTION, photo_x1 - photo_x0),
               F_CAPTION, photo_x0, photo_y1 + 8, 19, fill=GREY)

    # Tariffs story, right column
    cx0 = 624
    cy = 438
    d.text((cx0, cy), "TRADE  —  WASHINGTON", font=F_KICKER, fill=INK)
    cy += 28
    cy = draw_lines(
        d,
        wrap("U.S. UNVEILS NEW TARIFFS ON 14 NATIONS", F_SUBHEAD,
             R - cx0),
        F_SUBHEAD, cx0, cy, 35)
    cy += 6
    tariffs_body = (
        "The Trump administration proposed duties of up to 20% on China and "
        "15% on the EU and Japan, citing excess industrial capacity. A public "
        "hearing is set for 25 January."
    )
    draw_lines(d, wrap(tariffs_body, F_GRID_BODY, R - cx0),
               F_GRID_BODY, cx0, cy, 22)

    rule(d, M, R, 660, 1)

    # --- Bottom grid: four stories, two columns x two rows ------------
    stories = [
        ("EUROPE  —  BRUSSELS",
         "EU LEADERS OPEN €2 TRILLION BUDGET SUMMIT",
         "Leaders gathered in Brussels for a two-day summit on the bloc's "
         "2028–2034 budget and fresh funding for Ukraine, with little hope "
         "of a deal this week."),
        ("HEALTH  —  DR CONGO",
         "EBOLA CASES IN CONGO PASS 12,000",
         "Confirmed cases in eastern DR Congo topped 12,000, the "
         "second-largest outbreak on record, with nearly half of those "
         "infected dead, officials said."),
        ("BRITAIN  —  LONDON",
         "UK NET MIGRATION FALLS TO 77,000",
         "Net migration dropped to its lowest since 1997 outside the "
         "pandemic, official figures showed, down from 204,000 a year "
         "earlier."),
        ("AMERICA  —  NEW YORK",
         "STORM GROUNDS THE MACY'S PARADE",
         "The 100th Macy's Thanksgiving Day Parade was postponed to "
         "Saturday by a nor'easter — the first weather delay in the "
         "parade's century-long history."),
    ]
    col_w = (R - M - 28) // 2
    col_x = [M, M + col_w + 28]
    row_y = [676, 826]
    for i, (kicker, head, body) in enumerate(stories):
        x = col_x[i % 2]
        y = row_y[i // 2]
        d.text((x, y), kicker, font=F_KICKER, fill=INK)
        y += 24
        y = draw_lines(d, wrap(head, F_GRID_HEAD, col_w),
                       F_GRID_HEAD, x, y, 29)
        y += 4
        draw_lines(d, wrap(body, F_GRID_BODY, col_w),
                   F_GRID_BODY, x, y, 21)

    # --- Footer --------------------------------------------------------
    rule(d, M, R, 988, 1)
    foot = "Sources: Reuters • AP • DW • ONS • CNN   —   All the news that's fit to print."
    d.text((W // 2, 996), foot, font=F_FOOT, fill=GREY, anchor="ma")

    img.save(OUT_PATH, "PNG", optimize=True)
    print("wrote", OUT_PATH, img.size)


if __name__ == "__main__":
    main()
