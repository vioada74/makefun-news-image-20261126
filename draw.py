#!/usr/bin/env python3
"""Render the front page for Thursday 26 November 2026.

One 1024x1024 newspaper front page: a masthead, a red date line, a
full-width hero photograph with its headline, eight illustrated stories in
a four-by-two grid, and a two-line markets strip at the foot. The
photographs are AI illustrations made for this entry; none carries text
and none shows a recognisable person.
"""

import os

from PIL import Image, ImageDraw, ImageFont, ImageOps

BASE = os.path.dirname(os.path.abspath(__file__))
PHOTO_DIR = os.path.join(BASE, "img")
OUT_PATH = os.path.join(BASE, "entry.png")

PAGE = 1024
EDGE = 24
BODY = PAGE - 2 * EDGE

PAPER = (251, 248, 241)
INK = (17, 17, 17)
ACCENT = (176, 30, 30)
TAPE_BG = (17, 17, 17)
TAPE_FG = (245, 245, 240)

DEJAVU = "/usr/share/fonts/truetype/dejavu"

STYLES = {
    "masthead": ("DejaVuSerif-Bold.ttf", 50),
    "date": ("DejaVuSans-Bold.ttf", 21),
    "hero_head": ("DejaVuSans-Bold.ttf", 30),
    "hero_sum": ("DejaVuSans.ttf", 19),
    "kicker": ("DejaVuSans-Bold.ttf", 12),
    "head": ("DejaVuSans-Bold.ttf", 16),
    "sum": ("DejaVuSans.ttf", 14),
    "tape": ("DejaVuSans-Bold.ttf", 14),
}

_faces = {}


def face(role):
    """Load (once) the font for a typographic role."""
    if role not in _faces:
        name, size = STYLES[role]
        _faces[role] = ImageFont.truetype(os.path.join(DEJAVU, name), size)
    return _faces[role]


def measure(canvas, text, role):
    return canvas.textlength(text, font=face(role))


def centred(canvas, text, role, y, fill):
    """Draw one line of text centred on the page at height y."""
    w = measure(canvas, text, role)
    canvas.text(((PAGE - w) / 2, y), text, font=face(role), fill=fill)


def flow(canvas, text, role, width):
    """Split text into as many lines as fit within width."""
    words = text.split()
    out, cur = [], ""
    for word in words:
        nxt = word if not cur else cur + " " + word
        if measure(canvas, nxt, role) <= width:
            cur = nxt
        else:
            if cur:
                out.append(cur)
            cur = word
    if cur:
        out.append(cur)
    return out


def framed(filename, width, height):
    """Crop a photo to the wanted aspect and scale it to that size."""
    shot = Image.open(os.path.join(PHOTO_DIR, filename)).convert("RGB")
    return ImageOps.fit(shot, (width, height), method=Image.LANCZOS)


LEAD = {
    "photo": "hero.jpg",
    "title": "FUEL TANKER BLAST KILLS 31 IN CAIRO",
    "blurb": "Tanker overturns on Ring Road, fire engulfs 27 vehicles.",
}

# Each story: photo file, section label, headline, short summary.
STORIES = [
    {"photo": "b1.jpg", "section": "TRADE",
     "title": "US UNVEILS NEW TARIFFS ON BRAZIL",
     "blurb": "New duties include 10% on aircraft, USTR says."},
    {"photo": "b2.jpg", "section": "GAZA",
     "title": "ISRAELI STRIKES KILL NINE IN GAZA",
     "blurb": "Third straight night of attacks despite ceasefire."},
    {"photo": "b3.jpg", "section": "HORMUZ",
     "title": "IRGC CLAIMS SUPERTANKER HIT BY MINE",
     "blurb": "Vessel carried over two million barrels, Iran says."},
    {"photo": "b4.jpg", "section": "INDONESIA",
     "title": "ILLEGAL GOLD MINE FLOODS, 13 DEAD",
     "blurb": "Thirteen more trapped 100 metres underground in Bogor."},
    {"photo": "b5.jpg", "section": "UK",
     "title": "UK NET MIGRATION FALLS TO 77,000",
     "blurb": "Lowest since 1997 outside the pandemic years."},
    {"photo": "b6.jpg", "section": "GERMANY",
     "title": "TWO HELD OVER SYNAGOGUE ATTACK PLOT",
     "blurb": "Iraqi suspects arrested in Cologne and Heidelberg."},
    {"photo": "b7.jpg", "section": "UKRAINE",
     "title": "RUSSIAN MISSILES HIT KYIV SHOPPING CENTRE",
     "blurb": "Seven wounded as 113 drones launched overnight."},
    {"photo": "b8.jpg", "section": "USA",
     "title": "MACY'S PARADE POSTPONED FIRST TIME IN 100 YEARS",
     "blurb": "Storm pushes centennial parade to Saturday."},
]

# Markets at the 26 November closes. US cash markets were shut for
# Thanksgiving, so the US figures are Wednesday's closes, marked (WED).
MARKETS = [
    [("KOSPI", "4,711.21", "\u25b2 0.3%"),
     ("TAIEX", "39,151.81", "\u25b2 2.5%"),
     ("NIKKEI", "57,499.16", "\u25b2 0.9%"),
     ("DOW", "50,182.95", "\u25b2 0.33% (WED)")],
    [("S&P 500", "7,182.78", "\u25bc 0.25% (WED)"),
     ("NASDAQ", "23,585.80", "\u25bc 0.62% (WED)"),
     ("US MARKETS SHUT FOR THANKSGIVING", "", "")],
]


def tape_lines():
    """Join each row of market items into one centred ticker line."""
    rows = []
    for row in MARKETS:
        bits = []
        for label, value, change in row:
            bits.append(" ".join(part for part in (label, value, change) if part))
        rows.append("   \u00b7   ".join(bits))
    return rows


def render():
    sheet = Image.new("RGB", (PAGE, PAGE), PAPER)
    pen = ImageDraw.Draw(sheet)

    # Masthead.
    pen.line([(EDGE, 12), (PAGE - EDGE, 12)], fill=INK, width=3)
    centred(pen, "WORLD NEWS ROUNDUP", "masthead", 16, INK)
    pen.line([(EDGE, 76), (PAGE - EDGE, 76)], fill=INK, width=2)

    # Red date line.
    day = "THURSDAY, 26 NOVEMBER 2026"
    dw = measure(pen, day, "date")
    mid = PAGE / 2
    pen.line([(EDGE, 96), (mid - dw / 2 - 18, 96)], fill=ACCENT, width=2)
    pen.line([(mid + dw / 2 + 18, 96), (PAGE - EDGE, 96)], fill=ACCENT, width=2)
    pen.text((mid - dw / 2, 84), day, font=face("date"), fill=ACCENT)

    # Hero photograph, headline and summary.
    sheet.paste(framed(LEAD["photo"], BODY, 250), (EDGE, 112))
    centred(pen, LEAD["title"], "hero_head", 370, INK)
    centred(pen, LEAD["blurb"], "hero_sum", 404, INK)
    pen.line([(EDGE, 442), (PAGE - EDGE, 442)], fill=INK, width=2)

    # Story grid: four columns, two rows.
    gap = 12
    cell = (BODY - 3 * gap) // 4
    top = 452
    for pos, story in enumerate(STORIES):
        col, row = pos % 4, pos // 4
        x = EDGE + col * (cell + gap)
        y = top + row * 258
        sheet.paste(framed(story["photo"], cell, 112), (x, y))
        ky = y + 112 + 5
        pen.text((x, ky), story["section"], font=face("kicker"), fill=ACCENT)
        hy = ky + 16
        heads = flow(pen, story["title"], "head", cell)
        for n, line in enumerate(heads):
            pen.text((x, hy + n * 20), line, font=face("head"), fill=INK)
        # The summary follows the headline, however many lines it took,
        # so the two blocks can never overlap.
        sy = hy + len(heads) * 20 + 4
        for n, line in enumerate(flow(pen, story["blurb"], "sum", cell)):
            pen.text((x, sy + n * 17), line, font=face("sum"), fill=INK)

    # Markets strip.
    pen.rectangle([(EDGE, 966), (PAGE - EDGE, 1012)], fill=TAPE_BG)
    for n, line in enumerate(tape_lines()):
        centred(pen, line, "tape", 972 + n * 20, TAPE_FG)

    return sheet


def main():
    page = render()
    # Guard: a ticker line wider than the body would spill past the edge,
    # so measure each line against the same canvas before saving.
    probe = ImageDraw.Draw(page)
    for line in tape_lines():
        wide = measure(probe, line, "tape")
        if wide > BODY:
            print("WARNING: ticker line too wide:", round(wide), "px")
    page.save(OUT_PATH, format="PNG", optimize=True, compress_level=9)
    size = os.path.getsize(OUT_PATH)
    print("wrote", OUT_PATH, page.size, size, "bytes")
    if size > 1048576:
        print("WARNING: over the 1 MiB limit")


if __name__ == "__main__":
    main()
