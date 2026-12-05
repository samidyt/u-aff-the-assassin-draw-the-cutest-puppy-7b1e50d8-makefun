#!/usr/bin/env python3
"""Draw the Cutest Puppy — pure-stdlib entry for make.fun.

A golden cartoon pup, front-on, filling the frame: huge glossy eyes with
sparkle highlights + lashes, long floppy caramel ears, cream muzzle, pink
bow on one ear, blush cheeks, open mouth with pink tongue out, two little
front paws with toes tucked under the chin, floating hearts + paw prints on
a warm peach gradient.

Stdlib only: no Pillow, no third-party imports at all. Own software
rasterizer (2x supersampling + box downscale for antialiasing) and own PNG
encoder (zlib + struct, filter 2 / Up). Deterministic: no randomness.

Writes entry.png (1024x1024) to $MAKEFUN_OUTPUT_DIR (default /output).
"""

import math
import os
import struct
import zlib

S = 2                 # supersample factor
W = 1024 * S          # canvas width, supersampled pixels
H = 1024 * S

# ---------------------------------------------------------------- canvas
buf = [bytearray(W * 3) for _ in range(H)]


def _px(rgb):
    return bytes((rgb[0] & 255, rgb[1] & 255, rgb[2] & 255))


def vgrad(top, bottom):
    """Vertical gradient, top colour -> bottom colour."""
    for y in range(H):
        t = y / (H - 1)
        r = round(top[0] + (bottom[0] - top[0]) * t)
        g = round(top[1] + (bottom[1] - top[1]) * t)
        b = round(top[2] + (bottom[2] - top[2]) * t)
        buf[y][:] = bytes((r, g, b)) * W


def _blend_row(y, x0, x1, rgb, alpha):
    row = buf[y]
    ia = 1.0 - alpha
    r, g, b = rgb
    for x in range(x0, x1):
        i = x * 3
        row[i] = int(r * alpha + row[i] * ia + 0.5)
        row[i + 1] = int(g * alpha + row[i + 1] * ia + 0.5)
        row[i + 2] = int(b * alpha + row[i + 2] * ia + 0.5)


def _span(y, x0, x1, rgb, alpha=1.0):
    """Fill a horizontal span of supersampled row y (float x, supersampled)."""
    if y < 0 or y >= H or x1 <= x0:
        return
    x0 = max(0, int(x0))
    x1 = min(W, int(x1))
    if x1 <= x0:
        return
    if alpha >= 1.0:
        buf[y][x0 * 3:x1 * 3] = _px(rgb) * (x1 - x0)
    else:
        _blend_row(y, x0, x1, rgb, alpha)


# -------------------------------------------------------------- primitives
# All shape coordinates are in 1024-space; each primitive scales by S.


def ellipse(cx, cy, rx, ry, rgb, alpha=1.0):
    cx *= S
    cy *= S
    rx *= S
    ry *= S
    y0 = max(0, int(cy - ry))
    y1 = min(H, int(cy + ry) + 1)
    for y in range(y0, y1):
        dy = (y + 0.5 - cy) / ry
        d = 1.0 - dy * dy
        if d <= 0:
            continue
        dx = rx * math.sqrt(d)
        _span(y, cx - dx, cx + dx, rgb, alpha)


def disc(cx, cy, r, rgb, alpha=1.0):
    ellipse(cx, cy, r, r, rgb, alpha)


def ellipse_rot(cx, cy, rx, ry, angle_deg, rgb, alpha=1.0):
    """Filled ellipse rotated by angle_deg (clockwise, y-down screen)."""
    th = math.radians(angle_deg)
    c = math.cos(th)
    s = math.sin(th)
    cx *= S
    cy *= S
    rx *= S
    ry *= S
    R = math.hypot(rx, ry)
    y0 = max(0, int(cy - R))
    y1 = min(H, int(cy + R) + 1)
    irx2 = 1.0 / (rx * rx)
    iry2 = 1.0 / (ry * ry)
    A = c * c * irx2 + s * s * iry2
    for y in range(y0, y1):
        dy = y + 0.5 - cy
        B = 2.0 * dy * c * s * (irx2 - iry2)
        Cc = dy * dy * (s * s * irx2 + c * c * iry2) - 1.0
        discr = B * B - 4 * A * Cc
        if discr <= 0:
            continue
        sq = math.sqrt(discr)
        _span(y, cx + (-B - sq) / (2 * A), cx + (-B + sq) / (2 * A),
              rgb, alpha)


def polygon(points, rgb, alpha=1.0):
    pts = [(x * S, y * S) for x, y in points]
    ys = [p[1] for p in pts]
    y0 = max(0, int(min(ys)))
    y1 = min(H, int(max(ys)) + 1)
    n = len(pts)
    for y in range(y0, y1):
        yc = y + 0.5
        xs = []
        for i in range(n):
            x0, y0p = pts[i]
            x1, y1p = pts[(i + 1) % n]
            if (y0p <= yc < y1p) or (y1p <= yc < y0p):
                xs.append(x0 + (yc - y0p) * (x1 - x0) / (y1p - y0p))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            _span(y, xs[i], xs[i + 1], rgb, alpha)


def line(x0, y0, x1, y1, width, rgb):
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    steps = max(2, int(length / max(1.0, width * 0.5)) + 1)
    for i in range(steps + 1):
        t = i / steps
        disc(x0 + dx * t, y0 + dy * t, width / 2.0, rgb)


def arc(cx, cy, r, a0_deg, a1_deg, width, rgb):
    """Polyline arc; angles in degrees, y-down (90 deg = straight down)."""
    a0 = math.radians(a0_deg)
    a1 = math.radians(a1_deg)
    sweep = a1 - a0
    steps = max(4, int(abs(sweep) * r / 4.0) + 1)
    for i in range(steps + 1):
        a = a0 + sweep * i / steps
        disc(cx + r * math.cos(a), cy + r * math.sin(a), width / 2.0, rgb)


def heart(cx, cy, s, rgb, alpha=1.0):
    pts = []
    for i in range(65):
        t = 2 * math.pi * i / 64
        x = 16 * math.sin(t) ** 3
        y = (13 * math.cos(t) - 5 * math.cos(2 * t)
             - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 16.0, cy - y * s / 16.0))
    polygon(pts, rgb, alpha)


def pawprint(cx, cy, s, rgb, alpha=0.9):
    ellipse(cx, cy + 0.18 * s, 0.42 * s, 0.30 * s, rgb, alpha)
    for dx, dy in ((-0.38, -0.22), (0.0, -0.32), (0.38, -0.22)):
        ellipse(cx + dx * s, cy + dy * s, 0.14 * s, 0.17 * s, rgb, alpha)


# ------------------------------------------------------------------- colours
BG_TOP = (253, 240, 228)
BG_BOTTOM = (243, 208, 186)
FUR = (242, 194, 104)
EAR_OUTER = (198, 138, 69)
EAR_INNER = (217, 168, 108)
EYE_DARK = (46, 27, 18)
MUZZLE = (255, 246, 232)
NOSE = (58, 35, 23)
MOUTH_DARK = (122, 59, 46)
TONGUE = (242, 125, 155)
TONGUE_LINE = (214, 90, 120)
BLUSH = (242, 150, 120)
BOW = (244, 62, 107)
BOW_DARK = (217, 43, 87)
PAW = (251, 227, 176)
TOE_LINE = (205, 150, 80)
HEART = (246, 168, 188)
WHITE = (255, 255, 255)
SHADOW = (190, 150, 115)


def draw():
    # background
    vgrad(BG_TOP, BG_BOTTOM)

    # soft white bokeh dots (fixed positions, deterministic)
    for bx, by, br in ((90, 120, 10), (930, 90, 14), (60, 560, 8),
                       (970, 480, 10), (180, 60, 7), (850, 940, 9),
                       (120, 980, 12), (700, 40, 8), (480, 90, 6),
                       (960, 700, 7)):
        disc(bx, by, br, WHITE, 0.18)

    # soft ground shadow under the paws (layered translucent ellipses)
    ellipse(512, 905, 290, 34, SHADOW, 0.20)
    ellipse(512, 905, 220, 26, SHADOW, 0.15)

    # floppy ears (behind the head)
    ellipse_rot(190, 405, 105, 235, -20, EAR_OUTER)
    ellipse_rot(834, 405, 105, 235, 20, EAR_OUTER)
    ellipse_rot(196, 412, 72, 180, -20, EAR_INNER)
    ellipse_rot(828, 412, 72, 180, 20, EAR_INNER)

    # head
    ellipse(512, 470, 335, 320, FUR)

    # rounded forehead fur tuft
    disc(405, 172, 52, FUR)
    disc(512, 158, 62, FUR)
    disc(619, 172, 52, FUR)

    # blush cheeks (layered translucent ellipses fake a soft blur)
    for bx in (285, 739):
        ellipse(bx, 585, 58, 40, BLUSH, 0.20)
        ellipse(bx, 585, 46, 32, BLUSH, 0.28)
        ellipse(bx, 585, 34, 24, BLUSH, 0.30)

    # cream muzzle
    ellipse(512, 600, 175, 105, MUZZLE)

    # eyes: white ring, dark pupil, sparkle highlights, lashes, under-arc
    for ex, hl_big, hl_small, lash_angles in (
            (340, (318, 378), (362, 432), (200, 225, 250)),
            (684, (706, 378), (662, 432), (290, 315, 340))):
        disc(ex, 405, 80, WHITE)
        disc(ex, 405, 68, EYE_DARK)
        disc(hl_big[0], hl_big[1], 26, WHITE)
        disc(hl_small[0], hl_small[1], 13, WHITE)
        for a in lash_angles:
            ar = math.radians(a)
            line(ex + 66 * math.cos(ar), 405 + 66 * math.sin(ar),
                 ex + 84 * math.cos(ar), 405 + 84 * math.sin(ar),
                 7, EYE_DARK)
        arc(ex, 405, 88, 25, 155, 5, TOE_LINE)

    # nose: rounded triangle + highlight
    polygon([(460, 542), (564, 542), (552, 575), (512, 596), (472, 575)],
            NOSE)
    disc(512, 590, 14, NOSE)
    disc(498, 548, 9, WHITE)

    # mouth: stem + two curves
    line(512, 596, 512, 618, 5, NOSE)
    arc(470, 612, 40, 15, 165, 5, NOSE)
    arc(554, 612, 40, 15, 165, 5, NOSE)

    # open mouth + tongue
    ellipse(512, 700, 80, 40, MOUTH_DARK)
    ellipse(512, 735, 38, 55, TONGUE)
    line(512, 700, 512, 770, 4, TONGUE_LINE)

    # pink bow on the right ear
    polygon([(700, 205), (700, 268), (748, 236)], BOW)
    polygon([(810, 205), (810, 268), (762, 236)], BOW)
    disc(755, 236, 18, BOW_DARK)

    # front paws tucked under the chin
    for px in (330, 694):
        disc(px - 52, 822, 30, PAW)
        disc(px, 812, 32, PAW)
        disc(px + 52, 822, 30, PAW)
        ellipse(px, 862, 95, 55, PAW)
        for tx in (px - 30, px, px + 30):
            line(tx, 858, tx, 892, 4, TOE_LINE)

    # floating hearts
    heart(115, 190, 26, HEART)
    heart(905, 150, 24, HEART)
    heart(95, 735, 20, HEART)
    heart(925, 785, 24, HEART)

    # little white paw prints in the bottom corners
    pawprint(150, 905, 26, WHITE, 0.9)
    pawprint(875, 905, 26, WHITE, 0.9)


# -------------------------------------------------------------- downscale
def downscale():
    """2x2 box average of the supersampled buffer -> 1024x1024 RGB bytes."""
    w = W // 2
    h = H // 2
    out = bytearray(w * h * 3)
    for oy in range(h):
        r0 = buf[2 * oy]
        r1 = buf[2 * oy + 1]
        o = oy * w * 3
        for ox in range(w):
            i = ox * 6
            out[o] = (r0[i] + r0[i + 3] + r1[i] + r1[i + 3]) >> 2
            out[o + 1] = (r0[i + 1] + r0[i + 4] + r1[i + 1] + r1[i + 4]) >> 2
            out[o + 2] = (r0[i + 2] + r0[i + 5] + r1[i + 2] + r1[i + 5]) >> 2
            o += 3
    return bytes(out)


# -------------------------------------------------------------- PNG encode
def _chunk(typ, data):
    c = struct.pack(">I", len(data)) + typ + data
    c += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return c


def encode_png(w, h, rgb):
    ihdr = struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0)
    stride = w * 3
    raw = bytearray()
    prev = bytes(stride)
    for y in range(h):
        row = rgb[y * stride:(y + 1) * stride]
        if y == 0:
            raw.append(0)
            raw += row
        else:
            raw.append(2)  # Up filter
            raw += bytes((a - b) & 0xFF for a, b in zip(row, prev))
        prev = row
    return (b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr)
            + _chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + _chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    draw()
    rgb = downscale()
    png = encode_png(1024, 1024, rgb)
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print("wrote %s (%d bytes)" % (path, len(png)))


if __name__ == "__main__":
    main()
