#!/usr/bin/python3
"""Show the backdropes as they will look behind a terminal, with some text over them.

Usage: /usr/bin/python3 tools/black/preview.py <out.png> [--raw] [--strength 0.1] [room ...]

One room gives its picture at full size; several (or none: all five) give a sheet at half size.
--raw shows the drawings as drawn, before the terminal's background is laid over them.
--strength tries another share of the picture showing through, without touching the layout.
Write to a new file name each time: viewers keep the old picture for a path they have seen.
"""
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from common import H, W, colours  # noqa: E402

LINES = [
    ("muted", "~/serenity  main"),
    ("foreground", "$ git status --short"),
    ("ansi1", " M layouts/firefly.json"),
    ("ansi2", "?? tools/black/"),
    ("foreground", "$ /usr/bin/python3 tools/black/build.py"),
    ("dim", "bridge: written   engine: written   galley: written"),
    ("foreground", "The quick brown fox jumps over the lazy dog. 0123456789 {}[]()<>"),
    ("ansi4", "def backdrop(room):  # a comment in blue"),
    ("ansi3", '    return "barely visible"'),
    ("muted", ""),
]


def font(size):
    for name in ("/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Monaco.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def panel(room, raw, strength):
    pixels = np.asarray(Image.open(common.path(room)).convert("RGB"), dtype=np.float32)
    if not raw:
        pixels = common.seen(pixels, room, strength)
    im = Image.fromarray(np.clip(pixels + 0.5, 0, 255).astype(np.uint8), "RGB")
    if raw:
        return im
    c = colours(room)
    ink = {"foreground": c["foreground"], "muted": c["muted"], "dim": c["dim"]}
    ink.update({f"ansi{i + 1}": v for i, v in enumerate(c["ansi"])})
    pen = ImageDraw.Draw(im)
    face = font(30)                                             # 15 px text on a 2x screen
    for row in range(H // 38):
        key, text = LINES[row % len(LINES)]
        pen.text((28, 20 + row * 38), text, font=face, fill=ink[key])
    return im


def main():
    args = sys.argv[1:]
    raw = "--raw" in args
    strength = None
    if "--strength" in args:
        strength = float(args[args.index("--strength") + 1])
        del args[args.index("--strength"):args.index("--strength") + 2]
    args = [a for a in args if a != "--raw"]
    if not args:
        sys.exit(__doc__)
    out, names = args[0], args[1:] or list(common.ROOMS)
    panels = [panel(room, raw, strength) for room in names]
    if len(panels) == 1:
        sheet = panels[0]
    else:
        w, h = W // 2, H // 2
        rows = (len(panels) + 1) // 2
        sheet = Image.new("RGB", (w * 2, h * rows), (0, 0, 0))
        for i, p in enumerate(panels):
            sheet.paste(p.resize((w, h), Image.LANCZOS), ((i % 2) * w, (i // 2) * h))
    sheet.save(out)
    print(out)


if __name__ == "__main__":
    main()
