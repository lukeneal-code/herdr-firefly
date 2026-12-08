#!/usr/bin/python3
"""Draw the Black for each room: the picture that shows, very faintly, behind its terminals.

Usage: /usr/bin/python3 tools/black/build.py [room ...]      (all five without names)

Each is the same sky seen from a different port: stars, a drift of lit dust in the room's own
colours (tools/themes/build.py's table) and, small and some way off, a ship of Serenity's class
with her tail alight. They are drawn at close to full strength. What makes them faint is the
layout's `terminal_opacity`: the terminal's background is drawn over the picture and lets about a
tenth of it through (common.share has the sum). So the one number to tune is in
layouts/firefly.json; tools/black/verify.py then says whether all five are still barely there.

All five are original and made in code; none is traced from the programme.
"""
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from common import H, W, colours, rgb  # noqa: E402

SS = 2                      # drawn at twice the size and scaled down, for clean edges
QUALITY = 80                # JPEG: soft pictures shown at a tenth strength; as PNGs they pass a megabyte each


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def cloud(seed, beta=2.4, size=(600, 960)):
    """Soft noise, 0..1, the size of the picture: the higher beta, the smoother."""
    rng = np.random.default_rng(seed)
    f = np.fft.fft2(rng.standard_normal(size))
    ky = np.fft.fftfreq(size[0])[:, None]
    kx = np.fft.fftfreq(size[1])[None, :]
    k = np.hypot(kx, ky)
    k[0, 0] = 1
    f /= k ** (beta / 2)
    f[0, 0] = 0
    t = np.real(np.fft.ifft2(f))
    t = (0.5 + 0.5 * np.tanh(t / (1.6 * t.std()))).astype(np.float32)
    return np.asarray(Image.fromarray(t, "F").resize((W * SS, H * SS), Image.BICUBIC), dtype=np.float32)


def stars(seed, count):
    """Two layers of stars, 0..1: the many small ones, and a few near enough to flare."""
    rng = np.random.default_rng(seed)
    small = Image.new("L", (W * SS, H * SS), 0)
    pen = ImageDraw.Draw(small)
    for _ in range(count):
        x, y = rng.uniform(0, W * SS), rng.uniform(0, H * SS)
        b = rng.uniform(0.25, 1.0) ** 2
        r = 1.0 + 1.6 * b
        pen.ellipse((x - r, y - r, x + r, y + r), fill=int(60 + 195 * b))
    near = Image.new("L", (W * SS, H * SS), 0)
    pen = ImageDraw.Draw(near)
    for _ in range(count // 60):
        x, y = rng.uniform(0, W * SS), rng.uniform(0, H * SS)
        arm = rng.uniform(10, 22)
        pen.line((x - arm, y, x + arm, y), fill=110, width=1)
        pen.line((x, y - arm, x, y + arm), fill=110, width=1)
        pen.ellipse((x - 3, y - 3, x + 3, y + 3), fill=255)
    as_array = lambda im, blur: np.asarray(im.filter(ImageFilter.GaussianBlur(blur)), dtype=np.float32) / 255
    return as_array(small, 0.9), as_array(near, 1.1)


# A ship of Serenity's class from the side, nose to the right, in a box 1 wide: the long neck and
# the bridge at its end, the hull, one engine pod on its pylon, and the bulb of the tail.
NECK = [(0.44, 0.165), (0.76, 0.105), (0.90, 0.085), (0.985, 0.105), (1.0, 0.135), (0.96, 0.165), (0.80, 0.180), (0.46, 0.245)]
HULL = (0.20, 0.125, 0.56, 0.315)
TAIL = (0.02, 0.105, 0.24, 0.325)
POD = (0.30, 0.045, 0.52, 0.115)
PYLON = [(0.38, 0.10), (0.44, 0.10), (0.42, 0.15), (0.36, 0.15)]
WING = [(0.30, 0.27), (0.50, 0.27), (0.44, 0.345), (0.33, 0.345)]


def ship(at, length, nose_left=False, tilt=0.0):
    """The ship's shape and the light of her tail, each 0..1. `at` is her middle (fractions of the
    picture), `length` a fraction of its width, `tilt` degrees nose-up."""
    w, h = W * SS, H * SS
    size = length * w
    box = Image.new("L", (int(size), int(size * 0.4)), 0)
    pen = ImageDraw.Draw(box)
    to = lambda pts: [(x * size, y * size) for x, y in pts]
    pen.ellipse([v * size for v in HULL], fill=255)
    pen.ellipse([v * size for v in TAIL], fill=255)
    pen.ellipse([v * size for v in POD], fill=255)
    for poly in (NECK, PYLON, WING):
        pen.polygon(to(poly), fill=255)
    glow = Image.new("L", box.size, 0)
    ImageDraw.Draw(glow).ellipse([v * size for v in (0.0, 0.13, 0.15, 0.30)], fill=255)
    out = []
    for im, blur in ((box, 1.2), (glow, size * 0.035)):
        if nose_left:
            im = im.transpose(Image.FLIP_LEFT_RIGHT)
        im = im.rotate(tilt if not nose_left else -tilt, resample=Image.BICUBIC, expand=True)
        sheet = Image.new("L", (w, h), 0)
        sheet.paste(im, (int(at[0] * w - im.size[0] / 2), int(at[1] * h - im.size[1] / 2)))
        out.append(np.asarray(sheet.filter(ImageFilter.GaussianBlur(blur)), dtype=np.float32) / 255)
    return out


def sky(room, seed, angle, through, ship_at, length=0.15, nose_left=False, tilt=6.0):
    """One room's view. The dust lies in a band at `angle` degrees through the point `through`."""
    c = colours(room)
    h, w = H * SS, W * SS
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    u, v = x / h, y / h
    a = math.radians(angle)
    d = (u - through[0] * w / h) * math.sin(a) - (v - through[1]) * math.cos(a)
    band = np.exp(-(d / 0.30) ** 2)
    big, fine = cloud(seed, 3.0), cloud(seed + 1, 2.2)
    dust = band * step(0.30, 0.85, big) * (0.55 + 0.45 * fine) + 0.22 * step(0.55, 0.95, cloud(seed + 2, 2.8))
    lane = band * step(0.55, 0.9, cloud(seed + 3, 2.6))                    # a second colour through it
    small, near = stars(seed + 4, 1500)
    hull, tail = ship(ship_at, length, nose_left, tilt)
    r = np.hypot(u - 0.5 * w / h, v - 0.5)
    edge = 1 - 0.45 * step(0.75, 1.35, r)                                   # the corners fall away
    out = np.empty((h, w, 3), dtype=np.float32)
    out[:] = rgb(c["background"])
    for strength, colour in (
        (0.34 * dust * edge, c["accent"]),
        (0.20 * lane * edge, c["working"]),
        (0.20 * small * edge, c["white"]),
        (0.22 * near * edge, c["done"]),
        (0.30 * tail, c["done"]),
        (0.42 * hull, c["frame"]),
        (0.20 * tail * hull, c["white"]),
    ):
        k = np.clip(strength, 0, 1)[..., None]
        out += k * (rgb(colour) - out)
    return out


def save(room, pixels):
    im = Image.fromarray(np.clip(pixels, 0, 255).astype(np.uint8), "RGB").resize((W, H), Image.LANCZOS)
    os.makedirs(common.OUT, exist_ok=True)
    im.save(common.path(room), quality=QUALITY, optimize=True, subsampling=0)
    return os.path.getsize(common.path(room))


DRAW = {
    "cargo": lambda: sky("cargo", 11, 22, (0.55, 0.50), (0.74, 0.70)),
    "bridge": lambda: sky("bridge", 23, -28, (0.45, 0.45), (0.70, 0.30), length=0.12, nose_left=True),
    "engine": lambda: sky("engine", 37, 58, (0.62, 0.50), (0.30, 0.74), length=0.17),
    "galley": lambda: sky("galley", 41, -8, (0.50, 0.58), (0.66, 0.34), length=0.13),
    "shuttle": lambda: sky("shuttle", 53, 36, (0.42, 0.52), (0.72, 0.62), length=0.11, nose_left=True, tilt=10.0),
}


def main():
    names = sys.argv[1:] or list(common.ROOMS)
    for room in names:
        if room not in DRAW:
            sys.exit(f"no such room: {room} (one of {', '.join(DRAW)})")
        size = save(room, DRAW[room]())
        print(f"{room}: {size // 1024} KB")


if __name__ == "__main__":
    main()
