#!/usr/bin/python3
"""Check the shipped sprite frames: every frame the mod will ask for exists, is 144x192, has hard
alpha, sits on the 4x pixel grid and stays within 16 colours. Exit 1 on any failure."""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SPRITES = os.path.join(ROOT, "mods", "serenity-agents", "sprites")

with open(os.path.join(HERE, "out", "delays.json")) as f:
    delays = json.load(f)

problems, frames = [], 0
for job, states in delays.items():
    palette = set()
    for state, ms in states.items():
        for i in range(len(ms)):
            name = f"{job}-{state}-{i}.png"
            path = os.path.join(SPRITES, name)
            if not os.path.exists(path):
                problems.append(f"{name}: missing")
                continue
            frames += 1
            im = Image.open(path).convert("RGBA")
            if im.size != (144, 192):
                problems.append(f"{name}: {im.size}")
            px = im.load()
            for y in range(0, 192, 4):
                for x in range(0, 144, 4):
                    block = {px[x + dx, y + dy] for dx in range(4) for dy in range(4)}
                    if len(block) != 1:
                        problems.append(f"{name}: off the 4x grid at {x},{y}")
                        break
                    r, g, b, a = px[x, y]
                    if a not in (0, 255):
                        problems.append(f"{name}: soft alpha")
                    if a:
                        palette.add((r, g, b))
    if len(palette) > 16:
        problems.append(f"{job}: {len(palette)} colours")
    print(f"{job:9s} {sum(len(v) for v in states.values()):3d} frames, {len(palette):2d} colours")
extra = sorted(set(os.listdir(SPRITES)) - {f"{j}-{s}-{i}.png" for j, st in delays.items() for s, ms in st.items() for i in range(len(ms))})
if extra:
    problems.append(f"unreferenced files: {extra[:5]}")
print(f"{frames} frames checked")
for p in problems[:20]:
    print("FAIL", p)
sys.exit(1 if problems else 0)
