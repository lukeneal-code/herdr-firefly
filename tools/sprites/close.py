#!/usr/bin/python3
"""Close-up for reviewing the pixels: one column per character at 6x on a card colour, with the
resting pose, a talking frame and two frames of the working loop.

Usage: /usr/bin/python3 tools/sprites/close.py <out.png> <character or "crew"> [...]
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image  # noqa: E402

import build as B  # noqa: E402


def main():
    out, wanted = sys.argv[1], sys.argv[2:]
    names = [n for w in wanted for n in (B.ROOMS.get(w) or [w])]
    z = 6
    im = Image.new("RGBA", (len(names) * B.W * z, 4 * B.H * z), (34, 28, 23, 255))
    for i, name in enumerate(names):
        f = B.frames_for(name)
        w = f["working"]
        picks = [f["rest"][0][1], f["blocked"][1][1], w[len(w) // 3][1], w[-2][1]]
        for j, p in enumerate(picks):
            cell = B.draw(B.CAST[name], p).image().resize((B.W * z, B.H * z), Image.NEAREST)
            im.alpha_composite(cell, (i * B.W * z, j * B.H * z))
    im.save(out)


main()
