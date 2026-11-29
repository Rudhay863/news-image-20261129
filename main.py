#!/usr/bin/env python3
"""news-image-20261129: one image summing up the world news of
Sunday 29 November 2026. Pure stdlib, no network, deterministic.

Draws a newspaper-style front page: a masthead naming the day,
six verified stories from six regions/fields, and a footer strip
with two more items reported the same day. Writes entry.png
(1024x1024, <= 1 MiB) to MAKEFUN_OUTPUT_DIR or /output.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
CREAM = (246, 241, 231)
PAPER = (255, 255, 255)
INK = (22, 22, 22)
NAVY = (22, 35, 63)
GOLD = (232, 184, 75)
GREY = (110, 110, 105)
LINE = (200, 196, 186)

TEAL = (14, 124, 123)
RED = (192, 57, 43)
GREEN = (46, 125, 50)
AMBER = (217, 119, 6)
BLUE = (59, 91, 219)
PURPLE = (108, 74, 182)
WHITE = (255, 255, 255)

# ------------------------------------------------------- 5x7 bitmap font
# Each glyph: 7 rows of 5 bits, '#' = on. Uppercase + digits + punctuation.
FONT = {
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
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def wrap_text(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    lines, cur = [], ""
    for word in text.split(" "):
        if cur and len(cur) + 1 + len(word) > max_chars:
            lines.append(cur)
            cur = word
        else:
            cur = cur + " " + word if cur else word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            base = (yy * self.w + x) * 3
            for xx in range(w):
                i = base + xx * 3
                self.px[i], self.px[i + 1], self.px[i + 2] = c

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        x, y = x0, y0
        while True:
            self.rect(x - t // 2, y - t // 2, t, t, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x += sx
            if e2 < dx:
                err += dx
                y += sy

    def circle(self, cx, cy, r, c, fill=False):
        if fill:
            for yy in range(cy - r, cy + r + 1):
                half = int((r * r - (yy - cy) ** 2) ** 0.5)
                self.rect(cx - half, yy, half * 2 + 1, 1, c)
        else:
            x, y, d = 0, r, 3 - 2 * r
            while x <= y:
                for px, py in ((cx + x, cy + y), (cx - x, cy + y),
                               (cx + x, cy - y), (cx - x, cy - y),
                               (cx + y, cy + x), (cx - y, cy + x),
                               (cx + y, cy - x), (cx - y, cy - x)):
                    self.set(px, py, c)
                if d < 0:
                    d += 4 * x + 6
                else:
                    d += 4 * (x - y) + 10
                    y -= 1
                x += 1

    def ellipse(self, cx, cy, rx, ry, c, fill=False):
        for yy in range(cy - ry, cy + ry + 1):
            t = 1 - ((yy - cy) / ry) ** 2
            if t < 0:
                continue
            half = int(rx * t ** 0.5)
            if fill:
                self.rect(cx - half, yy, half * 2 + 1, 1, c)
            else:
                self.set(cx - half, yy, c)
                self.set(cx + half, yy, c)

    def text(self, x, y, s, c, scale=2):
        """Draw uppercase text; unknown chars render as space."""
        cx = x
        for ch in s.upper():
            glyph = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale,
                                  scale, scale, c)
            cx += 6 * scale
        return cx

    def text_centered(self, cx, y, s, c, scale=2):
        self.text(cx - text_width(s, scale) // 2, y, s, c, scale)


# ------------------------------------------------------------------- icons
def icon_ballot(cv, x, y, s, fg, bg):
    # ballot box: white face, tick in the tile colour
    cv.rect(x + 8, y + 14, s - 16, s - 22, fg)
    cv.line(x + 18, y + 34, x + 27, y + 43, bg, 4)
    cv.line(x + 27, y + 43, x + 44, y + 22, bg, 4)
    cv.rect(x + 22, y + 6, s - 44, 6, fg)


def icon_flag(cv, x, y, s, fg, bg):
    # three horizontal stripes (Spain)
    cv.rect(x + 9, y + 13, s - 18, 11, (178, 34, 34))
    cv.rect(x + 9, y + 25, s - 18, 14, (255, 209, 0))
    cv.rect(x + 9, y + 40, s - 18, 11, (178, 34, 34))


def icon_ball(cv, x, y, s, fg, bg):
    # tennis ball: white disc, seams in the tile colour
    cx, cy = x + s // 2, y + s // 2
    cv.circle(cx, cy, 22, fg, fill=True)
    cv.line(cx - 18, cy - 12, cx + 4, cy + 16, bg, 3)
    cv.line(cx + 18, cy - 12, cx - 4, cy + 16, bg, 3)


def icon_burst(cv, x, y, s, fg, bg):
    cx, cy = x + s // 2, y + s // 2
    for ang in range(0, 360, 30):
        import math
        r = math.radians(ang)
        cv.line(cx, cy, cx + int(24 * math.cos(r)), cy + int(24 * math.sin(r)),
                fg, 3)
    cv.circle(cx, cy, 7, fg, fill=True)


def icon_quake(cv, x, y, s, fg, bg):
    pts = [(x + 8, y + 40), (x + 18, y + 22), (x + 26, y + 44),
           (x + 36, y + 18), (x + 44, y + 44), (x + 54, y + 26)]
    for a, b in zip(pts, pts[1:]):
        cv.line(a[0], a[1], b[0], b[1], fg, 4)
    cv.line(x + 14, y + 52, x + 30, y + 52, fg, 3)
    cv.line(x + 38, y + 52, x + 50, y + 52, fg, 3)


def icon_unity(cv, x, y, s, fg, bg):
    cv.circle(x + 24, y + 32, 15, fg, fill=False)
    cv.circle(x + 40, y + 32, 15, fg, fill=False)


# ------------------------------------------------------------------ stories
# All six verified from live reporting on 29 Nov 2026 (see build-notes.md).
STORIES = [
    dict(tag="TAIWAN  -  POLITICS", color=TEAL, icon="ballot",
         head="KMT WINS IN TAIWAN",
         sub="NUCLEAR VOTE PASSES",
         body="Opposition takes 11 of 22 mayor posts; voters back nuclear power, 62% yes."),
    dict(tag="SPAIN  -  ELECTION", color=RED, icon="flag",
         head="SPAIN VOTES TODAY",
         sub="SNAP ELECTION",
         body="38.7m voters, 350 seats in play; polls open 09:00-20:00 CET."),
    dict(tag="DAVIS CUP  -  SPORT", color=GREEN, icon="ball",
         head="SPAIN INTO DAVIS",
         sub="CUP FINAL",
         body="Alcaraz stars in a 2-0 win over Britain in Bologna; final awaits."),
    dict(tag="AFGHANISTAN  -  TRAGEDY", color=AMBER, icon="burst",
         head="BLAST KILLS 10 AT",
         sub="AFGHAN SCHOOL",
         body="Explosives depot blast in Kunar wounds 110, mostly children."),
    dict(tag="CALIFORNIA  -  QUAKE", color=BLUE, icon="quake",
         head="QUAKE SHAKES L.A.",
         sub="MAG 5.0 OFFSHORE",
         body="Magnitude 5.0 offshore; tremors felt across Los Angeles."),
    dict(tag="ISRAEL  -  POLITICS", color=PURPLE, icon="unity",
         head="NETANYAHU OFFERS",
         sub="RIVAL TOP JOB",
         body="Eisenkot offered first turn as PM in unity deal; talks stall on rotation."),
]

ICONS = {"ballot": icon_ballot, "flag": icon_flag, "ball": icon_ball,
         "burst": icon_burst, "quake": icon_quake, "unity": icon_unity}


def draw_card(cv, x, y, w, h, st):
    cv.rect(x, y, w, h, PAPER)
    cv.rect(x, y, w, 2, LINE)
    cv.rect(x, y + h - 2, w, 2, LINE)
    cv.rect(x, y, 2, h, LINE)
    cv.rect(x + w - 2, y, 2, h, LINE)
    cv.rect(x + 2, y + 2, 10, h - 4, st["color"])
    # icon tile
    ix, iy, s = x + 26, y + 20, 64
    cv.rect(ix, iy, s, s, st["color"])
    ICONS[st["icon"]](cv, ix, iy, s, WHITE, st["color"])
    # tag
    cv.text(x + 106, y + 26, st["tag"], st["color"], 2)
    cv.hline(x + 106, y + 48, w - 130, LINE, 2)
    # headline (scale 4, two lines; the second line in the story colour)
    hy = y + 100
    cv.text(x + 26, hy, st["head"], INK, 4)
    if st["sub"]:
        cv.text(x + 26, hy + 34, st["sub"], st["color"], 4)
    # body (scale 2, wrapped, up to 3 lines)
    lines = wrap_text(st["body"], 36)
    by = y + 178 if st["sub"] else y + 150
    for i, ln in enumerate(lines[:3]):
        cv.text(x + 26, by + i * 18, ln, (60, 60, 60), 2)


def draw_globe(cv, cx, cy, r, c):
    cv.circle(cx, cy, r, c, fill=False)
    cv.ellipse(cx, cy, r, r // 2, c)
    cv.ellipse(cx, cy, r // 2, r, c)
    cv.hline(cx - r, cy, r * 2, c, 2)


def build():
    cv = Canvas(W, H, CREAM)
    # ---- masthead
    cv.rect(0, 0, W, 150, NAVY)
    cv.rect(0, 150, W, 4, GOLD)
    draw_globe(cv, 78, 75, 42, GOLD)
    cv.text(140, 26, "THE WORLD IN ONE DAY", WHITE, 5)
    cv.text(140, 84, "SUNDAY 29 NOVEMBER 2026", GOLD, 4)
    # ---- standfirst strip
    cv.text_centered(W // 2, 170,
                     "SIX STORIES, SIX REGIONS - AS REPORTED TODAY", INK, 2)
    # ---- story grid: 2 cols x 3 rows
    cw, ch, gap, mx = 484, 232, 16, 20
    top = 200
    for i, st in enumerate(STORIES):
        x = mx + (i % 2) * (cw + gap)
        y = top + (i // 2) * (ch + gap)
        draw_card(cv, x, y, cw, ch, st)
    # ---- footer strip
    fy = 928
    cv.rect(0, fy, W, H - fy, NAVY)
    cv.text(20, fy + 16,
            "ALSO TODAY: MACY'S 100TH PARADE STEPS OFF A DAY LATE AFTER STORM",
            WHITE, 2)
    cv.text(20, fy + 38,
            "GUKESH-SINDAROV GAME 4 DRAWN, 2-2 - ALL STORIES FIRST REPORTED 29 NOV 2026.",
            (200, 205, 220), 2)
    cv.text(20, fy + 60,
            "SOURCES: TAIWAN CEC, REUTERS, BBC, THE HINDU.",
            (200, 205, 220), 2)
    return cv


# --------------------------------------------------------------------- png
def chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(cv, path):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    size = write_png(build(), path)
    print(f"wrote {path} ({size} bytes)")


if __name__ == "__main__":
    main()
