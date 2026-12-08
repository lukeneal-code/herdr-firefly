#!/usr/bin/python3
"""Draw the crew of Serenity as adventure-game sprites, pixel by pixel, from code.

Usage: /usr/bin/python3 tools/sprites/build.py
Writes mods/serenity-agents/sprites/<job>-<state>-<n>.png (36x48 pixels at 4x = 144x192),
tools/sprites/out/sheet-crew.png (a contact sheet) and tools/sprites/out/delays.json, and puts
the frame timings into lib.js.

engine.py holds how a figure is drawn; cast_crew.py who is drawn.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(ROOT, "tools"))

from PIL import Image  # noqa: E402

import engine  # noqa: E402
from engine import CAST, FRAMES, GROUND, H, PAL, SCALE, W, draw  # noqa: E402,F401
import libsync  # noqa: E402

OUT = os.path.join(ROOT, "mods", "serenity-agents", "sprites")
SHEETS = os.path.join(HERE, "out")

# Loading the cast adds it to CAST, in the order of lib.js's JOBS.
import cast_crew  # noqa: E402,F401
ROOMS = {"crew": list(CAST)}       # close.py takes "crew" for everyone


def frames_for(name):
    return FRAMES[name]()


def sheet(names, path):
    """A contact sheet on a card colour: a row per character, two rest frames, two talk frames,
    then the whole working loop."""
    rows = []
    for name in names:
        f = frames_for(name)
        picks = [f["rest"][0], f["rest"][2], f["blocked"][1], f["blocked"][3]] + list(f["working"])
        rows.append([draw(CAST[name], p).image() for _, p in picks])
    cols = max(len(r) for r in rows)
    im = Image.new("RGBA", (cols * W * SCALE, len(rows) * H * SCALE), (34, 28, 23, 255))
    for j, row in enumerate(rows):
        for i, cell in enumerate(row):
            im.alpha_composite(cell, (i * W * SCALE, j * H * SCALE))
    im.save(path)


def main():
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(SHEETS, exist_ok=True)
    for f in os.listdir(OUT):
        if f.endswith(".png"):
            os.remove(os.path.join(OUT, f))
    delays = {}
    total = 0
    for name, spec in CAST.items():
        delays[name] = {}
        for state, frames in frames_for(name).items():
            delays[name][state] = [ms for ms, _ in frames]
            for i, (_, p) in enumerate(frames):
                draw(spec, p).image().save(os.path.join(OUT, f"{name}-{state}-{i}.png"))
                total += 1
    with open(os.path.join(SHEETS, "delays.json"), "w") as f:
        json.dump(delays, f, indent=1)
    libsync.write_block("SPRITE_DELAYS", "const SPRITE_DELAYS = {\n" + "".join(
        f"  {name}: {{ " + ", ".join(f"{state}: {json.dumps(ms)}" for state, ms in states.items()) + " },\n"
        for name, states in delays.items()) + "};\n")
    sheet(list(CAST), os.path.join(SHEETS, "sheet-crew.png"))
    print(f"{total} frames, {len(CAST)} characters")


if __name__ == "__main__":
    main()
