#!/usr/bin/python3
"""Draw the Firefly layout's still art in code: a picture for each room, the portraits and the icons.

Usage: /usr/bin/python3 tools/art/build.py
Everything is placed on a chunky pixel grid and scaled 4x with hard edges, like the sprites.
"""
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools", "sprites"))
import build as sprites  # noqa: E402

MODS = os.path.join(ROOT, "mods")
P = dict(sprites.PAL)
P["!"] = (20, 17, 15)        # the ship's steel: deep shadow, dark, mid, lit
P["@"] = (54, 51, 48)
P["#"] = (94, 89, 82)
P["$"] = (142, 135, 122)
P["%"] = (8, 10, 20)         # the Black
P["="] = (66, 52, 24)        # the galley's yellow wall: in shadow, lit
P["?"] = (118, 96, 44)
P[":"] = (62, 98, 54)        # the vine painted along it
P[";"] = (60, 18, 26)        # the shuttle's drapes: shadow, fold
P["<"] = (114, 28, 40)
P[">"] = (36, 52, 62)        # the infirmary: wall, tile line
P["/"] = (72, 98, 110)
P["("] = (50, 28, 14)        # the engine room's rust: wall, lit
P[")"] = (108, 60, 26)


class Art:
    def __init__(self, w, h, fill="0", alpha=False):
        self.w, self.h = w, h
        self.px = [[None if alpha else fill] * w for _ in range(h)]

    def put(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h and c is not None:
            self.px[y][x] = c

    def get(self, x, y):
        return self.px[int(y)][int(x)] if 0 <= x < self.w and 0 <= y < self.h else None

    def rect(self, x, y, w, h, c):
        for j in range(int(y), int(y + h)):
            for i in range(int(x), int(x + w)):
                self.put(i, j, c)

    def dither(self, x, y, w, h, a, b, phase=0):
        for j in range(int(y), int(y + h)):
            for i in range(int(x), int(x + w)):
                self.put(i, j, a if (i + j + phase) % 2 == 0 else b)

    def line(self, x0, y0, x1, y1, c):
        n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
        for k in range(n + 1):
            t = k / n
            self.put(round(x0 + (x1 - x0) * t), round(y0 + (y1 - y0) * t), c)

    def ring(self, cx, cy, r, rim, face=None):
        for j in range(int(cy - r) - 1, int(cy + r) + 2):
            for i in range(int(cx - r) - 1, int(cx + r) + 2):
                d = ((i - cx) ** 2 + (j - cy) ** 2) ** 0.5
                if d <= r - 0.9 and face:
                    self.put(i, j, face)
                elif d <= r + 0.2 and d > r - 0.9:
                    self.put(i, j, rim)

    def rows(self, x, y, rows, sub=None):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != ".":
                    self.put(x + i, y + j, (sub or {}).get(ch, ch))

    def save(self, path, scale=4):
        im = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c is not None:
                    im.putpixel((x, y), P[c] + (255,))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        im.resize((self.w * scale, self.h * scale), Image.NEAREST).save(path)


# ---- places: 36x36, transparent, lit from the right. One per room ----------------------------

PLACES = ("cargo", "bridge", "engine", "galley", "shuttle")


def place(kind):
    a = Art(36, 36, alpha=True)
    a.dither(2, 34, 32, 1, "2", None)
    if kind == "cargo":         # the cargo bay: ribs and a catwalk, the inner airlock door, crates lashed down
        a.rect(3, 4, 30, 30, "!")
        a.rect(3, 4, 2, 30, "@"); a.rect(5, 4, 1, 30, "#")                              # the ribs
        a.rect(30, 4, 2, 30, "#"); a.rect(32, 4, 1, 30, "$")
        a.rect(3, 3, 30, 1, "$"); a.rect(3, 4, 30, 1, "#")                              # the beam overhead
        a.rect(12, 16, 12, 18, "@"); a.rect(23, 16, 1, 18, "#"); a.rect(17, 16, 1, 18, "!")   # the airlock door
        a.rect(12, 15, 12, 1, "#"); a.rect(13, 21, 3, 2, "!"); a.rect(19, 21, 3, 2, "!")
        a.put(17, 13, "Y"); a.put(18, 13, "y")
        a.rect(6, 10, 24, 1, "#"); a.rect(6, 13, 24, 1, "$")                            # the catwalk and its rail
        for x in range(7, 30, 4):
            a.rect(x, 10, 1, 3, "@")
        for k in range(0, 10):                                                          # stairs down from it
            a.rect(24 + k // 2, 14 + k * 2, 3, 1, "#"); a.put(26 + k // 2, 14 + k * 2, "$")
        a.rect(6, 26, 8, 8, "f"); a.rect(13, 26, 1, 8, "F"); a.rect(6, 26, 1, 8, "a")   # crates
        a.rect(6, 29, 8, 1, "a"); a.put(9, 27, "K"); a.put(10, 27, "K"); a.put(10, 31, "K")
        a.rect(8, 21, 5, 5, "f"); a.rect(12, 21, 1, 5, "F"); a.rect(8, 21, 1, 5, "a"); a.rect(8, 23, 5, 1, "a")
        a.rect(15, 29, 5, 5, "O"); a.rect(19, 29, 1, 5, "A"); a.rect(15, 29, 1, 5, "o"); a.rect(15, 31, 5, 1, "o")
        a.rect(20, 5, 1, 3, "@"); a.rect(19, 8, 3, 1, "Y"); a.put(20, 9, "W")           # a work lamp
    elif kind == "bridge":      # the bridge: the Black through the windows, the console's lights, a pilot's chair
        a.rect(3, 4, 30, 30, "!")
        a.rect(4, 6, 28, 14, "%")
        for x, y, c in ((6, 8, "4"), (10, 15, "3"), (11, 9, "W"), (16, 12, "4"), (19, 7, "3"), (24, 16, "4"),
                        (27, 8, "5"), (29, 13, "3"), (8, 18, "3"), (21, 17, "W")):
            a.put(x, y, c)
        a.ring(25, 11, 3, "E", "D"); a.put(24, 10, "E"); a.put(26, 12, "d")              # a world, some way off
        a.rect(3, 5, 30, 1, "$"); a.rect(3, 20, 30, 1, "#")                             # the window frames
        a.rect(3, 5, 1, 16, "@"); a.rect(32, 5, 1, 16, "$")
        for x in (12, 22):
            a.line(x, 5, x + (1 if x > 17 else -1), 20, "#")
        a.rect(4, 21, 28, 6, "@"); a.rect(4, 21, 28, 1, "#"); a.rect(31, 21, 1, 6, "#") # the console
        for i, x in enumerate(range(6, 30, 3)):
            a.put(x, 23, ("Y", "R", "w", "Y", "B", "Y", "w", "R")[i])
        a.rect(8, 24, 4, 2, "b"); a.put(10, 24, "B"); a.rect(23, 24, 4, 2, "u"); a.put(25, 25, "w")
        a.put(27, 20, "w"); a.put(28, 20, "w"); a.put(28, 19, "w"); a.put(26, 20, "u"); a.put(29, 19, "K")    # a dinosaur, on watch
        a.rect(13, 27, 10, 7, "f"); a.rect(22, 27, 1, 7, "F"); a.rect(13, 27, 1, 7, "a")       # the chair's back
        a.rect(15, 24, 6, 3, "f"); a.rect(20, 24, 1, 3, "F"); a.rect(15, 24, 1, 3, "a")
        a.rect(4, 27, 9, 7, "!"); a.rect(23, 27, 9, 7, "!")
    elif kind == "engine":      # the engine room: the great wheel turning, its heart lit, a string of lights
        a.rect(3, 3, 30, 31, "(")
        a.rect(3, 3, 2, 31, "@"); a.rect(31, 3, 2, 31, "#")
        for k in range(12):                                                             # the glow thrown on the wall
            ang = k * 3.14159 / 6
            a.line(18, 18, 18 + 12 * __import__("math").cos(ang), 18 + 12 * __import__("math").sin(ang), ")")
        a.ring(18, 18, 12, "o", None); a.ring(18, 18, 11, "O", None)
        for x, y in ((26, 9), (27, 10), (28, 12), (29, 15), (29, 18)):
            a.put(x, y, "A")
        a.ring(18, 18, 6, "o", None)
        a.ring(18, 18, 4, "*", "^"); a.ring(18, 18, 2, "Y", "Y"); a.put(18, 18, "W"); a.put(19, 17, "W")
        a.rect(5, 31, 26, 3, "@"); a.dither(5, 32, 26, 1, "#", "@")                      # the deck grating
        for i, x in enumerate(range(6, 31, 3)):                                         # her fairy lights
            a.put(x, 4 + (i % 2), ("Y", "Q", "w", "B")[i % 4])
    elif kind == "galley":      # the galley: the long table under its lamp, the yellow wall and its painted vine
        a.rect(3, 4, 30, 30, "=")
        a.rect(4, 6, 28, 16, "?")
        import math
        for x in range(4, 32):
            y = 9 + round(2 * math.sin(x / 2.4))
            a.put(x, y, ":")
            if x % 5 == 1:
                a.put(x, y - 1, "R"); a.put(x + 1, y - 2, ":")
            if x % 5 == 3:
                a.put(x, y + 1, ":")
        a.rect(3, 4, 1, 30, "@"); a.rect(32, 4, 1, 30, "#"); a.rect(3, 3, 30, 1, "#")
        a.rect(17, 4, 1, 9, "@"); a.rect(15, 13, 5, 2, "Y"); a.rect(16, 12, 3, 1, "y"); a.put(17, 15, "W")    # the lamp
        for cx in (8, 16, 24):                                                          # chairs, pushed in
            a.rect(cx, 19, 4, 6, "f"); a.rect(cx + 3, 19, 1, 6, "F"); a.rect(cx, 19, 1, 6, "a"); a.rect(cx + 1, 21, 2, 2, "a")
        a.rect(5, 25, 26, 2, "F"); a.rect(5, 27, 26, 1, "f"); a.rect(5, 25, 1, 3, "a")   # the table
        a.rect(7, 28, 2, 6, "a"); a.rect(27, 28, 2, 6, "f")
        a.rect(12, 22, 3, 3, "2"); a.put(14, 22, "3"); a.put(15, 23, "3"); a.put(13, 21, "Y")    # a teapot, cups, strawberries
        a.put(18, 24, "5"); a.put(21, 24, "5"); a.put(24, 24, "R"); a.put(25, 24, "R"); a.put(25, 23, "w")
    else:   # shuttle: drapes and a swag of silk, a lantern, the couch, the Black through a round port
        a.rect(3, 4, 30, 30, ";")
        for x in range(4, 33):
            if x % 4 == 0:
                a.rect(x, 4, 1, 30, "<")
            elif x % 4 == 1:
                a.rect(x, 4, 1, 30, "r")
        import math
        for x in range(3, 33):                                                          # the swag, fringed in gold
            drop = round(3.5 * abs(math.sin((x - 3) / 30 * math.pi * 3)))
            a.rect(x, 4, 1, drop + 2, "R" if x % 3 else "Q")
            a.put(x, 6 + drop, "Y")
        a.ring(23.5, 16.5, 5, "Y", "%"); a.ring(23.5, 16.5, 6, "y", None)                # the port
        a.put(22, 15, "5"); a.put(25, 18, "4"); a.put(24, 14, "W"); a.put(21, 18, "3")
        a.rect(9, 9, 1, 4, "y"); a.rect(8, 13, 3, 4, "Y"); a.put(9, 14, "W"); a.put(9, 15, "W")    # the lantern
        a.rect(8, 17, 3, 1, "y"); a.put(9, 18, "R"); a.put(9, 19, "R")
        a.rect(5, 26, 26, 1, "Q"); a.rect(5, 27, 26, 3, "R"); a.rect(5, 30, 26, 1, "Y"); a.rect(5, 31, 26, 3, "r")    # the couch
        a.rect(5, 23, 2, 8, "r"); a.rect(29, 23, 2, 8, "R"); a.rect(30, 23, 1, 8, "Q")
        a.rect(8, 23, 5, 3, "P"); a.rect(12, 23, 1, 3, "U"); a.rect(14, 24, 4, 2, "O"); a.put(17, 24, "A")    # cushions
    a.save(os.path.join(MODS, "serenity-spaces", "art", f"{kind}.png"))


# ---- portraits: the sprite's own head and shoulders, against the part of the ship that is theirs --

HAUNT = {"mal": "cargo", "zoe": "cargo", "jayne": "bunk", "wash": "bridge", "kaylee": "engine",
         "inara": "shuttle", "simon": "infirmary", "river": "black", "book": "galley"}


def backdrop(a, where):
    """What is behind the head, kept dark so the face stands out. Returns the frame's two colours."""
    if where == "cargo":        # steel ribs and the catwalk's rail
        a.rect(0, 0, 22, 22, "!")
        for x in (4, 17):
            a.rect(x, 0, 2, 22, "@")
        a.rect(0, 12, 22, 1, "@"); a.rect(0, 7, 22, 1, "@")
        a.put(11, 3, "y"); a.put(11, 4, "Y")
        return "@", "#"
    if where == "bunk":         # a bunk's wall, and what hangs on it
        a.rect(0, 0, 22, 22, "!")
        a.rect(0, 9, 22, 1, "@"); a.rect(0, 16, 22, 1, "@")
        a.rect(13, 4, 8, 1, "3"); a.rect(13, 5, 3, 1, "a"); a.rect(2, 12, 6, 1, "3"); a.rect(2, 13, 2, 1, "a")
        return "@", "#"
    if where == "bridge":       # the Black through the bridge windows
        a.rect(0, 0, 22, 22, "%")
        for x, y, c in ((3, 4, "4"), (17, 3, "3"), (19, 9, "5"), (2, 12, "3"), (14, 7, "3"), (6, 9, "4")):
            a.put(x, y, c)
        a.line(8, 0, 6, 21, "@"); a.rect(0, 16, 22, 6, "!"); a.rect(0, 16, 22, 1, "@")
        a.put(3, 18, "Y"); a.put(18, 18, "w"); a.put(15, 19, "R")
        return "@", "$"
    if where == "engine":       # the wheel's rim, and its glow
        a.rect(0, 0, 22, 22, "(")
        a.ring(20, 12, 13, "o", None); a.ring(20, 12, 12, ")", None); a.ring(20, 12, 6, ")", None)
        for i, x in enumerate(range(2, 21, 4)):
            a.put(x, 2 + (i % 2), ("Y", "Q", "w", "B")[i % 4])
        return "o", "O"
    if where == "shuttle":      # the drapes
        a.rect(0, 0, 22, 22, ";")
        for x in range(0, 22, 4):
            a.rect(x, 0, 1, 22, "<")
        for x in range(22):
            a.put(x, 2 + (1 if x % 6 < 3 else 0), "y")
        return "y", "Y"
    if where == "infirmary":    # pale tiles and a lamp
        a.rect(0, 0, 22, 22, ">")
        for k in range(0, 22, 6):
            a.rect(k, 0, 1, 22, "/"); a.rect(0, k, 22, 1, "/")
        a.rect(15, 2, 4, 1, "5"); a.put(16, 3, "4")
        return "/", "4"
    if where == "black":        # the Black itself, and a haze of something
        a.rect(0, 0, 22, 22, "%")
        a.dither(0, 12, 22, 10, "p", "%"); a.dither(0, 17, 22, 5, "p", "p")
        for x, y, c in ((3, 3, "5"), (17, 5, "4"), (8, 8, "3"), (19, 13, "U"), (2, 15, "U"), (13, 2, "3")):
            a.put(x, y, c)
        return "P", "U"
    a.rect(0, 0, 22, 22, "=")   # galley: the yellow wall and its vine
    for x in range(22):
        y = 5 + (1 if x % 6 < 3 else 0)
        a.put(x, y, ":")
        if x % 6 == 1:
            a.put(x, y - 1, "R")
    return "o", "A"


def portrait_art(name):
    spec = sprites.CAST[name]
    fig = sprites.draw(spec, sprites.frames_for(name)["rest"][0][1])
    hip_y = sprites.GROUND - 1 - (spec.thigh + spec.shin)
    neck_y = hip_y - spec.torso
    cx, cy = spec.cx + 1, neck_y - 2
    a = Art(22, 22, "!")
    rim, lit = backdrop(a, HAUNT[name])
    for j in range(22):
        for i in range(22):
            c = fig.get(cx - 11 + i, cy - 11 + j)
            if c != ".":
                a.put(i, j, c)
    a.rect(0, 0, 22, 1, rim); a.rect(0, 21, 22, 1, rim); a.rect(0, 0, 1, 22, rim); a.rect(21, 0, 1, 22, lit)
    return a


def portrait(name):
    a = portrait_art(name)
    for mod in ("serenity-tabs", "serenity-agents", "serenity-toast"):
        a.save(os.path.join(MODS, mod, "art", f"{name}.png"))
    # A bigger copy for macOS banners, which scale small pictures up softly.
    a.save(os.path.join(MODS, "serenity-toast", "art", f"banner-{name}.png"), scale=12)


# ---- icons: 10x10 ------------------------------------------------------------------------------

ICONS = {
    "files": [      # a Cortex screen
        "1111111111",
        "1bbbbbbbb2",
        "1bWWbbBbb2",
        "1bbbbbbbb2",
        "1bWWWWbbb2",
        "1bbbbbbbb2",
        "1bWWWbbBb2",
        "1222222222",
        "...1221...",
        "..122222..",
    ],
    "changes": [    # the cargo manifest, on its board
        "...4444...",
        ".fff44fffF",
        ".fWWWWWWfF",
        ".fW33W3WfF",
        ".fWWWWWWfF",
        ".fW3W33WfF",
        ".fWWWWWWfF",
        ".fW33WWWfF",
        ".fWWWWWWfF",
        ".aaaaaaaaf",
    ],
    "backdrop": [   # the Black: one bright star and a few far ones
        "....Y.....",
        "....Y....5",
        "...YWY....",
        ".YYWWWYY..",
        "...YWY....",
        "....Y.....",
        "....Y..5..",
        ".5......5.",
        "......5...",
        "..5.......",
    ],
    "inbox": [      # a wave coming in
        "..........",
        "2222222222",
        "2KKKKKKKK3",
        "2KKwKKKKK3",
        "2KwKwKKwK3",
        "2wKKKwKwK3",
        "2KKKKKwKK3",
        "2KKKKKKKK3",
        "2333333333",
        "..........",
    ],
}


def icon(name):
    a = Art(10, 10, alpha=True)
    a.rows(0, 0, ICONS[name])
    a.save(os.path.join(MODS, "serenity-tabs", "art", f"{name}.png"))


def main():
    for kind in PLACES:
        place(kind)
    for name in sprites.CAST:
        portrait(name)
    for name in ICONS:
        icon(name)
    print("art written")


if __name__ == "__main__":
    main()
