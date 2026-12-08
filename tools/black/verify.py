#!/usr/bin/python3
"""Hold each backdrop to "barely visible": there, but never in the way of the text.

Usage: /usr/bin/python3 tools/black/verify.py      (exits 1 with what is wrong)

Each picture is judged as it shows behind a terminal, at the layout's own `terminal_opacity`:
  - its bright parts stand out from the background by 1.04:1 to 1.12:1, no pixel by more than 1.25:1;
  - on its brightest pixel, text still reads as the theme build demands (7, 4.5 and 3 to 1);
  - it is the right size, has no alpha, is under 500 KB, and is the file the layout's option names.
"""
import json
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common  # noqa: E402
from common import H, W, colours, hexed, themes  # noqa: E402

FAINTEST, BOLDEST, CEILING = 1.04, 1.12, 1.25
HEAVIEST = 500 * 1024


def lum(pixels):
    v = np.asarray(pixels, dtype=np.float64) / 255
    lin = np.where(v <= 0.03928, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    return lin @ np.array([0.2126, 0.7152, 0.0722])


def main():
    bad = []
    with open(common.LAYOUT) as f:
        option = json.load(f).get("options", {}).get("backdrop", {})
    print(f"terminal_opacity {common.opacity():g}: {common.share() * 100:.1f}% of each picture shows")
    for room in common.ROOMS:
        path = common.path(room)
        named = option.get("set", {}).get(room, {}).get("main", {}).get("content", {}).get("pane", {}).get("background", {}).get("image")
        if named != os.path.relpath(path, os.path.join(common.ROOT)):
            bad.append(f"{room}: the layout's option names {named}, not {os.path.relpath(path, common.ROOT)}")
        if not os.path.exists(path):
            bad.append(f"{room}: no picture at {path}")
            continue
        im = Image.open(path)
        if im.size != (W, H):
            bad.append(f"{room}: is {im.size}, wants {(W, H)}")
        if im.mode != "RGB":
            bad.append(f"{room}: mode {im.mode}, wants RGB with no alpha")
        if os.path.getsize(path) > HEAVIEST:
            bad.append(f"{room}: {os.path.getsize(path) // 1024} KB, wants under {HEAVIEST // 1024}")
        c = colours(room)
        shown = common.seen(np.asarray(im.convert("RGB")), room)
        ground = themes.lum(c["background"])
        ratio = (lum(shown) + 0.05) / (ground + 0.05)
        bright, top = float(np.percentile(ratio, 99)), float(ratio.max())
        if not FAINTEST <= bright <= BOLDEST:
            bad.append(f"{room}: its bright parts stand out {bright:.3f}:1, wants {FAINTEST} to {BOLDEST}")
        if top > CEILING:
            bad.append(f"{room}: its brightest pixel stands out {top:.3f}:1, wants at most {CEILING}")
        y, x = np.unravel_index(int(ratio.argmax()), ratio.shape)
        peak = hexed(shown[y, x])
        reads = []
        for ink, least in (("foreground", 7), ("muted", 4.5), ("dim", 3)):
            r = themes.contrast(c[ink], peak)
            reads.append(f"{ink} {r:.1f}")
            if r < least:
                bad.append(f"{room}: {ink} on its brightest pixel is {r:.2f}, wants {least}")
        print(f"{room:9} bright {bright:.3f}:1  brightest {top:.3f}:1 ({peak})  {'  '.join(reads)}  {os.path.getsize(path) // 1024} KB")
    if bad:
        print("\n".join(bad))
        sys.exit(1)
    print("all five are barely there")


if __name__ == "__main__":
    main()
