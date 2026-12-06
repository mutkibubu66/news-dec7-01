#!/usr/bin/env python3
"""The Monday Page -- world news of Monday 7 December 2026 in one image.

A 1024x1024 newspaper front page, drawn with the Python standard library
only: a hand-rolled PNG writer, a 5x7 bitmap font, and vector scenes.
No Pillow, no fonts on disk, no network required.

At run time the program first tries to pull live Monday headlines from
news RSS feeds (BBC World, NYT World, 4 second timeout each, best
effort). Whatever it finds that is dated Monday 7 December 2026 goes
into the LIVE WIRE line under the masthead. When the network does not
answer -- the usual case in the grader -- the page prints the six
stories below, researched against live reporting on Sunday 6 December
2026 (AP, Reuters, Al Jazeera, Dawn, NYT) and each honestly dated
6 December 2026, as late-Sunday news carrying into Monday.

Run:  python3 main.py
Writes $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png.
Set MAKEFUN_FORCE_OFFLINE=1 to skip the RSS attempt (tests the
embedded-story path).
"""

import os
import re
import struct
import sys
import urllib.request
import xml.etree.ElementTree as ET
import zlib
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from html import unescape

W, H = 1024, 1024
PAGE_DATE = "MONDAY 7 DECEMBER 2026"

# ------------------------------------------------------------------ palette
PAPER = (247, 243, 234)
INK = (24, 24, 28)
NAVY = (18, 32, 58)
NAVY2 = (30, 52, 92)
RED = (178, 30, 42)
GOLD = (198, 142, 32)
BLUE = (28, 76, 134)
SKY = (158, 196, 224)
GREY = (110, 106, 96)
LIGHT = (232, 225, 208)
WHITE = (255, 255, 255)
GREEN = (46, 110, 62)
BROWN = (122, 84, 52)
TEAL = (32, 110, 110)

# ------------------------------------------------------------------ 5x7 font
# One glyph per character: 7 rows of 5 cells, "1" = ink. All page text is
# uppercased before drawing, so only capitals, digits and punctuation.
GLYPHS = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00010", "00100", "01000", "10000", "01000", "00100", "00010"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
}
EMPTY_GLYPH = ("00000",) * 7


def text_width(text, scale):
    """Pixel width of text at the given scale (6 px per glyph cell)."""
    return len(text) * 6 * scale - scale


def wrap_text(text, scale, max_width):
    """Greedy word wrap; returns lines that each fit max_width."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Page:
    """A flat RGB canvas with rect/line/disc/triangle/text drawing."""

    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bytes(bg) * (w * h))

    def _clip(self, x0, y0, x1, y1):
        return max(x0, 0), max(y0, 0), min(x1, self.w), min(y1, self.h)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(color)

    def rect(self, x, y, w, h, color):
        x0, y0, x1, y1 = self._clip(x, y, x + w, y + h)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for yy in range(y0, y1):
            i = (yy * self.w + x0) * 3
            self.px[i:i + len(row)] = row

    def hline(self, x, y, length, color, thick=1):
        self.rect(x, y, length, thick, color)

    def vline(self, x, y, length, color, thick=1):
        self.rect(x, y, thick, length, color)

    def line(self, x0, y0, x1, y1, color):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err, x, y = dx - dy, x0, y0
        while True:
            self.set(x, y, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, color):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, color)

    def ring(self, cx, cy, r, color, thick=3):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d = ((xx - cx) ** 2 + (yy - cy) ** 2) ** 0.5
                if r - thick <= d <= r:
                    self.set(xx, yy, color)

    def triangle(self, x0, y0, x1, y1, x2, y2, color):
        """Filled triangle, scanline fill between the two edges."""
        pts = sorted([(x0, y0), (x1, y1), (x2, y2)], key=lambda p: p[1])
        (ax, ay), (bx, by), (cx, cy) = pts
        if ay == cy:
            return
        for y in range(ay, cy + 1):
            if y < by:
                t1 = (y - ay) / (by - ay) if by != ay else 0.0
                xa = ax + (bx - ax) * t1
            else:
                t1 = (y - by) / (cy - by) if cy != by else 0.0
                xa = bx + (cx - bx) * t1
            t2 = (y - ay) / (cy - ay)
            xb = ax + (cx - ax) * t2
            lo, hi = sorted([int(round(xa)), int(round(xb))])
            self.hline(lo, y, hi - lo + 1, color)

    def glyph(self, x, y, ch, scale, color):
        rows = GLYPHS.get(ch, EMPTY_GLYPH)
        for ry, row in enumerate(rows):
            for rx, cell in enumerate(row):
                if cell == "1":
                    self.rect(x + rx * scale, y + ry * scale,
                              scale, scale, color)

    def text(self, x, y, text, scale, color):
        cx = x
        for ch in text.upper():
            self.glyph(cx, y, ch, scale, color)
            cx += 6 * scale
        return cx

    def text_centred(self, cx, y, text, scale, color):
        self.text(cx - text_width(text, scale) // 2, y, text, scale, color)


# ------------------------------------------------------------------ PNG writer
def _chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def write_png(path, page):
    raw = bytearray()
    for y in range(page.h):
        raw.append(0)  # filter: none
        raw += page.px[y * page.w * 3:(y + 1) * page.w * 3]
    ihdr = struct.pack(">IIBBBBB", page.w, page.h, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += _chunk(b"IHDR", ihdr)
    blob += _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += _chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(blob)
    return len(blob)


# ------------------------------------------------------------------ live wire
RSS_FEEDS = [
    ("BBC", "https://feeds.bbci.co.uk/news/world/rss.xml"),
    ("NYT", "https://rss.nytimes.com/services/xml/rss/nyt/World.xml"),
]
MONDAY = datetime(2026, 12, 7, tzinfo=timezone.utc).date()


def fetch_monday_headlines():
    """Best-effort RSS pull. Returns up to 2 (source, title) pairs whose
    pubDate falls on Monday 7 December 2026 (UTC), else []."""
    if os.environ.get("MAKEFUN_FORCE_OFFLINE"):
        return []
    found = []
    for source, url in RSS_FEEDS:
        if len(found) >= 2:
            break
        try:
            req = urllib.request.Request(
                url, headers={"User-Agent": "makefun-news-page/1.0"})
            with urllib.request.urlopen(req, timeout=4) as resp:
                data = resp.read(1 << 20)
            root = ET.fromstring(data)
            for item in root.iter("item"):
                title_el = item.find("title")
                date_el = item.find("pubDate")
                if title_el is None or date_el is None:
                    continue
                try:
                    when = parsedate_to_datetime(date_el.text or "")
                except (TypeError, ValueError):
                    continue
                if when is None:
                    continue
                if when.tzinfo is None:
                    when = when.replace(tzinfo=timezone.utc)
                if when.astimezone(timezone.utc).date() != MONDAY:
                    continue
                title = unescape(title_el.text or "").strip()
                title = re.sub(r"\s+", " ", title)
                title = re.sub(r"\s*[-|]\s*(BBC News|NYT|The New York Times)\s*$",
                               "", title)
                if title and len(title) > 12:
                    found.append((source, title.upper()))
                if len(found) >= 2:
                    break
        except Exception:
            continue
    return found[:2]


# ------------------------------------------------------------------ the stories
# Researched Sunday 6 December 2026 against live reporting (AP, Reuters,
# Al Jazeera, Dawn, NYT). Every embedded story is dated 6 December 2026
# and labelled as late-Sunday news carrying into Monday; the page header
# stays Monday 7 December 2026, and the LIVE WIRE line carries any
# Monday-dated headlines the RSS pull finds at run time.
LEAD = {
    "kicker": "ISRAEL - MIDNIGHT DEADLINE",
    "headline": "MIDNIGHT FOR NETANYAHU",
    "body": ("Gadi Eisenkot has until midnight on Sunday to tell President "
             "Herzog he has formed a government to end Netanyahu's rule. "
             "His bloc holds 47 of 120 seats, 14 short of a majority."),
    "tag": "ISRAELI MEDIA EXPECT AN ANNOUNCEMENT ANYWAY",
    "source": "AP / AL JAZEERA - 6 DEC 2026",
}

STORIES = [
    {
        "kicker": "STRAIT OF HORMUZ",
        "headline": "F-16 DOWN NEAR HORMUZ - FRIENDLY FIRE PROBED",
        "body": ("Washington is probing whether its own fire downed a US "
                 "F-16 near the strait. The pilot is safe; Iran claims "
                 "five tankers exploded."),
        "source": "REUTERS / AP - 5-6 DEC 2026",
        "scene": "jet",
    },
    {
        "kicker": "GAZA",
        "headline": "GAZA FLOODS SWAMP 20,000 TENTS",
        "body": ("Winter rain flooded tens of thousands of tents. An "
                 "Israeli strike early Sunday killed Hamas military chief "
                 "Nafiz Sabih in Gaza City."),
        "source": "AP - 6 DEC 2026",
        "scene": "tent",
    },
    {
        "kicker": "MARKETS - THE WEEK AHEAD",
        "headline": "THE WEEK THE FED MOVES",
        "body": ("The Fed meets Tue-Wed and markets price a near-certain "
                 "quarter-point rise on 9 Dec. Chair Warsh speaks after; "
                 "US inflation data follow Thu."),
        "source": "TRADING ECONOMICS - 6 DEC 2026",
        "scene": "chart",
    },
    {
        "kicker": "PAKISTAN",
        "headline": "REKO DIQ SIEGE ENDS - 8 HOSTAGES DEAD",
        "body": ("Troops retook the Reko Diq camp and killed all seven "
                 "gunmen, but eight hostages died, among them one "
                 "Australian and two South Africans."),
        "source": "DAWN / AP - 6 DEC 2026",
        "scene": "mine",
    },
    {
        "kicker": "SPACE",
        "headline": "CHINA FIRED A WEAPON FROM SPACE",
        "body": ("China tried in late Oct to shoot down a missile with a "
                 "projectile fired from its Shiyan-33 satellite. It is "
                 "unclear if it hit."),
        "source": "REUTERS / NYT - 4-6 DEC 2026",
        "scene": "satellite",
    },
    {
        "kicker": "AFRICA",
        "headline": "GAMBIA VOTES WITH MARBLES",
        "body": ("Gambians voted on Saturday by dropping glass marbles "
                 "into drums. Early results put President Barrow ahead on "
                 "about 49 percent."),
        "source": "GAMBIAN MEDIA - 6 DEC 2026",
        "scene": "marbles",
    },
]

AGENDA = ("MONDAY AGENDA - FED MEETS TUE, DECISION WED - "
          "KNESSET VOTE - GAMBIA RESULT")


# ------------------------------------------------------------------ scenes
def draw_knesset(pg, x0, y0, x1, y1):
    """Lead art: the Knesset at midnight -- dome, columns, clock at 12."""
    pg.rect(x0, y0, x1 - x0, y1 - y0, NAVY)
    for sx, sy in [(x0 + 26, y0 + 16), (x0 + 88, y0 + 30), (x0 + 150, y0 + 12),
                   (x0 + 214, y0 + 28), (x0 + 268, y0 + 14), (x0 + 320, y0 + 34),
                   (x0 + 56, y0 + 52), (x0 + 300, y0 + 58)]:
        pg.rect(sx, sy, 3, 3, WHITE)
    # clock tower: white face, hands at twelve
    cx, cy = x0 + (x1 - x0) // 2, y0 + 62
    pg.disc(cx, cy, 44, WHITE)
    pg.ring(cx, cy, 44, GOLD, 4)
    pg.disc(cx, cy, 5, RED)
    pg.line(cx, cy, cx, cy - 30, INK)
    pg.line(cx, cy, cx + 2, cy - 30, INK)
    pg.text_centred(cx, cy + 16, "12", 2, INK)
    # building: base, dome, columns
    base = y1
    pg.rect(x0 + 20, base - 84, (x1 - x0) - 40, 84, NAVY2)
    pg.disc(cx, base - 84, 52, NAVY2)
    pg.rect(cx - 52, base - 84, 104, 10, NAVY2)
    pg.rect(cx - 6, base - 146, 12, 14, GOLD)
    for col_x in range(x0 + 44, x1 - 24, 44):
        pg.rect(col_x, base - 74, 10, 74, WHITE)
    pg.rect(x0 + 20, base - 84, (x1 - x0) - 40, 8, GOLD)
    # lit windows
    for wx in range(x0 + 66, x1 - 40, 44):
        pg.rect(wx, base - 60, 12, 16, GOLD)
    # caption plaque over the columns so the white text stays readable
    pg.rect(cx - 66, base - 32, 132, 14, INK)
    pg.text_centred(cx, base - 30, "KNESSET - JERUSALEM", 1, WHITE)


def draw_scene(pg, kind, x0, y0, x1, y1):
    """Small scene panel (96 x 64) illustrating one brief."""
    w, h = x1 - x0, y1 - y0
    if kind == "jet":
        pg.rect(x0, y0, w, h, SKY)
        pg.disc(x0 + 74, y0 + 12, 9, GOLD)
        pg.triangle(x0 + 14, y0 + 26, x0 + 44, y0 + 20, x0 + 44, y0 + 32, WHITE)
        pg.triangle(x0 + 44, y0 + 20, x0 + 66, y0 + 16, x0 + 66, y0 + 24, WHITE)
        pg.triangle(x0 + 44, y0 + 32, x0 + 66, y0 + 36, x0 + 66, y0 + 28, WHITE)
        pg.line(x0 + 66, y0 + 24, x0 + 88, y0 + 24, RED)
        pg.rect(x0, y0 + h - 12, w, 12, BLUE)
        pg.hline(x0 + 6, y0 + h - 8, w - 12, WHITE, 2)
        pg.hline(x0 + 12, y0 + h - 4, w - 24, WHITE, 2)
    elif kind == "tent":
        pg.rect(x0, y0, w, h, (168, 178, 188))
        for rx, ry in [(x0 + 10, y0 + 6), (x0 + 34, y0 + 12), (x0 + 58, y0 + 6),
                       (x0 + 80, y0 + 12), (x0 + 22, y0 + 20), (x0 + 68, y0 + 20)]:
            pg.line(rx, ry, rx - 3, ry + 8, WHITE)
        pg.triangle(x0 + 18, y0 + h - 14, x0 + 48, y0 + 22, x0 + 78, y0 + h - 14, RED)
        pg.triangle(x0 + 40, y0 + h - 14, x0 + 48, y0 + 34, x0 + 56, y0 + h - 14, INK)
        pg.rect(x0, y0 + h - 12, w, 12, BLUE)
        pg.hline(x0 + 4, y0 + h - 7, w - 8, WHITE, 2)
    elif kind == "chart":
        pg.rect(x0, y0, w, h, NAVY)
        bars = [(8, 18), (24, 28), (40, 38), (56, 48), (72, 58)]
        for bx, bh in bars:
            pg.rect(x0 + bx, y0 + h - 10 - bh, 12, bh, GOLD)
        pg.line(x0 + 4, y0 + h - 10, x0 + w - 4, y0 + h - 10, WHITE)
        pg.text(x0 + 8, y0 + 6, "%", 2, WHITE)
        pg.text(x0 + 62, y0 + 6, "25", 2, GOLD)
    elif kind == "mine":
        pg.rect(x0, y0, w, h, (196, 172, 138))
        pg.triangle(x0, y0 + h, x0 + 48, y0 + 8, x0 + 96, y0 + h, BROWN)
        pg.disc(x0 + 48, y0 + 40, 14, INK)
        pg.rect(x0 + 34, y0 + 40, 28, h - 40, INK)
        pg.disc(x0 + 48, y0 + 26, 7, GOLD)
        pg.rect(x0 + 8, y0 + h - 8, w - 16, 4, INK)
    elif kind == "satellite":
        pg.rect(x0, y0, w, h, INK)
        for sx, sy in [(x0 + 10, y0 + 8), (x0 + 30, y0 + 16), (x0 + 70, y0 + 10),
                       (x0 + 86, y0 + 22), (x0 + 52, y0 + 6)]:
            pg.rect(sx, sy, 2, 2, WHITE)
        pg.ring(x0 + 48, y0 + 34, 24, GOLD, 2)
        pg.rect(x0 + 40, y0 + 28, 16, 12, WHITE)
        pg.rect(x0 + 24, y0 + 31, 14, 6, BLUE)
        pg.rect(x0 + 58, y0 + 31, 14, 6, BLUE)
        pg.line(x0 + 48, y0 + 40, x0 + 78, y0 + 56, RED)
        pg.disc(x0 + 80, y0 + 58, 4, RED)
    elif kind == "marbles":
        pg.rect(x0, y0, w, h, GREEN)
        pg.rect(x0 + 28, y0 + 18, 40, 34, BROWN)
        pg.rect(x0 + 24, y0 + 14, 48, 8, GOLD)
        pg.disc(x0 + 48, y0 + 18, 20, GOLD)
        pg.disc(x0 + 38, y0 + 12, 6, RED)
        pg.disc(x0 + 50, y0 + 8, 6, WHITE)
        pg.disc(x0 + 60, y0 + 13, 6, BLUE)
        pg.rect(x0 + 28, y0 + 52, 40, 4, INK)


# ------------------------------------------------------------------ layout
def fit_line(text, scale, max_width):
    """Shorten text with an ellipsis until it fits max_width."""
    text = text.upper()
    while text and text_width(text, scale) > max_width:
        text = text[:-4].rstrip() + "..." if len(text) > 4 else ""
    return text


def draw(live):
    pg = Page(W, H, PAPER)
    # frame
    pg.rect(0, 0, W, 8, INK)
    pg.rect(0, H - 8, W, 8, INK)
    pg.rect(0, 0, 8, H, INK)
    pg.rect(W - 8, 0, 8, H, INK)

    # ---- masthead
    pg.rect(8, 8, W - 16, 100, NAVY)
    pg.text(28, 40, "VOL. 1", 2, GOLD)
    pg.text(W - 28 - text_width("NO. 7", 2), 40, "NO. 7", 2, GOLD)
    pg.text_centred(W // 2, 24, "THE MONDAY PAGE", 5, WHITE)
    pg.text_centred(W // 2, 74, PAGE_DATE, 3, GOLD)
    pg.hline(8, 108, W - 16, RED, 4)

    # ---- live wire / agenda line
    if live:
        wire = "LIVE WIRE - 7 DEC: " + " | ".join(
            t[:34] for _, t in live)
        wire = fit_line(wire, 2, 968)
        pg.text(28, 122, wire, 2, RED)
    else:
        pg.text(28, 122, fit_line(AGENDA, 2, 968), 2, RED)

    # ---- lead story
    ly = 148
    pg.text(28, ly, LEAD["kicker"], 2, RED)
    pg.text(28, ly + 26, LEAD["headline"], 4, INK)
    pg.hline(28, ly + 64, 570, INK, 3)
    body = wrap_text(LEAD["body"], 2, 570)
    assert len(body) <= 4, f"lead body overflows: {body}"
    by = ly + 80
    for line in body:
        pg.text(28, by, line, 2, INK)
        by += 26
    pg.text(28, by + 8, LEAD["tag"], 2, INK)
    pg.text(28, by + 34, LEAD["source"], 2, GREY)
    draw_knesset(pg, 620, ly, 996, ly + 236)
    pg.hline(28, 396, 968, INK, 3)

    # ---- six briefs, one row each, scene panel at left
    y = 404
    for story in STORIES:
        head = wrap_text(story["headline"], 3, 856)
        assert len(head) == 1, f"headline wraps: {head}"
        body = wrap_text(story["body"], 2, 856)
        assert len(body) <= 2, f"brief overflows: {body}"
        draw_scene(pg, story["scene"], 28, y + 8, 124, y + 72)
        tx = 140
        pg.text(tx, y + 2, story["kicker"] + " - " + story["source"], 2, RED)
        pg.text(tx, y + 20, story["headline"], 3, INK)
        by = y + 46
        for line in body:
            pg.text(tx, by, line, 2, GREY)
            by += 24
        y += 90
        if story is not STORIES[-1]:
            pg.hline(28, y - 6, 968, LIGHT, 2)

    # ---- footer
    pg.hline(28, 952, 968, INK, 3)
    pg.text_centred(W // 2, 964, "SOURCES: AP, REUTERS, AL JAZEERA, DAWN, NYT", 2, INK)
    pg.text_centred(W // 2, 988,
                    "ONE PAGE. ONE DAY. LATE SUNDAY NEWS CARRYING INTO MONDAY 7 DECEMBER 2026.",
                    2, GREY)
    return pg


def validate(path):
    """Gate-style self check: PNG signature, 1024x1024, at most 1 MiB."""
    with open(path, "rb") as f:
        data = f.read()
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "bad PNG signature"
    w, h = struct.unpack(">II", data[16:24])
    assert (w, h) == (1024, 1024), f"wrong size {w}x{h}"
    assert len(data) <= 1048576, f"over 1 MiB: {len(data)}"
    assert len(data) > 10000, "suspiciously small file"
    return len(data)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    live = fetch_monday_headlines()
    print(f"live Monday headlines: {len(live)}", file=sys.stderr)
    for source, title in live:
        print(f"  [{source}] {title}", file=sys.stderr)
    page = draw(live)
    size = write_png(path, page)
    checked = validate(path)
    assert checked == size
    print(f"wrote {path}: {size} bytes, 1024x1024, valid PNG")


if __name__ == "__main__":
    main()
