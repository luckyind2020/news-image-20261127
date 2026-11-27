#!/usr/bin/env python3
"""THE WORLD - Friday, 27 November 2026.

A one-page newspaper front page summing up the world's news of
Friday 27 November 2026, drawn from scratch in pure Python 3.13
standard library (no network, no fonts, no image libraries).

The program renders a 1024x1024 PNG to /output/entry.png (or
$MAKEFUN_OUTPUT_DIR/entry.png). It is fully deterministic: the same
bytes on every run.

Stories (all reported on 27 November 2026):
  * Black Friday: US shoppers head out; NRF projects 182.7m shoppers
    and holiday sales up 4.2% past $1 trillion; Wall Street reopens
    for a shortened session after a week that left the S&P 500 in
    correction.
  * Thanksgiving storm: a powerful storm raked the US East Coast,
    cutting power to nearly one million homes, gusts to 70 mph,
    hundreds of flights delayed; New York put off the 100th Macy's
    Thanksgiving Day Parade to Saturday.
  * Ukraine: President Trump urged Russia's leader to halt the
    fighting in Europe; Kyiv warned of a mass strike on its power
    grid; the US cleared a $621.9m F-16 package for Ukraine.
  * Middle East: Israeli strikes in southern Lebanon and Gaza, where
    five people were killed; Israel's defence chief warned one
    million Palestinians could be moved from Gaza if Hamas refuses
    to disarm.
  * Korea: Kim Jong Un called North Korea's nuclear arms
    irreversible and ordered the arsenal expanded.
  * In brief: Cairo fuel-truck fire kills at least 31; Ebola cases
    pass 12,000 in Congo; South Korea's central bank raises rates;
    Gerard Depardieu to stand trial in France.
"""

import os
import struct
import zlib
from pathlib import Path

# ---------------------------------------------------------------- font
# 5x7 bitmap font. Each glyph is 7 rows of 5 characters ('#' = ink).
FONT = {
    "A": ("..#..", ".#.#.", "#...#", "#...#", "#####", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "a": (".....", ".....", ".###.", "....#", ".####", "#...#", ".###."),
    "b": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "####."),
    "c": (".....", ".....", ".####", "#....", "#....", "#....", ".####"),
    "d": ("....#", "....#", ".####", "#...#", "#...#", "#...#", ".####"),
    "e": (".....", ".....", ".###.", "#...#", "#####", "#....", ".###."),
    "f": ("..##.", ".#..#", ".#...", "####.", ".#...", ".#...", ".#..."),
    "g": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "h": ("#....", "#....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "i": ("..#..", ".....", ".##..", "..#..", "..#..", "..#..", ".###."),
    "j": ("...#.", ".....", "..##.", "...#.", "...#.", "...#.", "...#.", ".##.."),
    "k": ("#....", "#....", "#..#.", "#.#..", "##...", "#.#..", "#..#."),
    "l": (".##..", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "m": (".....", ".....", "##.#.", "#.#.#", "#.#.#", "#.#.#", "#.#.#"),
    "n": (".....", ".....", "####.", "#...#", "#...#", "#...#", "#...#"),
    "o": (".....", ".....", ".###.", "#...#", "#...#", "#...#", ".###."),
    "p": (".....", ".....", "####.", "#...#", "#...#", "####.", "#...."),
    "q": (".....", ".....", ".####", "#...#", "#...#", ".####", "....#"),
    "r": (".....", ".....", "#.##.", "##..#", "#....", "#....", "#...."),
    "s": (".....", ".....", ".####", "#....", ".###.", "....#", "####."),
    "t": (".#...", ".#...", "####.", ".#...", ".#...", ".#...", "..##."),
    "u": (".....", ".....", "#...#", "#...#", "#...#", "#..##", ".##.#"),
    "v": (".....", ".....", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "w": (".....", ".....", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "x": (".....", ".....", "#...#", ".#.#.", "..#..", ".#.#.", "#...#"),
    "y": (".....", ".....", "#...#", "#...#", "#...#", ".####", "....#"),
    "z": (".....", ".....", "#####", "...#.", "..#..", ".#...", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "...#.", "..#..", "..#..", "..#.."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "$": ("..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."),
    "%": ("##..#", "##.#.", "...#.", "..#..", ".#...", "#.##.", "#..##"),
    "/": ("....#", "....#", "...#.", "...#.", "..#..", ".#...", "#...."),
    "+": (".....", "..#..", "..#..", ".###.", "..#..", "..#..", "....."),
    "=": (".....", ".....", ".###.", ".....", ".###.", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".#.#.", ".....", ".....", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", ".###.", "..#..", ".#.#.", "....."),
}

# ---------------------------------------------------------------- canvas
W, H = 1024, 1024
PAPER = (248, 243, 230)
INK = (17, 17, 17)
NAVY = (27, 42, 74)
RED = (176, 42, 32)
GREY = (102, 102, 102)
GOLD = (180, 140, 60)
LIGHT = (233, 226, 208)
BLUE = (52, 84, 134)


class Canvas:
    """An RGB canvas backed by a bytearray."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(w * h * 3)
        self.fill_rect(0, 0, w, h, bg)

    def set_pixel(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = color

    def fill_rect(self, x, y, w, h, color):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                i = base + (xx - max(0, x)) * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = color

    def hline(self, x, y, w, color, thick=1):
        self.fill_rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.fill_rect(x, y, thick, h, color)

    def rect_border(self, x, y, w, h, color, thick=1):
        self.fill_rect(x, y, w, thick, color)
        self.fill_rect(x, y + h - thick, w, thick, color)
        self.fill_rect(x, y, thick, h, color)
        self.fill_rect(x + w - thick, y, thick, h, color)

    def text(self, x, y, s, scale, color):
        """Draw text at top-left (x, y); returns width in pixels."""
        cx = x
        for ch in s:
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill_rect(
                            cx + col * scale, y + row * scale,
                            scale, scale, color,
                        )
            cx += 6 * scale
        return cx - x

    def text_width(self, s, scale):
        return len(s) * 6 * scale

    def text_centered(self, cx, y, s, scale, color):
        w = self.text_width(s, scale)
        self.text(cx - w // 2, y, s, scale, color)
        return w

    def wrap(self, x, y, s, scale, color, max_w, leading=None):
        """Word-wrap text inside max_w pixels; returns y after last line."""
        if leading is None:
            leading = 7 * scale + 4
        words = s.split(" ")
        lines = []
        cur = ""
        for word in words:
            trial = (cur + " " + word).strip()
            if self.text_width(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        yy = y
        for line in lines:
            self.text(x, yy, line, scale, color)
            yy += leading
        return yy


# ---------------------------------------------------------------- stories
LEAD_HEAD = "SHOPPERS STEP OUT AS WALL STREET REOPENS"
LEAD_BODY = (
    "Millions of Americans head to the shops for Black Friday, with "
    "182.7 million people expected to shop over the long weekend and "
    "holiday sales forecast up 4.2 percent to more than $1 trillion. "
    "Markets reopen for a shortened session after a week that left the "
    "S&P 500 in correction and the Nasdaq down for the year, as "
    "investors keep asking whether the AI boom is worth its price."
)

STORM_HEAD = "STORM DARKENS THANKSGIVING"
STORM_BODY = (
    "A powerful storm raked the US East Coast on Thanksgiving, cutting "
    "power to nearly one million homes as gusts hit 70 mph. Hundreds "
    "of flights were delayed and New York put off its 100th Macy's "
    "Thanksgiving Day Parade to Saturday."
)

UKRAINE_HEAD = "TRUMP TO PUTIN: END THE WAR"
UKRAINE_BODY = (
    "President Trump urged Russia's leader to halt the fighting in "
    "Europe as Kyiv warned Moscow is readying a mass strike on its "
    "power grid. Washington cleared a $621.9m F-16 package for "
    "Ukraine, paid for by European allies."
)

MIDEAST_HEAD = "ISRAEL STRIKES LEBANON AND GAZA"
MIDEAST_BODY = (
    "Israeli jets hit southern Lebanon and Gaza, where five people "
    "were killed. Israel's defence chief warned one million "
    "Palestinians could be moved from Gaza if Hamas refuses to "
    "disarm."
)

KOREA_HEAD = "KIM VOWS MORE WARHEADS"
KOREA_BODY = (
    "Kim Jong Un called North Korea's nuclear arms irreversible and "
    "ordered the arsenal expanded, days after brushing off new "
    "outreach from Washington."
)

BRIEFS = [
    "Cairo fuel-truck fire kills at least 31.",
    "Ebola cases pass 12,000 in Congo.",
    "South Korea's central bank raises rates.",
    "Depardieu to stand trial in France.",
]

EUROPE_HEAD = "MERZ TAKES ON THE EU BUDGET"
EUROPE_BODY = (
    "Germany's Friedrich Merz opposed the EU budget plan and demanded "
    "deeper cuts. Spain heads for a snap election, and Britain won "
    "Swiss-style consultative rights in new EU deals."
)


# ---------------------------------------------------------------- drawing
def draw_chart(cv, x, y, w, h):
    """A small falling-then-steady weekly market chart."""
    cv.rect_border(x, y, w, h, INK, 1)
    cv.fill_rect(x + 1, y + 1, w - 2, h - 2, (255, 255, 255))
    bars = [92, 84, 74, 60, 48, 40, 34, 38]
    bw = (w - 16) // len(bars)
    for i, v in enumerate(bars):
        bh = int((h - 24) * v / 100)
        bx = x + 8 + i * bw
        by = y + h - 8 - bh
        cv.fill_rect(bx + 1, by, bw - 3, bh, NAVY if i < 7 else RED)
    cv.text(x + 8, y + 6, "S&P 500: THE WEEK", 1, GREY)


def render():
    cv = Canvas(W, H, PAPER)
    mx = 28  # margin
    cw = W - 2 * mx  # content width

    # ---- masthead ------------------------------------------------------
    cv.fill_rect(mx, mx, cw, 132, NAVY)
    cv.hline(mx, mx + 132, cw, GOLD, 4)
    cv.text_centered(W // 2, mx + 16, "THE WORLD", 7, (255, 255, 255))
    cv.text_centered(
        W // 2, mx + 74, "FRIDAY, 27 NOVEMBER 2026", 3, (232, 196, 120)
    )
    cv.text_centered(
        W // 2, mx + 104, "THE DAY IN BRIEF  -  ONE PAGE, THE WORLD",
        2, (200, 208, 224),
    )

    # ---- lead story ----------------------------------------------------
    y = mx + 132 + 18
    cv.text(mx, y, "BLACK FRIDAY  -  MARKETS", 2, RED)
    y += 7 * 2 + 8
    y = cv.wrap(mx, y, LEAD_HEAD, 4, INK, cw)
    y += 6
    body_w = cw - 250
    y2 = cv.wrap(mx, y, LEAD_BODY, 2, INK, body_w)
    draw_chart(cv, mx + body_w + 16, y - 4, 234, y2 - y + 4)
    y = y2 + 10
    cv.hline(mx, y, cw, INK, 2)
    y += 12

    # ---- row two: storm | ukraine --------------------------------------
    col_w = (cw - 24) // 2
    x2 = mx + col_w + 24
    top = y
    cv.text(mx, y, "THE STORM", 2, RED)
    cv.text(x2, y, "UKRAINE", 2, RED)
    y += 7 * 2 + 8
    y_left = cv.wrap(mx, y, STORM_HEAD, 3, INK, col_w)
    y_right = cv.wrap(x2, y, UKRAINE_HEAD, 3, INK, col_w)
    y = max(y_left, y_right) + 6
    y_left = cv.wrap(mx, y, STORM_BODY, 2, INK, col_w)
    y_right = cv.wrap(x2, y, UKRAINE_BODY, 2, INK, col_w)
    y = max(y_left, y_right) + 10
    cv.vline(mx + col_w + 12, top, y - top - 10, LIGHT, 1)
    cv.hline(mx, y, cw, INK, 2)
    y += 12

    # ---- row three: mideast | korea | in brief -------------------------
    col3 = (cw - 48) // 3
    x_b = mx + col3 + 24
    x_c = mx + 2 * (col3 + 24)
    top = y
    cv.text(mx, y, "MIDDLE EAST", 2, RED)
    cv.text(x_b, y, "KOREA", 2, RED)
    cv.text(x_c, y, "WORLD IN BRIEF", 2, RED)
    y += 7 * 2 + 8
    y_a = cv.wrap(mx, y, MIDEAST_HEAD, 2, INK, col3)
    y_b = cv.wrap(x_b, y, KOREA_HEAD, 2, INK, col3)
    y = max(y_a, y_b) + 6
    y_a = cv.wrap(mx, y, MIDEAST_BODY, 2, INK, col3)
    y_b = cv.wrap(x_b, y, KOREA_BODY, 2, INK, col3)
    yy = y
    for brief in BRIEFS:
        yy = cv.wrap(x_c, yy, "- " + brief, 2, INK, col3)
        yy += 4
    y = max(y_a, y_b, yy) + 10
    cv.vline(mx + col3 + 12, top, y - top - 10, LIGHT, 1)
    cv.vline(x_b - 12, top, y - top - 10, LIGHT, 1)
    cv.hline(mx, y, cw, INK, 2)
    y += 12

    # ---- row four: europe (full width) ---------------------------------
    cv.text(mx, y, "EUROPE", 2, RED)
    y += 7 * 2 + 8
    y = cv.wrap(mx, y, EUROPE_HEAD, 3, INK, cw)
    y += 6
    y = cv.wrap(mx, y, EUROPE_BODY, 2, INK, cw)
    y += 10
    cv.hline(mx, y, cw, INK, 2)
    y += 10

    # ---- footer ---------------------------------------------------------
    cv.text_centered(
        W // 2, y, "Compiled from wire reports  -  Friday 27 November 2026",
        2, GREY,
    )
    return cv


# ---------------------------------------------------------------- PNG out
def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    out += struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)
    return out


def to_png(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        start = yy * cv.w * 3
        raw += cv.px[start:start + cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    png = to_png(render())
    (out_dir / "entry.png").write_bytes(png)


if __name__ == "__main__":
    main()
