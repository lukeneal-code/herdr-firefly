#!/usr/bin/python3
"""The layout's colours, from one table, written two ways:

  themes/firefly.json                the window's theme (terminals included);
  the ROOM_SKINS block in lib.js      the same colours for the layout's own mods, once per room, so
                                     the bars carry the shown room's accent in the same frame as
                                     the space changes, whatever theme the window is on.

Usage: /usr/bin/python3 tools/themes/build.py
One dark, dusty palette for the whole ship. The rooms differ only in their accent (the room's name,
a selected row): leather, slate, rust, sage and a faded rose. `blocked` is a brick red, `done` an
old gold and `working` a grey sage.

Quiet on purpose, and check() holds it there from every side:
  - text has to read (on the terminal and on the bars, the nine speech colours included);
  - nothing may glare: backgrounds lifted off black, text at about 11 to 1, no pure white,
    the terminal's colours in one band of 4.5 to 7.5 to 1;
  - nothing may be neon: no ink above tools/dust.py's DUST in OKLCH chroma. Two exceptions, each
    with its own ceiling: blocked (DUST_RED, so it still reads as an alarm) and the terminal's
    ANSI hues (DUST_TERM: rich colour where the work is read, held dark so it doesn't glow).
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import libsync  # noqa: E402
from dust import DUST, DUST_RED, DUST_TERM, oklch  # noqa: E402

THEME = "firefly"
# `frame` is the colour of borders, drawn at a fifth strength (BORDER); `white` is the terminal's
# bright white. ansi is the 14 between black (the background) and bright white: red, green,
# yellow, blue, magenta, cyan, white, then bright black and the six bright hues.
BORDER = "38"
BASE = dict(
    background="#1d1712", canvas="#19130e", chrome="#221c17", popover="#251f1a", raised="#302a24", input="#29241e",
    foreground="#d4c9bf", muted="#a69889", dim="#7f7162", white="#dfd8cf", frame="#a18366",
    selection="#453829", cursor="#bfab8b",
    working="#95ab9e", blocked="#ba786f", done="#b8a67e", idle="#756a5e", unknown="#a299b4",
    ansi=["#d87266", "#6aa65d", "#b28f2c", "#549ad2", "#c078a8", "#32a6a6", "#c4b9af",
          "#746a5f", "#e7897d", "#7fb574", "#c2a250", "#6fade1", "#d18eba", "#57b6b6"])

# Each room's accent. The window theme takes the cargo bay's.
ACCENTS = {
    "cargo": "#b9a083",     # brown coat and leather
    "bridge": "#92a8b9",    # blue-grey steel
    "engine": "#c09b8b",    # rust and copper
    "galley": "#9bab8d",    # the faded green of the painted vine
    "shuttle": "#bf999e",   # silk rose
}
ROOMS = {room: dict(BASE, accent=accent) for room, accent in ACCENTS.items()}

# ansi indices (of the 14) that are hues and so sit in the band; 6 is white, 7 bright black.
HUES = (0, 1, 2, 3, 4, 5, 8, 9, 10, 11, 12, 13)


def theme_json(c):
    ansi = [c["background"]] + c["ansi"] + [c["white"]]
    return {
        "background": c["background"], "foreground": c["foreground"], "selection": c["selection"], "cursor": c["cursor"],
        "ansi": ansi,
        "colors": {
            "background": c["background"], "foreground": c["foreground"], "muted": c["muted"], "dim": c["dim"],
            "accent": c["accent"], "accent_foreground": c["background"],
            "solid": c["foreground"], "solid_foreground": c["background"],
            "selection": c["selection"], "selected": c["accent"] + "30",
            "working": c["working"], "blocked": c["blocked"], "done": c["done"], "idle": c["idle"], "unknown": c["unknown"],
            "canvas": c["canvas"], "chrome": c["chrome"], "surface": c["chrome"], "popover": c["popover"],
            "raised": c["raised"], "hover": c["accent"] + "1c", "border": c["frame"] + BORDER, "input": c["input"],
        },
    }


def lum(hex6):
    def ch(v):
        v /= 255
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = (int(hex6[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r) + 0.7152 * ch(g) + 0.0722 * ch(b)


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def lstar(hex6):
    """CIE lightness, 0 (black) to 100 (white)."""
    y = lum(hex6)
    return 116 * y ** (1 / 3) - 16 if y > 0.008856 else 903.3 * y


# How dark a terminal's background may be, and the most any text may stand off it: the glare limits.
GROUND = (7, 10)            # L*
LOUDEST = dict(foreground=11.5, white=13, ansi=7.5)
BAND = (4.5, 7.5)           # the terminal's hues, and anything else inked in colour


def neon(name, ink, ceiling=DUST):
    c = oklch(ink)[1]
    return [f"{name} {ink} has chroma {c:.3f}, wants at most {ceiling}"] if c > ceiling + 1e-4 else []


def check(room, c):
    """Text must read on both the terminal background and the bars, and nothing may glare or be neon."""
    bad = []
    assert len(c["ansi"]) == 14, room
    for ground in ("background", "chrome", "raised"):
        for ink, least in (("foreground", 7), ("muted", 4.5), ("dim", 3), ("accent", 4.5),
                           ("working", 4.5), ("blocked", 3), ("done", 4.5)):
            if ground == "raised" and ink == "dim":
                continue
            r = contrast(c[ink], c[ground])
            if r < least:
                bad.append(f"{room}: {ink} on {ground} is {r:.2f}, wants {least}")
    for i, ink in enumerate(c["ansi"]):
        r = contrast(ink, c["background"])
        if i in HUES and not BAND[0] <= r <= BAND[1]:
            bad.append(f"{room}: ansi{i + 1} on background is {r:.2f}, wants {BAND[0]} to {BAND[1]}")
        if i == 7 and r < 3:                    # bright black is meant to be dim
            bad.append(f"{room}: ansi8 on background is {r:.2f}, wants 3")
        bad += neon(f"{room}: ansi{i + 1}", ink, DUST_TERM)
    if not contrast(c["muted"], c["background"]) <= contrast(c["ansi"][6], c["background"]) <= contrast(c["foreground"], c["background"]):
        bad.append(f"{room}: ansi7 (white) should sit between muted and foreground")
    for ink in ("foreground", "white"):
        r = contrast(c[ink], c["background"])
        if r > LOUDEST[ink]:
            bad.append(f"{room}: {ink} on background is {r:.2f}, wants at most {LOUDEST[ink]}")
    for ink in ("accent", "working", "done", "unknown"):
        r = contrast(c[ink], c["background"])
        if r > BAND[1]:
            bad.append(f"{room}: {ink} on background is {r:.2f}, wants at most {BAND[1]}")
    for ink in ("accent", "working", "done", "unknown", "idle", "cursor", "frame", "foreground", "muted", "dim", "white"):
        bad += neon(f"{room}: {ink}", c[ink])
    bad += neon(f"{room}: blocked", c["blocked"], DUST_RED)
    if contrast(c["white"], c["background"]) <= contrast(c["foreground"], c["background"]):
        bad.append(f"{room}: white is no brighter than foreground")
    if not GROUND[0] <= lstar(c["background"]) <= GROUND[1]:
        bad.append(f"{room}: background is L* {lstar(c['background']):.1f}, wants {GROUND[0]} to {GROUND[1]}")
    return bad


def check_speech():
    """A character speaks in their own colour in whichever space is shown, so each must read on
    every room's bars."""
    with open(libsync.lib_path()) as f:
        said = re.findall(r'(\w+): \{ name: "[^"]*", speech: "(#[0-9a-fA-F]{6})"', f.read())
    bad = [] if len(said) == 9 else [f"lib.js: found {len(said)} speech colours, wants 9"]
    for who, ink in said:
        for room, c in ROOMS.items():
            for ground in ("chrome", "raised"):
                r = contrast(ink, c[ground])
                if r < 4.5:
                    bad.append(f"{who}: speech {ink} on the {room}'s {ground} is {r:.2f}, wants 4.5")
            r = contrast(ink, c["background"])
            if r > LOUDEST["ansi"]:
                bad.append(f"{who}: speech {ink} on the {room}'s background is {r:.2f}, wants at most {LOUDEST['ansi']}")
        bad += neon(f"{who}: speech", ink)
    return bad


def main():
    bad = check_speech()
    skins = {}
    for room, c in ROOMS.items():
        bad += check(room, c)
        t = theme_json(c)
        flat = dict(t["colors"])
        flat.update({f"ansi{i}": v for i, v in enumerate(t["ansi"])})
        skins[room] = flat
    if bad:
        print("\n".join(bad))
        sys.exit(1)
    with open(os.path.join(ROOT, "themes", f"{THEME}.json"), "w") as f:
        json.dump(theme_json(ROOMS["cargo"]), f, indent=2)
        f.write("\n")
    body = "const ROOM_SKINS = {\n" + "".join(
        f"  {room}: {json.dumps(flat)},\n" for room, flat in skins.items()) + "};\n"
    libsync.write_block("ROOM_SKINS", body)
    print(f"themes/{THEME}.json written, lib.js updated ({len(ROOMS)} room accents)")


if __name__ == "__main__":
    main()
