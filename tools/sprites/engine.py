"""The sprite engine: how every figure of the cast is drawn, pixel by pixel, from code.

After the VGA adventure games of 1990-93:
  - a small skeleton (hips, spine, two-bone arms and legs) posed by hand per frame;
  - limbs and coats rasterised without anti-aliasing, then lit from the right (where the figure
    looks): a light edge facing the light, a dark edge away from it;
  - heads are hand-placed pixel maps with eye and mouth cells that blink and talk;
  - three-tone colour ramps, at most 16 colours a character.

The crew live in cast_crew.py, which adds its heads to HEADS, its figures to CAST and its frames
to FRAMES. A figure that is not a person can set Spec.custom and draw itself.
"""
import math
import os
import sys
from functools import lru_cache

from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dust import dust  # noqa: E402

# Every colour is drawn dusty: PAL keeps the colours as designed, and ink() takes the saturation
# off at the moment a pixel is written (tools/dust.py), so nothing on screen is neon.
ink = lru_cache(maxsize=None)(lambda rgb: dust(rgb) + (255,))

W, H, SCALE = 36, 48, 4
GROUND = 45          # the row the soles rest on

PAL = {
    # A cool grey ramp, black to white.
    "K": (6, 8, 14), "1": (26, 31, 44), "2": (50, 58, 76), "3": (98, 108, 128),
    "4": (150, 160, 178), "5": (204, 212, 224), "W": (255, 255, 255),
    # Navy (Simon's waistcoat), crimson (Inara's silk), plum and lilac (River's dress), denim.
    "n": (13, 20, 46), "N": (27, 42, 88), "M": (58, 84, 150),
    "r": (122, 16, 34), "R": (216, 38, 60), "Q": (255, 112, 124),
    "p": (56, 22, 74), "P": (112, 52, 138), "U": (176, 116, 204), "0": (218, 184, 230),
    "d": (34, 58, 104), "D": (70, 110, 170), "E": (134, 174, 224),
    # Skin, light and brown; hair brown and near-black.
    "s": (196, 138, 110), "S": (238, 190, 158), "T": (255, 228, 206),
    "h": (92, 54, 38), "H": (146, 94, 64), "I": (192, 134, 96),
    "x": (36, 22, 18), "X": (86, 54, 38),
    # The brown coat (Mal's duster, Zoe's waistcoat, any leather).
    "a": (58, 36, 24), "f": (104, 68, 42), "F": (150, 104, 66),
    # Tan (Wash's shirt), a dull maroon (Mal's shirt, Zoe's), khaki (a flight suit).
    "o": (118, 70, 28), "O": (190, 120, 52), "A": (234, 172, 98),
    "m": (78, 16, 18), "L": (150, 34, 30), "l": (204, 74, 58),
    "g": (74, 80, 68), "G": (130, 132, 108), "J": (182, 182, 150),
    # Olive (Kaylee's coveralls).
    "6": (50, 62, 38), "7": (92, 108, 60), "8": (142, 156, 94),
    # Lights and metal: gold, and a cold blue.
    "y": (168, 120, 20), "Y": (242, 193, 78),
    "b": (40, 110, 190), "B": (79, 195, 255),
    # Green: a toy stegosaurus, a pattern of leaves.
    "v": (20, 50, 38), "u": (38, 88, 64), "w": (86, 148, 106), "j": (118, 236, 142),
    # Blond's highlight (over y, Y), and the orange of a knitted hat.
    "+": (255, 232, 164),
    "&": (132, 44, 20), "*": (206, 86, 34), "^": (246, 140, 72),
}

# Shading recipes: base mass, the shadow edge, the second pixel in from the light, top edges, the rim.
NAVY = dict(base="N", dark="n", mid="N", top="M", rim="M")
BLACK = dict(base="1", dark="K", mid="1", top="2", rim="3")
DARK = dict(base="1", dark="K", mid="1", top="2", rim="2")
RED = dict(base="R", dark="r", mid="R", top="Q", rim="Q")
LILAC = dict(base="U", dark="P", mid="U", top="0", rim="0")
TAN = dict(base="O", dark="o", mid="O", top="A", rim="A")
MAROON = dict(base="L", dark="m", mid="L", top="l", rim="l")
DUSTER = dict(base="f", dark="a", mid="f", top="F", rim="F")
LEATHER = dict(base="a", dark="K", mid="a", top="f", rim="f")
OLIVE = dict(base="7", dark="6", mid="7", top="8", rim="8")
KHAKI = dict(base="G", dark="g", mid="G", top="J", rim="J")
WHITE = dict(base="5", dark="4", mid="5", top="W", rim="W")
GREY = dict(base="3", dark="2", mid="3", top="4", rim="4")
SKIN = dict(base="S", dark="s", mid="S", top="T", rim="T")
BROWN = dict(base="H", dark="h", mid="H", top="I", rim="I")
SAND = dict(base="H", dark="h", mid="H", top="I", rim="I")     # the same browns worn as cloth

FAR = {"W": "5", "5": "4", "4": "3", "3": "2", "2": "1", "1": "K", "K": "K",
       "M": "N", "N": "n", "n": "n", "Q": "R", "R": "r", "r": "r", "0": "U", "U": "P", "P": "p", "p": "p",
       "E": "D", "D": "d", "d": "d", "T": "S", "S": "s", "s": "s", "I": "H", "H": "h", "h": "h",
       "A": "O", "O": "o", "o": "o", "l": "L", "L": "m", "m": "m",
       "F": "f", "f": "a", "a": "a", "8": "7", "7": "6", "6": "6",
       "J": "G", "G": "g", "g": "g", "Y": "y", "y": "y", "B": "b", "b": "b",
       "w": "u", "u": "v", "v": "v", "j": "w",
       "+": "Y", "^": "*", "*": "&", "&": "&"}


def far(pal):
    """The same cloth one step further from the light: far limbs read as behind."""
    return {k: FAR.get(v, v) for k, v in pal.items()}


def rad(a):
    return math.radians(a)


def fk(p, angle, length):
    """The far end of a bone hanging from p: 0 is straight down, 90 points forward (right), 180 up."""
    return (p[0] + length * math.sin(rad(angle)), p[1] + length * math.cos(rad(angle)))


class Fig:
    def __init__(self):
        self.px = [["."] * W for _ in range(H)]

    def put(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < W and 0 <= y < H and c != ".":
            self.px[y][x] = c

    def get(self, x, y):
        return self.px[y][x] if 0 <= x < W and 0 <= y < H else "."

    def blit(self, rows, x0, y0, sub=None):
        for j, row in enumerate(rows):
            for i, c in enumerate(row):
                c = (sub or {}).get(c, c)
                self.put(x0 + i, y0 + j, c)

    def shade(self, mask, pal, lit_from=1):
        """Paint a part: rim where it faces the light, a softer second pixel, darker away from it."""
        def inside(x, y):
            return 0 <= x < W and 0 <= y < H and mask[y][x]
        for y in range(H):
            for x in range(W):
                if not mask[y][x]:
                    continue
                if not inside(x + lit_from, y):
                    c = pal["rim"]
                elif not inside(x, y - 1):
                    c = pal["top"]
                elif not inside(x + 2 * lit_from, y):
                    c = pal["mid"]
                elif not inside(x - lit_from, y):
                    c = pal["dark"]
                else:
                    c = pal["base"]
                self.px[y][x] = c

    def image(self):
        im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        for y in range(H):
            for x in range(W):
                c = self.px[y][x]
                if c != ".":
                    im.putpixel((x, y), ink(PAL[c]))
        return im.resize((W * SCALE, H * SCALE), Image.NEAREST)


def new_mask():
    return [[False] * W for _ in range(H)]


def m_set(mask, x, y):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W and 0 <= y < H:
        mask[y][x] = True


def m_block(mask, x, y, w):
    """A w-by-w block whose top-left sits so the block is centred on (x, y)."""
    x0, y0 = int(round(x - (w - 1) / 2)), int(round(y - (w - 1) / 2))
    for j in range(w):
        for i in range(w):
            m_set(mask, x0 + i, y0 + j)


def m_bone(mask, a, b, w0, w1=None):
    w1 = w0 if w1 is None else w1
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1])) * 2) + 1
    for k in range(n + 1):
        t = k / n
        m_block(mask, a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, w0 if t < 0.5 else w1)


def m_trap(mask, y0, l0, r0, y1, l1, r1):
    """A trapezoid between two rows, edges interpolated."""
    y0, y1 = int(round(y0)), int(round(y1))
    for y in range(y0, y1 + 1):
        t = (y - y0) / max(1, y1 - y0)
        for x in range(int(round(l0 + (l1 - l0) * t)), int(round(r0 + (r1 - r0) * t)) + 1):
            m_set(mask, x, y)


def line(fig, a, b, c):
    n = int(max(abs(b[0] - a[0]), abs(b[1] - a[1]))) + 1
    for k in range(n + 1):
        t = k / n
        fig.put(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, c)


# ---- heads: hand-placed. e = eye, m = mouth, facing right, lit from the right ---------------
# name -> dict(ax=<the column the neck sits under>, rows=[...], chin=<row of the jaw, if not the last>)
HEADS = {}
CAST = {}       # name -> Spec, in the order the casts are loaded
FRAMES = {}     # name -> a function returning dict(rest=, blocked=, working=) of (ms, pose) lists


def add_heads(heads):
    for name, head in heads.items():
        assert len({len(r) for r in head["rows"]}) == 1, f"{name}: ragged head rows"
        for row in head["rows"]:
            for c in row:
                assert c in ".em" or c in PAL, f"{name}: unknown colour {c!r}"
    HEADS.update(heads)


class Spec:
    def __init__(self, name, **kw):
        self.name = name
        self.cx = 17
        self.thigh, self.shin = 8, 8
        self.torso = 13
        self.sh, self.waist = 5, 4            # half-widths
        self.upper, self.lower = 6, 6
        self.arm_w, self.leg_w = (3, 3), (3, 3)
        self.top = DARK
        self.legs = DARK                       # thighs
        self.shins = None                      # defaults to legs (boots differ)
        self.sleeve = None                     # defaults to top (or the coat)
        self.skin = SKIN
        self.shoe = ("K", "3")                 # body, toe highlight
        self.coat = None                       # dict(len=, flare=, pal=)
        self.eye, self.eye_blink = "K", "s"
        self.mouth = ("s", "K")                # closed, open
        self.belly = 0
        self.hand = 2
        self.detail = None                     # callable(fig, J, pose)
        self.custom = None                     # callable(spec, pose) -> Fig: not a person at all
        self.__dict__.update(kw)


STAND = dict(dx=0, dy=0, lean=0, head=(0, 0), blink=False, mouth=0,
             far_arm=(-3, 2), near_arm=(2, 6), far_leg=(4, 0), near_leg=(-4, 0),
             hem=0, hands=(True, True), near_prop=None, far_prop=None, fx=None, behind=None, mid=None)


def pose(**kw):
    p = dict(STAND)
    p.update(kw)
    return p


def pool(fig, cx):
    """A pool of light under the feet anchors the figure on a dark card."""
    for x in range(cx - 9, cx + 11):
        for y in (GROUND, GROUND + 1):
            edge = abs(x - cx - 1) > (9 if y == GROUND else 7)
            if not edge and (x + y) % 2 == 0:
                fig.put(x, y, "2")


def draw(spec, p):
    if spec.custom:
        return spec.custom(spec, p)
    fig = Fig()
    cx = spec.cx + p["dx"]
    hip = (cx, GROUND - 1 - (spec.thigh + spec.shin) + p["dy"])
    lean_dx = spec.torso * math.sin(rad(p["lean"]))
    neck = (cx + lean_dx, hip[1] - spec.torso)
    shoulder = (neck[0], neck[1] + 2)
    J = dict(hip=hip, neck=neck, shoulder=shoulder, cx=cx, spec=spec)

    pool(fig, spec.cx)

    if p["behind"]:
        p["behind"](fig, J, p)

    # Three-quarter view, facing right: the near arm hangs off the trailing (left) shoulder and
    # crosses the chest when it reaches forward; the far arm leads, a step darker.
    def arm(side, angles, hand, prop, pal):
        s = (shoulder[0] + (spec.sh if side == "far" else -spec.sh - 1), shoulder[1] + 1)
        e = fk(s, angles[0], spec.upper)
        h = fk(e, angles[1], spec.lower)
        mask = new_mask()
        m_bone(mask, s, e, spec.arm_w[0])
        m_bone(mask, e, h, spec.arm_w[1])
        fig.shade(mask, far(pal) if side == "far" else pal)
        J[f"{side}_hand"] = h
        J[f"{side}_elbow"] = e
        if hand:
            hm = new_mask()
            m_block(hm, h[0] + 0.3 * math.sin(rad(angles[1])), h[1] + 0.3 * math.cos(rad(angles[1])) + 0.5, spec.hand)
            fig.shade(hm, far(spec.skin) if side == "far" else spec.skin)
        if prop:
            prop(fig, h, angles[1], J, p)

    def leg(side, angles):
        s = (hip[0] + (2 if side == "far" else -2), hip[1])
        k = fk(s, angles[0], spec.thigh)
        a = fk(k, angles[1], spec.shin)
        a = (a[0], min(a[1], GROUND - 2))       # planted: the ankle never sinks below the floor
        thigh_pal, shin_pal = spec.legs, spec.shins or spec.legs
        if side == "far":
            thigh_pal, shin_pal = far(thigh_pal), far(shin_pal)
        mask = new_mask()
        m_bone(mask, s, k, spec.leg_w[0])
        fig.shade(mask, thigh_pal)
        mask = new_mask()
        m_bone(mask, k, a, spec.leg_w[1])
        fig.shade(mask, shin_pal)
        J[f"{side}_ankle"] = a
        J[f"{side}_knee"] = k
        ax, ay = int(round(a[0])), int(round(a[1]))
        body, toe = spec.shoe
        if side == "far":
            toe = FAR.get(toe, toe)
        for i in range(-2, 3):
            fig.put(ax + i, ay + 2, body)
        for i in range(-1, 3):
            fig.put(ax + i, ay + 1, body)
        fig.put(ax + 2, ay + 1, toe)
        fig.put(ax + 3, ay + 2, body)

    sleeve = spec.sleeve or (spec.coat["pal"] if spec.coat else spec.top)
    arm("far", p["far_arm"], p["hands"][0], p["far_prop"], sleeve)
    leg("far", p["far_leg"])
    leg("near", p["near_leg"])

    # Torso: shoulders to hips, with an optional belly pushed forward.
    mask = new_mask()
    m_trap(mask, shoulder[1], shoulder[0] - spec.sh, shoulder[0] + spec.sh,
           hip[1] + 1, hip[0] - spec.waist, hip[0] + spec.waist + spec.belly)
    if spec.belly:
        mid = (shoulder[1] + hip[1]) / 2
        m_trap(mask, mid - 1, hip[0], hip[0] + spec.waist + spec.belly + 1, hip[1], hip[0], hip[0] + spec.waist + spec.belly + 1)
    fig.shade(mask, spec.top)

    if spec.coat:
        c = spec.coat
        hem_y = min(hip[1] + c["len"], GROUND - 3)
        mask = new_mask()
        # The back of the coat (left) trails a little; the front hangs straighter.
        m_trap(mask, shoulder[1], shoulder[0] - spec.sh, shoulder[0] + spec.sh,
               hem_y, hip[0] - c["flare"] - 1 + p["hem"], hip[0] + c["flare"] - 1 + min(0, p["hem"]))
        fig.shade(mask, c["pal"])
        J["hem_y"] = hem_y
        hx, hy = int(round(hip[0])), int(round(hip[1]))
        # A back vent and a hanging fold, drawn in the cloth's shadow tone.
        for y in range(hy + 1, hem_y + 1):
            t = (y - hy) / max(1, hem_y - hy)
            fig.put(hx - 2 - round(t * (c["flare"] - spec.waist) * 0.5) + p["hem"] * (1 if t > 0.5 else 0), y, c["pal"]["dark"])

    if spec.detail:
        spec.detail(fig, J, p)
    if p["mid"]:
        p["mid"](fig, J, p)

    # Head.
    head = HEADS[spec.name]
    rows = head["rows"]
    chin = head.get("chin", len(rows) - 1)
    mouth = spec.mouth[1] if p["mouth"] else spec.mouth[0]
    sub = {"e": spec.eye_blink if p["blink"] else spec.eye, "m": mouth}
    hx = int(round(neck[0] + p["head"][0])) - head["ax"]
    hy = int(round(neck[1] + p["head"][1])) - chin + 2
    fig.blit(rows, hx, hy, sub)
    J["head"] = (hx, hy)
    cells = [(hx + i, hy + j) for j, row in enumerate(rows) for i, c in enumerate(row) if c == "m"]
    J["mouth"] = max(cells) if cells else (hx, hy)
    J["eyes"] = [(hx + i, hy + j) for j, row in enumerate(rows) for i, c in enumerate(row) if c == "e"]
    if p["mouth"] == 2:      # wide: the jaw drops a pixel
        for x, y in cells[1:] if len(cells) > 2 else cells:
            fig.put(x, y + 1, spec.mouth[1])

    arm("near", p["near_arm"], p["hands"][1], p["near_prop"], sleeve)

    if p["fx"]:
        p["fx"](fig, J, p)
    return fig


# ---- costume details ------------------------------------------------------------------------

def at(J):
    return (int(round(J["shoulder"][0])), int(round(J["shoulder"][1])),
            int(round(J["hip"][0])), int(round(J["hip"][1])))


def coat_front(shirt="W", edge="K", wings=("2", "3", "5", "4"), lining=None, buttons=None):
    """Collar, lapels, a wedge of shirt and the button edge of a long coat; `lining` shows where
    the front hangs open below the waist."""
    def detail(fig, J, p):
        sx, sy, hx, hy = at(J)
        hem = int(J["hem_y"])
        for j, cols in enumerate(((-1, 0, 1, 2, 3), (0, 1, 2), (1,), (1,))):      # shirt wedge
            for i in cols:
                fig.put(sx + i, sy + j, shirt)
        if buttons:
            for j in (1, 3):
                fig.put(sx + 1, sy + j, buttons)
        for j in range(0, 5):                                                     # lapel edges
            fig.put(sx - 2 + (j * 3) // 5, sy + j, edge)
            fig.put(sx + 4 - (j * 3) // 4, sy + j, edge)
        fig.put(sx - 3, sy - 1, wings[0]); fig.put(sx - 2, sy - 1, wings[1]); fig.put(sx - 3, sy - 2, wings[0])    # collar wings
        fig.put(sx + 4, sy - 1, wings[2]); fig.put(sx + 5, sy, wings[3]); fig.put(sx + 4, sy - 2, wings[3])
        for y in range(sy + 5, hem + 1):                                          # the button edge
            fig.put(sx + 1, y, edge)
        if lining:
            lit, shade = lining
            for y in range(hy, hem + 1):                                          # the flap swings open
                fig.put(sx + 2, y, shade)
                fig.put(sx + 3, y, lit)
                if y > hy + 3:
                    fig.put(sx + 4, y, lit)
            fig.put(hx - J["spec"].coat["flare"] + p["hem"], hem, lit)           # a flash at the back vent
    return detail


REST_MS = [1800, 140, 900, 700]
TALK_MS = [220, 150, 170, 260]
HANG = dict(far_arm=(-3, 2), near_arm=(2, 6))
POCKETS = dict(far_arm=(-2, -6), near_arm=(6, -4), hands=(False, False))


def rest_frames(base, fidget):
    b = pose(**base)
    return [b, dict(b, blink=True), dict(b, **fidget[0]), dict(b, **fidget[1])]


def talk_frames(base, lift=((48, 112), (60, 132), (55, 122), (66, 142))):
    """The adventure-game talk loop: an arm comes up across the chest, the mouth flaps, the head nods."""
    b = pose(**dict(base, hands=(base.get("hands", (True, True))[0], True)))
    return [
        dict(b, near_arm=lift[0], mouth=0),
        dict(b, near_arm=lift[1], mouth=2, head=(0, -1)),
        dict(b, near_arm=lift[2], mouth=1),
        dict(b, near_arm=lift[3], mouth=2, head=(1, 0)),
    ]


def register(cast, frames_for):
    """Add a cast module's figures and frames to the registry."""
    for name in cast:
        FRAMES[name] = (lambda n: lambda: frames_for(n))(name)
    CAST.update(cast)
