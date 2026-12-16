#!/usr/bin/env python3
"""Snowman on His First Beach Job: The Melting Ice Cream Seller.

make.fun program/v1 entry. Draws one original 1024x1024 picture with the
standard library only and writes it to entry.png in the output directory
(/output by default, or $MAKEFUN_OUTPUT_DIR when set).

The gag, in one glance: on his very first beach shift (DAY 1 badge, $4
cones) a brave snowman is serving a child a cone whose scoop is his own
melting hand -- twig fingers and all -- while his carrot nose droops,
melt drips off his chin, and a puddle spreads under him. He is still
grinning and waving.
"""

import math
import os
import struct
import zlib

S = 2  # supersampling factor; drawn at 2048, averaged down to 1024
W = 1024 * S
H = 1024 * S

INK = (43, 54, 74)
WHITE = (255, 255, 255)
SNOW = (250, 253, 255)
SNOW_SH = (203, 226, 244)
CARROT = (245, 124, 32)
CARROT_D = (214, 92, 18)
RED = (232, 72, 72)
RED_D = (196, 48, 52)
TEAL = (32, 160, 170)
TEAL_D = (18, 118, 132)
SAND = (246, 214, 138)
SAND_D = (232, 192, 104)
WOOD = (146, 96, 54)
WOOD_D = (110, 68, 36)
PINK = (255, 171, 186)
YELLOW = (255, 209, 64)
MELT = (168, 216, 245)
CONE = (222, 160, 86)
CONE_D = (178, 118, 54)
SKIN = (255, 205, 160)
CAP = (64, 140, 220)

buf = bytearray(W * H * 3)


def sc(v):
    return int(round(v * S))


def set_px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i:i + 3] = bytes(c)


def hline(x0, x1, y, c):
    if y < 0 or y >= H:
        return
    x0 = max(0, x0)
    x1 = min(W - 1, x1)
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    buf[i:i + (x1 - x0 + 1) * 3] = bytes(c) * (x1 - x0 + 1)


def rect(x0, y0, x1, y1, c):
    # x1/y1 are inclusive in 1024-space; fill every supersampled row/column
    for y in range(sc(y0), sc(y1 + 1)):
        hline(sc(x0), sc(x1 + 1) - 1, y, c)


def disc(cx, cy, r, c):
    cx, cy, r = sc(cx), sc(cy), sc(r)
    for dy in range(-r, r + 1):
        dx = int(math.sqrt(max(0, r * r - dy * dy)))
        hline(cx - dx, cx + dx, cy + dy, c)


def ellipse(cx, cy, rx, ry, c):
    cx, cy, rx, ry = sc(cx), sc(cy), sc(rx), sc(ry)
    for dy in range(-ry, ry + 1):
        t = 1.0 - (dy * dy) / float(ry * ry)
        dx = int(rx * math.sqrt(max(0.0, t)))
        hline(cx - dx, cx + dx, cy + dy, c)


def poly(points, c):
    pts = [(sc(x), sc(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(min(ys), max(ys) + 1):
        nodes = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(x0 + (y - y0) * (x1 - x0) / float(y1 - y0))
        nodes.sort()
        for i in range(0, len(nodes) - 1, 2):
            hline(int(nodes[i]), int(nodes[i + 1]), y, c)


def line(x0, y0, x1, y1, w, c):
    steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * S))
    for i in range(steps + 1):
        t = i / float(steps)
        disc(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w / 2.0, c)


def arc(cx, cy, r, a0, a1, w, c):
    steps = max(4, int(abs(a1 - a0) * r * S / 2))
    for i in range(steps + 1):
        a = a0 + (a1 - a0) * i / float(steps)
        disc(cx + r * math.cos(a), cy + r * math.sin(a), w / 2.0, c)


def out_disc(cx, cy, r, fill, ow=3.0):
    disc(cx, cy, r + ow, INK)
    disc(cx, cy, r, fill)


def out_ellipse(cx, cy, rx, ry, fill, ow=3.0):
    ellipse(cx, cy, rx + ow, ry + ow, INK)
    ellipse(cx, cy, rx, ry, fill)


def out_poly(points, fill, ow=3.0):
    # outline by stamping the edges, then fill
    poly(points, fill)
    n = len(points)
    for i in range(n):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % n]
        line(x0, y0, x1, y1, ow * 2, INK)


def cloud(cx, cy, s):
    for dx, dy, r in ((-46, 6, 30), (-14, -10, 38), (24, -4, 34), (52, 8, 26)):
        disc(cx + dx * s, cy + dy * s, r * s, WHITE)
    rect(cx - 70 * s, cy + 2 * s, cx + 72 * s, cy + 22 * s, WHITE)


def gull(cx, cy, s):
    arc(cx - 16 * s, cy, 16 * s, math.pi * 1.15, math.pi * 1.85, 3.5, INK)
    arc(cx + 16 * s, cy, 16 * s, math.pi * 1.15, math.pi * 1.85, 3.5, INK)


FONT = {
    "I": ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    "C": ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    "E": ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "D": ["11100", "10010", "10001", "10001", "10001", "10010", "11100"],
    "Y": ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    "1": ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    "$": ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    "4": ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    "3": ["11110", "00001", "00001", "01110", "00001", "00001", "11110"],
    " ": ["00000"] * 7,
}


def text(x, y, s, scale, c):
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for gy, row in enumerate(glyph):
            for gx, bit in enumerate(row):
                if bit == "1":
                    rect(cx + gx * scale, y + gy * scale,
                         cx + (gx + 1) * scale - 1, y + (gy + 1) * scale - 1, c)
        cx += 6 * scale
    return cx - x


def text_centered(cx, y, s, scale, c):
    w = len(s) * 6 * scale - scale
    text(cx - w / 2.0, y, s, scale, c)


def draw():
    # ---- sky, sun, sea, sand ----
    for y in range(0, 330):
        t = y / 330.0
        c = (int(110 + 80 * t), int(190 + 45 * t), int(248 - 8 * t))
        rect(0, y, 1023, y, c)
    for a in range(12):
        ang = a * math.pi / 6.0
        line(140 + 92 * math.cos(ang), 128 + 92 * math.sin(ang),
             140 + 128 * math.cos(ang), 128 + 128 * math.sin(ang), 9, YELLOW)
    out_disc(140, 128, 78, YELLOW, 3)
    disc(118, 106, 14, (255, 232, 140))
    cloud(430, 96, 1.0)
    cloud(800, 150, 0.8)
    cloud(650, 60, 0.6)
    gull(520, 180, 1.0)
    gull(610, 215, 0.7)
    gull(330, 230, 0.8)

    rect(0, 330, 1023, 486, TEAL)
    rect(0, 330, 1023, 344, (120, 215, 220))
    for row, yy in enumerate((368, 404, 442)):
        for k in range(9):
            x0 = 30 + k * 118 + (row % 2) * 40
            arc(x0, yy, 26, math.pi * 1.05, math.pi * 1.95, 4, (200, 245, 245))
    rect(0, 486, 1023, 1023, SAND)
    rect(0, 486, 1023, 502, (252, 232, 170))
    seed = 1234567
    for _ in range(420):
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        x = seed % 1024
        seed = (seed * 1103515245 + 12345) % (2 ** 31)
        y = 510 + seed % 500
        disc(x, y, 2.2, SAND_D)

    # ---- melt puddle under the snowman ----
    ellipse(618, 920, 252, 46, MELT)
    ellipse(618, 916, 252, 44, (196, 231, 252))
    ellipse(520, 928, 90, 18, MELT)
    ellipse(726, 930, 80, 16, MELT)
    disc(492, 934, 11, INK)          # a coal button, already lost to the puddle
    disc(488, 930, 3.5, WHITE)

    # ---- ice-cream cart (left) ----
    line(258, 470, 258, 700, 10, WOOD_D)
    # umbrella: alternating wedges
    for i in range(8):
        a0 = math.pi + i * math.pi / 8.0
        a1 = math.pi + (i + 1) * math.pi / 8.0
        pts = [(258, 470)]
        for k in range(7):
            a = a0 + (a1 - a0) * k / 6.0
            pts.append((258 + 196 * math.cos(a), 470 + 150 * math.sin(a)))
        poly(pts, RED if i % 2 == 0 else WHITE)
    for i in range(9):
        a = math.pi + i * math.pi / 8.0
        line(258, 470, 258 + 196 * math.cos(a), 470 + 150 * math.sin(a), 3, INK)
    disc(258, 466, 9, INK)
    # cart body
    out_poly([(120, 660), (396, 660), (396, 856), (120, 856)], WHITE, 3)
    rect(120, 660, 396, 692, RED)
    rect(120, 824, 396, 856, TEAL)
    line(120, 660, 396, 660, 5, INK)
    line(120, 856, 396, 856, 5, INK)
    # tubs on top
    for tx, tc in ((168, PINK), (258, (150, 225, 170)), (348, (170, 210, 255))):
        out_disc(tx, 650, 34, tc, 3)
        disc(tx - 10, 640, 9, WHITE)
    # sign
    out_poly([(142, 706), (374, 706), (374, 788), (142, 788)], (255, 246, 214), 3)
    text_centered(258, 728, "ICE CREAM", 3.8, RED_D)
    # price tag
    out_disc(392, 712, 34, YELLOW, 3)
    text_centered(392, 700, "$4", 5.0, INK)
    # wheels
    for wx in (170, 346):
        out_disc(wx, 884, 30, INK, 2)
        disc(wx, 884, 12, (190, 200, 210))
    line(120, 856, 170, 884, 6, INK)
    line(396, 856, 346, 884, 6, INK)

    # thermometer stuck in the sand: 31 degrees and climbing
    out_poly([(440, 688), (466, 688), (466, 800), (440, 800)], WHITE, 3)
    rect(449, 706, 457, 792, RED)
    out_disc(453, 806, 17, RED, 3)
    for ty in (716, 736, 756, 776):
        line(458, ty, 464, ty, 3, INK)
    text(472, 700, "31", 3.2, RED_D)

    # ---- snowman (right of cart, in his puddle) ----
    # body
    out_ellipse(618, 812, 148, 108, SNOW, 3.5)
    ellipse(618, 852, 120, 62, SNOW_SH)
    out_ellipse(618, 812, 148, 108, SNOW, 0.1)
    ellipse(566, 776, 52, 30, WHITE)
    out_disc(618, 636, 104, SNOW, 3.5)
    disc(578, 600, 26, WHITE)
    # melting bottom edge drips
    for dx in (-110, -56, 6, 64, 116):
        ellipse(618 + dx, 906, 13, 22, SNOW)
    # apron, with straps over his shoulders
    line(566, 600, 592, 548, 7, TEAL_D)
    line(670, 600, 644, 548, 7, TEAL_D)
    poly([(552, 596), (684, 596), (700, 724), (536, 724)], TEAL)
    line(552, 596, 684, 596, 5, INK)
    line(536, 724, 700, 724, 5, INK)
    line(552, 596, 536, 724, 5, INK)
    line(684, 596, 700, 724, 5, INK)
    rect(586, 676, 650, 702, TEAL_D)
    line(586, 676, 650, 676, 4, INK)
    # DAY 1 badge
    out_disc(664, 622, 40, YELLOW, 3)
    text_centered(664, 602, "DAY", 2.9, INK)
    text_centered(664, 626, "1", 2.9, INK)
    # coal buttons peeking below apron
    disc(618, 760, 10, INK)
    disc(618, 800, 10, INK)

    # waving arm (viewer left): brave pretense
    line(530, 620, 446, 520, 11, WOOD)
    line(446, 520, 424, 478, 8, WOOD)
    line(446, 520, 466, 482, 8, WOOD)
    line(446, 520, 446, 476, 8, WOOD)

    # serving arm (viewer right): ends in the cone he is handing over
    line(700, 626, 790, 586, 11, WOOD)
    line(790, 586, 824, 566, 8, WOOD)
    # cone
    out_poly([(800, 586), (884, 586), (842, 700)], CONE, 3)
    line(812, 612, 866, 612, 3, CONE_D)
    line(822, 640, 856, 640, 3, CONE_D)
    line(820, 596, 848, 660, 3, CONE_D)
    line(864, 596, 838, 660, 3, CONE_D)
    # the scoop: his own melting hand, twig fingers poking out of it
    out_disc(842, 552, 52, SNOW, 3.5)
    ellipse(842, 592, 44, 16, SNOW)
    disc(824, 536, 12, WHITE)
    line(828, 508, 820, 478, 7, WOOD)
    line(846, 504, 846, 472, 7, WOOD)
    line(864, 510, 874, 482, 7, WOOD)
    # melt drip running off the scoop, down the cone
    ellipse(884, 592, 9, 26, SNOW)
    disc(886, 630, 8, SNOW)
    ellipse(852, 720, 8, 18, MELT)

    # head
    out_disc(618, 428, 96, SNOW, 3.5)
    disc(582, 392, 24, WHITE)
    # straw boater, sliding as it melts under it
    ellipse(618, 348, 118, 26, (244, 214, 120))
    ellipse(618, 348, 118, 26, (244, 214, 120))
    poly([(556, 348), (680, 348), (664, 300), (572, 300)], (244, 214, 120))
    rect(560, 332, 676, 348, RED)
    line(500, 348, 736, 348, 5, INK)
    ellipse(728, 362, 9, 20, SNOW)   # melt drip off the hat brim
    disc(730, 390, 6, MELT)
    # eyes: brave, glancing up at the sun
    disc(580, 424, 10, INK)
    disc(652, 424, 10, INK)
    disc(576, 420, 3.5, WHITE)
    disc(648, 420, 3.5, WHITE)
    arc(580, 410, 16, math.pi * 1.15, math.pi * 1.8, 4, INK)
    arc(652, 410, 16, math.pi * 1.2, math.pi * 1.85, 4, INK)
    # cheeks
    ellipse(552, 462, 18, 11, PINK)
    ellipse(684, 462, 18, 11, PINK)
    # carrot nose, drooping in the heat
    out_poly([(616, 440), (698, 450), (706, 468), (618, 462)], CARROT, 2.5)
    poly([(698, 450), (728, 492), (706, 468)], CARROT_D)
    line(646, 447, 644, 458, 3, CARROT_D)
    line(672, 452, 670, 463, 3, CARROT_D)
    disc(722, 506, 6, MELT)
    # brave grin
    arc(618, 462, 34, math.pi * 0.15, math.pi * 0.85, 5, INK)
    disc(586, 480, 4.5, INK)
    disc(650, 480, 4.5, INK)
    # melt drips off chin and cheek
    ellipse(580, 522, 9, 20, SNOW)
    disc(582, 552, 7, SNOW)
    ellipse(668, 518, 8, 16, SNOW)

    # ---- child customer reaching for the cone ----
    out_disc(934, 742, 44, SKIN, 3)
    arc(934, 730, 44, math.pi, 2 * math.pi, 14, CAP)   # cap
    rect(966, 724, 1006, 736, CAP)
    disc(920, 748, 5, INK)
    disc(948, 748, 5, INK)
    arc(934, 754, 14, math.pi * 0.15, math.pi * 0.85, 4, INK)
    ellipse(908, 762, 9, 6, PINK)
    ellipse(960, 762, 9, 6, PINK)
    poly([(900, 786), (968, 786), (978, 884), (890, 884)], (255, 150, 90))
    line(900, 786, 968, 786, 5, INK)
    line(906, 808, 852, 720, 19, INK)   # reaching arm, up toward the cone
    line(906, 808, 852, 720, 12, SKIN)
    out_disc(850, 714, 13, SKIN, 2.5)
    line(966, 800, 992, 856, 12, SKIN)
    rect(902, 884, 928, 940, CAP)
    rect(942, 884, 968, 940, CAP)
    ellipse(910, 946, 20, 8, RED)
    ellipse(962, 946, 20, 8, RED)

    # a few sparkles of heat / sea light
    for sx, sy in ((240, 300), (760, 260), (880, 330), (120, 560)):
        line(sx - 12, sy, sx + 12, sy, 4, WHITE)
        line(sx, sy - 12, sx, sy + 12, 4, WHITE)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            r = g = b = 0
            for dy in (0, 1):
                base = ((2 * y + dy) * W + 2 * x) * 3
                r += buf[base] + buf[base + 3]
                g += buf[base + 1] + buf[base + 4]
                b += buf[base + 2] + buf[base + 5]
            i = (y * 1024 + x) * 3
            out[i] = r // 4
            out[i + 1] = g // 4
            out[i + 2] = b // 4
    return out


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def encode_png(rgb):
    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw.extend(rgb[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    draw()
    png = encode_png(downsample())
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    out_path = os.path.join(out_dir, "entry.png")
    with open(out_path, "wb") as fh:
        fh.write(png)
    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != png:
        raise SystemExit("entry.png read-back mismatch")
    if not (written.startswith(b"\x89PNG\r\n\x1a\n") and len(written) <= 1048576):
        raise SystemExit("entry.png outside the PNG / 1 MiB gate")
    width, height = struct.unpack(">II", written[16:24])
    if (width, height) != (1024, 1024):
        raise SystemExit("entry.png is not 1024x1024")


if __name__ == "__main__":
    main()
