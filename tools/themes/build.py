#!/usr/bin/python3
"""The five rooms' colours, from one table, written two ways:

  themes/<name>.json                 the window themes Herdr switches between (terminals included);
  the ROOM_SKINS block in lib.js      the same colours for the layout's own mods, so the bars change
                                     in the same frame as the space does.

Usage: /usr/bin/python3 tools/themes/build.py
Every theme is dark. In each, `blocked` is a red and `done` a gold, so a status reads the same in
every space; `working` is a cool colour (teal, jade or blue) and `accent` the room's own.

The rooms are one warm family: the same lightness and contrasts everywhere, only the tint moves
(brown in the cargo bay, steel blue on the bridge, rust in the engine room, ochre and green in the
galley, burgundy in the shuttle).

They are soft on purpose: backgrounds lifted off black, text at about 11 to 1 rather than 16, no
pure white, every colour in one quiet band. check() holds them there from both sides: text has to
read, and nothing may glare.
"""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import libsync  # noqa: E402

# room -> (theme name, colours). `frame` is the colour of borders, drawn at a fifth strength (BORDER);
# `white` is the terminal's bright white.
BORDER = "38"
ROOMS = {
    # Brown coat and leather, lantern light on steel decking.
    "cargo": ("firefly", dict(
        background="#1d1712", canvas="#19130e", chrome="#221c17", popover="#251f1a", raised="#302a24", input="#29241e",
        foreground="#d4c9bf", muted="#a69889", dim="#7f7162", white="#dfd8cf", accent="#c09c6e", frame="#a18366",
        selection="#453829", cursor="#c2a76a",
        working="#69acb9", blocked="#c86f66", done="#c2a76a", idle="#756a5e", unknown="#a790ba",
        ansi=["#d48b86", "#86ad8a", "#bba670", "#80a2c2", "#b594b4", "#77acad", "#c4b9af",
              "#746a5f", "#e7a19b", "#9cc1a0", "#ceb987", "#98b7d5", "#c9aac8", "#91c1c2"])),
    # Blue-grey steel, the console's glow, an amber frame.
    "bridge": ("firefly-bridge", dict(
        background="#13191f", canvas="#0f141a", chrome="#171e23", popover="#1b2127", raised="#252c32", input="#1f252b",
        foreground="#c2cdd6", muted="#8d9daa", dim="#667683", white="#d1dae2", accent="#77a8c8", frame="#9c8563",
        selection="#2b3c48", cursor="#c2a76a",
        working="#68aeae", blocked="#c96f66", done="#c2a76a", idle="#616e78", unknown="#a492bc",
        ansi=["#d48b8c", "#8aac86", "#c0a471", "#7da3c0", "#b394b7", "#79adaa", "#b2bdc6",
              "#626d78", "#e8a0a2", "#a1c19d", "#d2b888", "#95b9d4", "#c7abcb", "#91c1be"])),
    # Rust and copper round the turning engine.
    "engine": ("firefly-engine", dict(
        background="#211613", canvas="#1b120e", chrome="#251a17", popover="#291e1a", raised="#342824", input="#2d221e",
        foreground="#dac8c0", muted="#af958b", dim="#886e64", white="#e5d6d0", accent="#d69270", frame="#a7806e",
        selection="#48362d", cursor="#c3a76b",
        working="#70ae9a", blocked="#c96f66", done="#c3a76b", idle="#7c6860", unknown="#ad8fb6",
        ansi=["#d48c82", "#83ad8d", "#b8a770", "#83a1c3", "#b893b1", "#78acb0", "#cab8b0",
              "#7b6860", "#e7a298", "#9ac2a3", "#cbbb88", "#9bb7d6", "#ccaac6", "#91c1c4"])),
    # Ochre wood and the faded green of the painted vines.
    "galley": ("firefly-galley", dict(
        background="#1c1810", canvas="#17130c", chrome="#201c14", popover="#242018", raised="#2e2b22", input="#28241c",
        foreground="#d1cbbc", muted="#a29a85", dim="#7b735e", white="#ddd9cd", accent="#8bab80", frame="#948862",
        selection="#323d2e", cursor="#c2a76a",
        working="#6eabc0", blocked="#c96f66", done="#c2a76a", idle="#726c5b", unknown="#a990b8",
        ansi=["#d48c84", "#84ad8b", "#baa771", "#82a2c3", "#b793b3", "#78acaf", "#c0bbac",
              "#726c5d", "#e8a19a", "#9cc2a2", "#ccba87", "#99b7d6", "#cbaac7", "#91c1c3"])),
    # Burgundy drapes and silk rose, a gilt frame.
    "shuttle": ("firefly-shuttle", dict(
        background="#201617", canvas="#1c1113", chrome="#251a1c", popover="#291d1f", raised="#34282a", input="#2d2224",
        foreground="#dbc7c9", muted="#b09498", dim="#886d71", white="#e6d5d8", accent="#d58f97", frame="#998663",
        selection="#493537", cursor="#c2a76b",
        working="#77ae92", blocked="#c96f66", done="#c2a76b", idle="#7d676a", unknown="#9b94c0",
        ansi=["#d48b88", "#87ad89", "#bda671", "#7fa2c2", "#b594b5", "#78adad", "#cbb7b9",
              "#7b676a", "#e7a19e", "#9ec19f", "#cfb987", "#97b8d5", "#c9abc9", "#91c1c0"])),
}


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
LOUDEST = dict(foreground=11.5, white=13, ansi=10)


def check(room, c):
    """Text must read on both the terminal background and the bars, and nothing may glare."""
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
        least = 3 if i in (7,) else 4.5       # bright black is meant to be dim
        r = contrast(ink, c["background"])
        if r < least:
            bad.append(f"{room}: ansi{i + 1} on background is {r:.2f}, wants {least}")
        if r > LOUDEST["ansi"]:
            bad.append(f"{room}: ansi{i + 1} on background is {r:.2f}, wants at most {LOUDEST['ansi']}")
    for ink in ("foreground", "white"):
        r = contrast(c[ink], c["background"])
        if r > LOUDEST[ink]:
            bad.append(f"{room}: {ink} on background is {r:.2f}, wants at most {LOUDEST[ink]}")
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
        for room, (_, c) in ROOMS.items():
            for ground in ("chrome", "raised"):
                r = contrast(ink, c[ground])
                if r < 4.5:
                    bad.append(f"{who}: speech {ink} on the {room}'s {ground} is {r:.2f}, wants 4.5")
            r = contrast(ink, c["background"])
            if r > LOUDEST["ansi"]:
                bad.append(f"{who}: speech {ink} on the {room}'s background is {r:.2f}, wants at most {LOUDEST['ansi']}")
    return bad


def main():
    bad = check_speech()
    skins = {}
    for room, (name, c) in ROOMS.items():
        bad += check(room, c)
        t = theme_json(c)
        with open(os.path.join(ROOT, "themes", f"{name}.json"), "w") as f:
            json.dump(t, f, indent=2)
            f.write("\n")
        flat = dict(t["colors"])
        flat.update({f"ansi{i}": v for i, v in enumerate(t["ansi"])})
        skins[room] = flat
    if bad:
        print("\n".join(bad))
        sys.exit(1)
    body = "const ROOM_SKINS = {\n" + "".join(
        f"  {room}: {json.dumps(flat)},\n" for room, flat in skins.items()) + "};\n"
    libsync.write_block("ROOM_SKINS", body)
    print(f"{len(ROOMS)} themes written, lib.js updated")


if __name__ == "__main__":
    main()
