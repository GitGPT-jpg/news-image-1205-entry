#!/usr/bin/env python3
"""news-image-20261205: draw a newspaper front page summing up the world news
of Saturday 5 December 2026 and write it to $MAKEFUN_OUTPUT_DIR/entry.png.

Pure standard library (zlib PNG encoder + embedded 5x7 bitmap font), no
network, no randomness, no timestamps: two runs write identical bytes.
"""

import os
import struct
import zlib
from math import cos, pi, sin, sqrt

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (247, 243, 234)
INK = (24, 24, 28)
NAVY = (20, 33, 61)
NAVY_LT = (38, 58, 94)
GOLD = (212, 175, 55)
RED = (178, 34, 34)
WHITE = (255, 255, 255)
GREY = (110, 110, 112)
LGREY = (226, 222, 212)
BLUE = (46, 110, 180)
SKY = (135, 190, 225)
ORANGE = (232, 120, 30)
GREEN = (46, 125, 70)
BROWN = (122, 84, 52)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 bits, '1' = filled.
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
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    "*": ("00000", "00100", "10101", "01110", "10101", "00100", "00000"),
}


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def put(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(max(0, y), min(self.h, y + h)):
            base = (yy * self.w + max(0, x)) * 3
            for xx in range(max(0, x), min(self.w, x + w)):
                self.px[base], self.px[base + 1], self.px[base + 2] = c
                base += 3

    def hline(self, x, y, w, c, t=1):
        self.rect(x, y, w, t, c)

    def vline(self, x, y, h, c, t=1):
        self.rect(x, y, t, h, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.rect(x0 - t // 2, y0 - t // 2, t, t, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            dx = int(sqrt(max(0, r * r - (yy - cy) ** 2)))
            if fill:
                self.rect(cx - dx, yy, 2 * dx + 1, 1, c)
            else:
                self.put(cx - dx, yy, c)
                self.put(cx + dx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c, fill=True):
        for yy in range(cy - ry, cy + ry + 1):
            t = 1 - ((yy - cy) / ry) ** 2
            dx = int(rx * sqrt(max(0, t)))
            if fill:
                self.rect(cx - dx, yy, 2 * dx + 1, 1, c)
            else:
                self.put(cx - dx, yy, c)
                self.put(cx + dx, yy, c)

    def poly(self, pts, c):
        # Scanline fill of a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(max(0, min(ys)), min(self.h, max(ys) + 1)):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                self.rect(int(xs[i]), y, max(1, int(xs[i + 1]) - int(xs[i])), 1, c)

    def star(self, cx, cy, r_out, r_in, c):
        pts = []
        for i in range(10):
            r = r_out if i % 2 == 0 else r_in
            a = -pi / 2 + i * pi / 5
            pts.append((int(cx + r * cos(a)), int(cy + r * sin(a))))
        self.poly(pts, c)

    # ---- text ----
    def text(self, x, y, s, c, scale=2, bold=False):
        cx = x
        for ch in s:
            g = FONT.get(ch, FONT[" "])
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "1":
                        self.rect(cx + col * scale, y + row * scale, scale, scale, c)
                        if bold:
                            self.rect(cx + col * scale + 1, y + row * scale, scale, scale, c)
            cx += 6 * scale
        return cx

    def text_w(self, s, scale=2):
        return len(s) * 6 * scale - scale

    def text_center(self, y, s, c, scale=2, bold=False):
        self.text((self.w - self.text_w(s, scale)) // 2, y, s, c, scale, bold)

    def wrap(self, s, max_w, scale):
        lines, cur = [], ""
        for word in s.split(" "):
            trial = (cur + " " + word).strip()
            if self.text_w(trial, scale) <= max_w or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines


# ---------------------------------------------------------------- icons
def icon_kyiv(cv, x, y, w, h):
    # Night sky, skyline, blast starburst over Kyiv.
    cv.rect(x, y, w, h, (23, 32, 56))
    cv.star(x + w - 52, y + 34, 16, 7, GOLD)
    cv.star(x + 40, y + 26, 9, 4, WHITE)
    base = y + h - 8
    heights = [58, 92, 70, 118, 84, 64, 100, 76]
    bw = w // 8
    for i, hh in enumerate(heights):
        bx = x + i * bw + 3
        cv.rect(bx, base - hh, bw - 6, hh, (52, 66, 96))
        for wy in range(base - hh + 8, base - 10, 16):
            for wx in range(bx + 4, bx + bw - 10, 10):
                cv.rect(wx, wy, 4, 5, GOLD)
    # Blast: orange star + smoke.
    bx, by = x + w // 2 + 30, base - 128
    cv.star(bx, by, 34, 13, ORANGE)
    cv.star(bx, by, 20, 8, (255, 196, 66))
    cv.circle(bx - 34, by + 22, 13, (120, 120, 124))
    cv.circle(bx + 26, by + 30, 16, (96, 96, 100))


def icon_atom(cv, x, y, w, h):
    cv.rect(x, y, w, h, (232, 238, 244))
    cx, cy = x + w // 2, y + h // 2
    rx = min(62, w // 2 - 4)
    for ang in (0, 60, 120):
        a = ang * pi / 180
        ca, sa = cos(a), sin(a)
        for t in range(0, 360, 4):
            th = t * pi / 180
            px = int(cx + rx * cos(th) * ca - 26 * sin(th) * sa)
            py = int(cy + rx * cos(th) * sa + 26 * sin(th) * ca)
            cv.rect(px - 2, py - 2, 5, 5, RED)
    cv.circle(cx, cy, 12, NAVY)
    cv.circle(cx, cy, 5, GOLD)


def icon_flags(cv, x, y, w, h):
    cv.rect(x, y, w, h, (222, 235, 222))
    if w >= 200:
        # Two flag poles with red flags.
        for fx in (x + 26, x + w - 96):
            cv.vline(fx, y + 18, h - 40, INK, 4)
            cv.rect(fx + 4, y + 18, 62, 40, (206, 17, 38))
            cv.star(fx + 18, y + 34, 8, 3, GOLD)
            cv.star(fx + 40, y + 28, 5, 2, GOLD)
            cv.star(fx + 48, y + 40, 5, 2, GOLD)
        # Handshake arc between the flags.
        cv.line(x + 96, y + h - 46, x + w // 2, y + h - 66, NAVY, 4)
        cv.line(x + w // 2, y + h - 66, x + w - 100, y + h - 46, NAVY, 4)
        cv.circle(x + w // 2, y + h - 62, 9, GOLD)
    else:
        # Narrow box: one flag, centred, with a gold star below it.
        fx = x + w // 2 - 34
        cv.vline(fx, y + 14, h - 30, INK, 4)
        cv.rect(fx + 4, y + 14, 62, 40, (206, 17, 38))
        cv.star(fx + 18, y + 30, 8, 3, GOLD)
        cv.star(fx + 40, y + 24, 5, 2, GOLD)
        cv.star(fx + 48, y + 36, 5, 2, GOLD)
        cv.star(x + w // 2, y + h - 30, 14, 6, GOLD)


def icon_storm(cv, x, y, w, h):
    cv.rect(x, y, w, h, (70, 96, 122))
    # Rain slashes.
    for i in range(14):
        rx = x + 12 + (i * 37) % (w - 24)
        ry = y + 8 + (i * 29) % 46
        cv.line(rx, ry, rx - 10, ry + 22, (180, 210, 235), 3)
    # Tent.
    tx, ty = x + w // 2, y + h - 34
    tw = min(72, w // 2 - 6)
    cv.poly([(tx - tw, ty), (tx, ty - 62), (tx + tw, ty)], (214, 164, 96))
    cv.poly([(tx - tw, ty), (tx, ty - 62), (tx,  ty)], (190, 138, 74))
    cv.line(tx, ty - 62, tx, ty, (120, 80, 40), 3)
    cv.rect(tx - 14, ty - 26, 28, 26, (60, 48, 36))
    # Flood water.
    cv.ellipse(x + w // 2, y + h - 12, w // 2 - 6, 14, (46, 110, 180))
    cv.hline(x + 14, y + h - 16, w - 28, (160, 205, 235), 2)


def icon_scales(cv, x, y, w, h):
    cv.rect(x, y, w, h, (238, 232, 218))
    cx, cy = x + w // 2, y + 22
    span = w // 2 - 8
    cv.vline(cx, cy, h - 52, INK, 5)
    cv.hline(cx - span, cy + 8, 2 * span, INK, 5)
    cv.circle(cx, cy, 7, GOLD)
    for sgn in (-1, 1):
        px = cx + sgn * span
        cv.line(px, cy + 10, px - 20, cy + 52, INK, 3)
        cv.line(px, cy + 10, px + 20, cy + 52, INK, 3)
        cv.poly([(px - 24, cy + 52), (px + 24, cy + 52), (px, cy + 78)], GOLD)
    cv.rect(cx - 34, y + h - 22, 68, 8, INK)


def icon_volcano(cv, x, y, w, h):
    # Mountain sized to its box: peak at ~62% of the box height.
    cv.rect(x, y, w, h, (186, 220, 238))
    cv.circle(x + 30, y + 16, 12, WHITE)
    cv.circle(x + 58, y + 12, 9, WHITE)
    cx = x + w // 2
    base = y + h - 12
    mh = int(h * 0.62)
    top = base - mh
    cv.poly([(cx - 62, base), (cx - 18, top), (cx + 18, top), (cx + 62, base)], (96, 96, 98))
    cv.poly([(cx - 18, top), (cx + 18, top), (cx + 10, top + 18), (cx - 10, top + 18)], RED)
    cv.line(cx, top + 18, cx - 9, base - 8, ORANGE, 4)
    cv.line(cx, top + 18, cx + 11, base - 8, ORANGE, 4)
    cv.circle(cx - 26, top - 10, 9, (150, 150, 152))
    cv.circle(cx + 6, top - 16, 11, (130, 130, 132))
    cv.rect(x, base, w, 12, GREEN)
    for wx in range(x + 8, x + w - 8, 26):
        cv.line(wx, base + 4, wx + 12, base + 4, (30, 90, 50), 3)


# ---------------------------------------------------------------- page
STORIES = [
    dict(tag="UKRAINE", color=NAVY, icon=icon_kyiv,
         head="RUSSIAN STRIKES KILL 25 IN KYIV",
         body="German embassy damaged as missiles hit the capital. Berlin summons Russia's envoy."),
    dict(tag="RUSSIA", color=RED, icon=icon_atom,
         head="BLAST KILLS FIVE AT NUCLEAR CENTRE",
         body="Explosion at the Sarov research site. No radiation risk, officials say."),
    dict(tag="CHINA", color=(158, 28, 28), icon=icon_flags,
         head="KIM RETURNS HOME AFTER MEETING XI",
         body="North Korea's leader ends his China visit after talks with President Xi Jinping."),
    dict(tag="GAZA", color=BLUE, icon=icon_storm,
         head="WINTER STORMS FLOOD GAZA CAMPS",
         body="Winter rain swamps tents. A child dies as the crisis deepens."),
    dict(tag="HONG KONG", color=(90, 60, 120), icon=icon_scales,
         head="WONG APPEALS 10-YEAR TERM",
         body="Hong Kong activist challenges his decade-long sentence in court."),
    dict(tag="INDONESIA", color=(120, 70, 20), icon=icon_volcano,
         head="UNREST IN PAPUA KILLS 62",
         body="Autonomy protests turn deadly in Indonesia's Papua region."),
]

TICKER = ("ALSO TODAY: US SENATE PASSES EPSTEIN FILES BILL * INDIA RAISES RATES TO 6%",
          "FLU SPREADS ACROSS THE US * JUDGE BARS TRUMP FROM RAZING KENNEDY CENTER")


def draw_card(cv, x, y, w, h, st, icon_w=150):
    cv.rect(x, y, w, h, WHITE)
    cv.rect(x, y, w, h, INK)  # border via outline below (rect fills; draw frame)
    cv.rect(x + 2, y + 2, w - 4, h - 4, WHITE)
    # Tag chip.
    tw = cv.text_w(st["tag"], 2) + 16
    cv.rect(x + 12, y + 12, tw, 24, st["color"])
    cv.text(x + 20, y + 17, st["tag"], WHITE, 2, bold=True)
    # Icon.
    ix, iy = x + 12, y + 46
    ih = h - 58
    st["icon"](cv, ix, iy, icon_w, ih)
    cv.rect(ix, iy, icon_w, 1, GREY)
    cv.rect(ix, iy + ih - 1, icon_w, 1, GREY)
    # Headline + body.
    tx = ix + icon_w + 16
    twd = x + w - 14 - tx
    lines = cv.wrap(st["head"], twd, 3)
    ly = y + 50
    for ln in lines[:3]:
        cv.text(tx, ly, ln, INK, 3, bold=True)
        ly += 26
    ly += 6
    max_body = max(0, (y + h - 8 - ly) // 19)
    for ln in cv.wrap(st["body"].upper(), twd, 2)[:max_body]:
        cv.text(tx, ly, ln, (70, 70, 74), 2)
        ly += 19


def draw():
    cv = Canvas(W, H, PAPER)
    # Masthead.
    cv.rect(0, 0, W, 118, NAVY)
    cv.rect(0, 118, W, 6, RED)
    cv.text_center(16, "THE WORLD TODAY", WHITE, 7, bold=True)
    cv.text_center(84, "SATURDAY 5 DECEMBER 2026", GOLD, 3, bold=True)
    # Standfirst.
    cv.text_center(140, "THE DAY IN SIX STORIES", INK, 2, bold=True)
    cv.hline(16, 164, 992, INK, 2)

    # Lead story, full width.
    draw_card(cv, 16, 176, 992, 200, STORIES[0], icon_w=300)
    # Grid 2 x 2.
    grid = [(16, 388, 488), (520, 388, 488), (16, 580, 488), (520, 580, 488)]
    for (gx, gy, gw), st in zip(grid, STORIES[1:5]):
        draw_card(cv, gx, gy, gw, 180, st, icon_w=120)
    # Bottom strip: Indonesia, full width.
    draw_card(cv, 16, 772, 992, 132, STORIES[5], icon_w=150)
    # Ticker.
    cv.rect(0, 920, W, 46, NAVY)
    cv.text(16, 930, TICKER[0], WHITE, 2)
    cv.text(16, 949, TICKER[1], WHITE, 2)
    # Footer.
    cv.text_center(982, "WORLD NEWS IN ONE IMAGE * 5 DECEMBER 2026", GREY, 2)
    return cv


def write_png(cv, path):
    raw = bytearray()
    stride = cv.w * 3
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * stride:(y + 1) * stride]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


def main():
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out, exist_ok=True)
    write_png(draw(), os.path.join(out, "entry.png"))


if __name__ == "__main__":
    main()
