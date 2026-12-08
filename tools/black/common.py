"""What the backdrop tools share: where the pictures go, each room's colours, and how faint they show.

The colours come from tools/themes/build.py's table and the strength from the layout's own
`terminal_opacity`, so neither is written down twice.
"""
import importlib.util
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "mods", "serenity-status", "black")
LAYOUT = os.path.join(ROOT, "layouts", "firefly.json")
W, H = 1920, 1200


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


themes = _load("firefly_themes", os.path.join(ROOT, "tools", "themes", "build.py"))
ROOMS = tuple(themes.ROOMS)


def colours(room):
    return themes.ROOMS[room][1]


def rgb(hex6):
    return np.array([int(hex6[i:i + 2], 16) for i in (1, 3, 5)], dtype=np.float32)


def hexed(c):
    return "#%02x%02x%02x" % tuple(int(round(float(v))) for v in c)


def path(room):
    return os.path.join(OUT, f"{room}.jpg")


def opacity():
    """The layout's `terminal_opacity`: how solidly a terminal's own background covers the picture."""
    with open(LAYOUT) as f:
        return float(json.load(f).get("terminal_opacity", 1))


def share(keep=None):
    """How much of the picture shows through. Herdr lays the terminal's background over it twice
    (measured from screenshots at 0.9, 0.7, 0.68 and 0.5), so 0.7 lets 9% through, not 30%."""
    return (1 - (opacity() if keep is None else keep)) ** 2


def seen(pixels, room, strength=None):
    """The picture as it shows behind a terminal: mostly the theme's background, a little of it."""
    k = share() if strength is None else strength
    return (1 - k) * rgb(colours(room)["background"]) + k * np.asarray(pixels, dtype=np.float32)
