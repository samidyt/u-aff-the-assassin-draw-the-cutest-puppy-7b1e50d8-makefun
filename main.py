#!/usr/bin/env python3
"""Draw the Cutest Puppy — make.fun bounty entry.

Draws ONE cute puppy image, entirely with code (Pillow shapes, gradients,
procedural detail), and writes it to /output/entry.png (or $MAKEFUN_OUTPUT_DIR).

No network, no extra files, no copied artwork. Pure Python + Pillow.
"""

import math
import os
import random
from PIL import Image, ImageDraw, ImageFilter

# ---------------------------------------------------------------- canvas
SIZE = 1024            # final image is 1024 x 1024
SS = 2                 # supersample factor (draw at 2048, downscale for AA)
W = SIZE * SS

random.seed(20261206)  # deterministic: identical bytes on every run

OUT_DIR = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
OUT_PATH = os.path.join(OUT_DIR, "entry.png")

# ---------------------------------------------------------------- palette
CREAM_TOP = (255, 243, 226)
CREAM_BOT = (255, 224, 205)
GLOW = (255, 250, 238)
FUR = (247, 200, 115)        # golden puppy fur
FUR_DARK = (232, 176, 92)
FUR_LIGHT = (252, 222, 160)
EAR = (198, 139, 78)         # floppy caramel ears
EAR_DARK = (176, 118, 58)
EAR_INNER = (222, 164, 102)
MUZZLE = (255, 244, 222)
NOSE = (74, 48, 38)
EYE = (58, 38, 30)
TONGUE = (244, 130, 150)
TONGUE_DARK = (232, 105, 128)
BLUSH = (255, 150, 150)
BOW = (235, 90, 110)
BOW_DARK = (205, 60, 85)
PAW = (252, 222, 160)
SHADOW = (214, 164, 120)


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def vertical_gradient(size, top, bottom):
    """Soft vertical gradient background."""
    img = Image.new("RGB", (size, size))
    px = img.load()
    for y in range(size):
        c = lerp(top, bottom, y / (size - 1))
        for x in range(size):
            px[x, y] = c
    return img


def radial_glow(img, cx, cy, radius, colour, alpha=110):
    """Soft light halo behind the puppy."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 48
    for i in range(steps, 0, -1):
        r = radius * i / steps
        a = int(alpha * (1 - i / steps) ** 2)
        d.ellipse([cx - r, cy - r, cx + r, cy + r],
                  fill=colour + (a,))
    layer = layer.filter(ImageFilter.GaussianBlur(radius * 0.08))
    img.alpha_composite(layer)


def heart(draw, cx, cy, s, colour):
    """A small heart centred at (cx, cy), size s (width)."""
    # two circles + a triangle, merged visually
    r = s * 0.28
    draw.ellipse([cx - s / 2, cy - s * 0.32, cx - s / 2 + 2 * r, cy - s * 0.32 + 2 * r], fill=colour)
    draw.ellipse([cx + s / 2 - 2 * r, cy - s * 0.32, cx + s / 2, cy - s * 0.32 + 2 * r], fill=colour)
    draw.polygon([(cx - s / 2, cy), (cx + s / 2, cy), (cx, cy + s * 0.55)], fill=colour)


def paw_print(draw, cx, cy, s, colour):
    """Tiny paw print: one big pad + three toes."""
    draw.ellipse([cx - s * 0.28, cy - s * 0.05, cx + s * 0.28, cy + s * 0.35], fill=colour)
    for dx, dy in ((-0.34, -0.34), (0.0, -0.44), (0.34, -0.34)):
        draw.ellipse([cx + dx * s - s * 0.11, cy + dy * s - s * 0.11,
                      cx + dx * s + s * 0.11, cy + dy * s + s * 0.11], fill=colour)


def soft_ellipse(img, box, colour, alpha, blur):
    """A blurred translucent ellipse (blush, shadow, glow)."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse(box, fill=colour + (alpha,))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(layer)


def main():
    # ---- background ------------------------------------------------------
    base = vertical_gradient(W, CREAM_TOP, CREAM_BOT).convert("RGBA")
    radial_glow(base, W // 2, W // 2 - 40 * SS, 620 * SS, GLOW, alpha=130)

    # faint polka dots scattered in the background
    dot_layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    dd = ImageDraw.Draw(dot_layer)
    for _ in range(46):
        x = random.randint(30, W - 30)
        y = random.randint(30, W - 30)
        r = random.randint(5, 13) * SS
        dd.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, 26))
    base.alpha_composite(dot_layer)

    # ---- ground shadow ---------------------------------------------------
    soft_ellipse(base, [W * 0.22, W * 0.865, W * 0.78, W * 0.945],
                 SHADOW, 90, 26 * SS)

    draw = ImageDraw.Draw(base)

    cx = W // 2
    head_cy = int(W * 0.47)
    head_rx = int(W * 0.335)
    head_ry = int(W * 0.315)

    # ---- floppy ears (behind the head): big, long, hanging down the sides
    # left ear: rounded teardrop from the top of the head down past the cheek
    draw.ellipse([cx - int(W * 0.415), int(W * 0.14),
                  cx - int(W * 0.10), int(W * 0.66)], fill=EAR)
    draw.ellipse([cx - int(W * 0.385), int(W * 0.20),
                  cx - int(W * 0.135), int(W * 0.60)], fill=EAR_INNER)
    # right ear (mirror)
    draw.ellipse([cx + int(W * 0.10), int(W * 0.14),
                  cx + int(W * 0.415), int(W * 0.66)], fill=EAR)
    draw.ellipse([cx + int(W * 0.135), int(W * 0.20),
                  cx + int(W * 0.385), int(W * 0.60)], fill=EAR_INNER)
    # ear shading: soft darker rim on the outer edge of each ear
    soft_ellipse(base, [cx - int(W * 0.415), int(W * 0.30),
                        cx - int(W * 0.30), int(W * 0.62)], EAR_DARK, 60, 18 * SS)
    soft_ellipse(base, [cx + int(W * 0.30), int(W * 0.30),
                        cx + int(W * 0.415), int(W * 0.62)], EAR_DARK, 60, 18 * SS)
    draw = ImageDraw.Draw(base)

    # ---- head ------------------------------------------------------------
    draw.ellipse([cx - head_rx, head_cy - head_ry,
                  cx + head_rx, head_cy + head_ry], fill=FUR)
    # forehead tuft: three soft rounded bumps of fur on top (not spikes)
    for dx, dy, r in ((-0.075, -0.295, 0.055), (0.0, -0.315, 0.06), (0.075, -0.295, 0.055)):
        draw.ellipse([cx + dx * W - r * W, head_cy + dy * W - r * W,
                      cx + dx * W + r * W, head_cy + dy * W + r * W], fill=FUR)
    # cheek fluff: two soft circles widening the lower face
    draw.ellipse([cx - int(W * 0.30), head_cy + int(W * 0.10),
                  cx - int(W * 0.02), head_cy + int(W * 0.30)], fill=FUR)
    draw.ellipse([cx + int(W * 0.02), head_cy + int(W * 0.10),
                  cx + int(W * 0.30), head_cy + int(W * 0.30)], fill=FUR)
    # (no forehead patch: a blurred blaze left a visible ring on the fur,
    #  so the forehead stays clean golden fur with just the tuft bumps)

    # ---- muzzle ----------------------------------------------------------
    draw.ellipse([cx - int(W * 0.155), head_cy + int(W * 0.02),
                  cx + int(W * 0.155), head_cy + int(W * 0.235)], fill=MUZZLE)

    # ---- eyes: big, round, glossy ---------------------------------------
    eye_y = head_cy - int(W * 0.075)
    eye_dx = int(W * 0.145)
    eye_r = int(W * 0.062)
    for ex in (cx - eye_dx, cx + eye_dx):
        # eye white rim (subtle) then dark glossy eye
        draw.ellipse([ex - eye_r - 6 * SS, eye_y - eye_r - 6 * SS,
                      ex + eye_r + 6 * SS, eye_y + eye_r + 6 * SS],
                     fill=(255, 255, 255))
        draw.ellipse([ex - eye_r, eye_y - eye_r, ex + eye_r, eye_y + eye_r], fill=EYE)
        # big sparkle highlight (upper-left) + small one (lower-right)
        hl = int(eye_r * 0.42)
        draw.ellipse([ex - eye_r * 0.55 - hl, eye_y - eye_r * 0.60 - hl,
                      ex - eye_r * 0.55 + hl, eye_y - eye_r * 0.60 + hl],
                     fill=(255, 255, 255))
        hl2 = int(eye_r * 0.18)
        draw.ellipse([ex + eye_r * 0.45 - hl2, eye_y + eye_r * 0.45 - hl2,
                      ex + eye_r * 0.45 + hl2, eye_y + eye_r * 0.45 + hl2],
                     fill=(255, 255, 255, 230))
        # tiny lower-lid happy crease
        draw.arc([ex - eye_r, eye_y + eye_r * 0.55,
                  ex + eye_r, eye_y + eye_r * 1.55], 0, 180,
                 fill=FUR_DARK, width=4 * SS)
    # eyelashes: short flicks anchored on the OUTER top rim of each eye
    for ex, angles in ((cx - eye_dx, (200, 225, 250)),
                       (cx + eye_dx, (290, 315, 340))):
        for ang in angles:
            a = math.radians(ang)
            x0 = ex + int(eye_r * 1.00 * math.cos(a))
            y0 = eye_y + int(eye_r * 1.00 * math.sin(a))
            x1 = ex + int(eye_r * 1.22 * math.cos(a))
            y1 = eye_y + int(eye_r * 1.22 * math.sin(a))
            draw.line([x0, y0, x1, y1], fill=EYE, width=5 * SS)

    # ---- blush -----------------------------------------------------------
    soft_ellipse(base, [cx - int(W * 0.265), head_cy + int(W * 0.075),
                        cx - int(W * 0.155), head_cy + int(W * 0.145)],
                 BLUSH, 120, 14 * SS)
    soft_ellipse(base, [cx + int(W * 0.155), head_cy + int(W * 0.075),
                        cx + int(W * 0.265), head_cy + int(W * 0.145)],
                 BLUSH, 120, 14 * SS)
    draw = ImageDraw.Draw(base)

    # ---- nose + mouth + tongue -------------------------------------------
    nose_y = head_cy + int(W * 0.075)
    nw = int(W * 0.052)
    # rounded-triangle nose
    draw.polygon([(cx - nw, nose_y - int(W * 0.012)),
                  (cx + nw, nose_y - int(W * 0.012)),
                  (cx, nose_y + int(W * 0.038))], fill=NOSE)
    draw.ellipse([cx - nw, nose_y - int(W * 0.024),
                  cx + nw, nose_y + int(W * 0.012)], fill=NOSE)
    draw.ellipse([cx - int(W * 0.020), nose_y - int(W * 0.018),
                  cx - int(W * 0.002), nose_y - int(W * 0.002)],
                 fill=(255, 255, 255, 200))
    # philtrum + smile lines
    draw.line([cx, nose_y + int(W * 0.038), cx, nose_y + int(W * 0.075)],
              fill=NOSE, width=4 * SS)
    draw.arc([cx - int(W * 0.075), nose_y + int(W * 0.030),
              cx, nose_y + int(W * 0.115)], 0, 180, fill=NOSE, width=4 * SS)
    draw.arc([cx, nose_y + int(W * 0.030),
              cx + int(W * 0.075), nose_y + int(W * 0.115)], 0, 180,
             fill=NOSE, width=4 * SS)
    # open happy mouth with tongue sticking out (mouth wider than tongue)
    mouth_cy = nose_y + int(W * 0.115)
    draw.pieslice([cx - int(W * 0.095), mouth_cy - int(W * 0.035),
                   cx + int(W * 0.095), mouth_cy + int(W * 0.075)],
                  0, 180, fill=(122, 62, 52))
    # tongue: rounded shape, narrower than the mouth so dark corners show
    tw = int(W * 0.042)
    draw.rounded_rectangle([cx - tw, mouth_cy - int(W * 0.005),
                            cx + tw, mouth_cy + int(W * 0.115)],
                           radius=tw, fill=TONGUE)
    draw.line([cx, mouth_cy + int(W * 0.005), cx, mouth_cy + int(W * 0.085)],
              fill=TONGUE_DARK, width=3 * SS)

    # ---- little bow on the right ear (now that the ear shows) -------------
    bx, by = cx + int(W * 0.265), int(W * 0.235)
    draw.polygon([(bx, by), (bx - int(W * 0.055), by - int(W * 0.032)),
                  (bx - int(W * 0.055), by + int(W * 0.032))], fill=BOW)
    draw.polygon([(bx, by), (bx + int(W * 0.055), by - int(W * 0.032)),
                  (bx + int(W * 0.055), by + int(W * 0.032))], fill=BOW)
    draw.ellipse([bx - int(W * 0.016), by - int(W * 0.016),
                  bx + int(W * 0.016), by + int(W * 0.016)], fill=BOW_DARK)

    # ---- tiny front paws tucked under the chin ---------------------------
    # paws overlap the head's bottom edge so they read as the puppy's own paws
    paw_y = int(W * 0.815)
    for px in (cx - int(W * 0.175), cx + int(W * 0.175)):
        # three toe bumps on the top edge, then one rounded paw body
        for dx in (-0.05, 0.0, 0.05):
            draw.ellipse([px + dx * W - int(W * 0.030), paw_y - int(W * 0.055),
                          px + dx * W + int(W * 0.030), paw_y + int(W * 0.005)],
                         fill=PAW)
        draw.ellipse([px - int(W * 0.095), paw_y - int(W * 0.040),
                      px + int(W * 0.095), paw_y + int(W * 0.075)], fill=PAW)
        for dx in (-0.045, 0.0, 0.045):
            draw.line([px + dx * W, paw_y + int(W * 0.025),
                       px + dx * W, paw_y + int(W * 0.060)],
                      fill=FUR_DARK, width=3 * SS)

    # ---- floating hearts + paw prints ------------------------------------
    heart(draw, int(W * 0.115), int(W * 0.185), 52 * SS, (255, 170, 180))
    heart(draw, int(W * 0.885), int(W * 0.150), 44 * SS, (255, 190, 195))
    heart(draw, int(W * 0.905), int(W * 0.760), 38 * SS, (255, 170, 180))
    heart(draw, int(W * 0.090), int(W * 0.700), 34 * SS, (255, 190, 195))
    paw_print(draw, int(W * 0.150), int(W * 0.880), 46 * SS, (255, 255, 255, 170))
    paw_print(draw, int(W * 0.860), int(W * 0.880), 40 * SS, (255, 255, 255, 170))

    # ---- downscale to final size (smooth AA) + save ----------------------
    final = base.convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    os.makedirs(OUT_DIR, exist_ok=True)
    final.save(OUT_PATH, "PNG", optimize=True)
    print(f"wrote {OUT_PATH} ({os.path.getsize(OUT_PATH)} bytes)")


if __name__ == "__main__":
    main()
