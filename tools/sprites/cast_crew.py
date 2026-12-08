"""The crew of Serenity: Mal, Zoe, Wash, Inara, Jayne, Kaylee, Simon, River and Shepherd Book."""
import math

from engine import *  # noqa: F401,F403

add_heads({
    # Brown hair pushed back, never quite tidy.
    "mal": dict(ax=5, rows=[
        "...hHHHHh..",
        "..hHHIHHHHh",
        ".hHHHHHIHHH",
        ".hHHsSSSHH.",
        ".hHsSSSSST.",
        ".hsSKKSKKT.",
        ".SsSSeSSeT.",
        ".SsSSSSSSTT",
        "..sSSSSSST.",
        "..ssSSmmST.",
        "...ssSSST..",
        "....ssS....",
    ]),
    # Long black curls, tied back off the face and down past the shoulders.
    "zoe": dict(ax=7, chin=10, rows=[
        "...K11111...",
        "..K1112111..",
        ".K111111211.",
        ".K111111111.",
        "K1211hHHH11.",
        "K111hHHHHHI.",
        "K111hHeHHeI.",
        "K121hHHHHHII",
        "K1111hHHHHI.",
        "K112.hHmmH..",
        ".111.hhHHI..",
        ".K1K...hH...",
    ]),
    # Sandy hair that stands up at the front.
    "wash": dict(ax=5, rows=[
        "...yYYYYy..",
        "..yYYYYYYYy",
        ".yYYYYYYYY.",
        ".yYYsSSSSY.",
        ".yYsSSSSST.",
        ".ysSyySyyT.",
        ".SsSSeSSeT.",
        ".SsSSSSSSTT",
        "..sSSSSSSTT",
        "...sSSmmS..",
        "...ssSSST..",
        "....ssS....",
    ]),
    # Dark curls pinned up and falling, a gold earring.
    "inara": dict(ax=7, chin=10, rows=[
        "....xXXXX...",
        "..xXXXXXXX..",
        ".xXXXXXXXXX.",
        ".xXXXXXXXXX.",
        "xXXXXsSSSXX.",
        "xXXXsSSSSST.",
        "xXXXsSeSSeT.",
        "xXXYsSSSSSTT",
        "xXXXxsSSSST.",
        "xXXX.sSmmS..",
        "xXXXx.sSST..",
        ".xXXx..sS...",
    ]),
    # The knitted hat: orange and yellow, a pompom, ear flaps with tassels. A goatee under it.
    "jayne": dict(ax=5, rows=[
        "....^Y^....",
        "...&***^...",
        "..&*Y*Y*^..",
        ".&*******^.",
        ".&YsSSSSS^.",
        ".&*sKKSKKT.",
        ".&*SSeSSeT.",
        ".&*SSSSSSTT",
        ".&.sSSSSST.",
        ".Y.saamma..",
        "...saaaaS..",
        "....ssS....",
    ]),
    # Light brown hair to the shoulder, a smudge of engine grease on the cheek.
    "kaylee": dict(ax=7, chin=10, rows=[
        "...hHHHHH...",
        "..hHHIHHHH..",
        ".hHHHHIHHHH.",
        ".hHHHHHHIHH.",
        "hHHHHsSSSHH.",
        "hHHHsSSSSST.",
        "hHIHsSeSSeT.",
        "hHHHsShSSSTT",
        "hHHHhsSSSST.",
        "hHIH.sSmmS..",
        ".HHH.ssSST..",
        ".hHh...sS...",
    ]),
    # Neat dark hair with a parting.
    "simon": dict(ax=5, rows=[
        "...xXXXXx..",
        "..xXXXXXXXx",
        ".xXXXXXXXX.",
        ".xXXsSSSSX.",
        ".xXsSSSSST.",
        ".xsSKKSKKT.",
        ".xsSSeSSeT.",
        "..sSSSSSSTT",
        "..sSSSSSST.",
        "...sSSmmS..",
        "...ssSSST..",
        "....ssS....",
    ]),
    # Long straight dark hair, hanging, some of it across her face.
    "river": dict(ax=7, chin=10, rows=[
        "...xXXXXX...",
        "..xXXXXXXX..",
        ".xXXXXXXXXX.",
        ".xXXXXXXXXX.",
        "xXXXXXsSSXX.",
        "xXXXXsSSSST.",
        "xXXXXsSeSeT.",
        "xXXXXsSSSSTT",
        "xXXXXXsSSST.",
        "xXXXX.sSmS..",
        "xXXXX.ssST..",
        "xXXXx...S...",
        "xXXx........",
        ".xX.........",
    ]),
    # White hair drawn tight and tied at the back.
    "book": dict(ax=5, rows=[
        "...45555...",
        "..4555555W.",
        ".45555555W.",
        ".455hHHHH5.",
        "445hHHHHHI.",
        "44hHKKHKKI.",
        ".4hHHeHHeI.",
        "..hHHHHHHII",
        "..hHHHHHHI.",
        "...hHHmmH..",
        "...hhHHHI..",
        "....hhH....",
    ]),
})


# ---- costume details ------------------------------------------------------------------------

def mal_detail(fig, J, p):
    """The brown coat, open over a dull red shirt; a gunbelt slung low, its buckle catching the light."""
    coat_front(shirt="L", edge="a", wings=("a", "f", "F", "F"), lining=("I", "H"))(fig, J, p)
    sx, sy, hx, hy = at(J)
    for x in range(sx + 1, sx + 5):                            # the belt, where the coat hangs open
        fig.put(x, hy, "a")
    fig.put(sx + 2, hy, "Y")
    fig.put(sx + 4, hy + 1, "a"); fig.put(sx + 4, hy + 2, "a"); fig.put(sx + 4, hy + 3, "K")    # the holster


def zoe_detail(fig, J, p):
    """A leather waistcoat over a dark red shirt, a cord at the throat, a gunbelt."""
    sx, sy, hx, hy = at(J)
    for y in range(sy, hy + 1):                                # the waistcoat's two fronts
        for x in range(W):
            if fig.get(x, y) in ("L", "m", "l") and (x <= sx - 1 or x >= sx + 3):
                fig.put(x, y, "f" if x >= sx + 3 else "a")
    fig.put(sx, sy, "H"); fig.put(sx + 1, sy, "H"); fig.put(sx + 2, sy, "I")    # throat
    fig.put(sx + 1, sy + 1, "a"); fig.put(sx + 1, sy + 2, "a")                  # the cord she wears
    for x in range(hx - 3, hx + 4):                            # the belt
        if fig.get(x, hy) != ".":
            fig.put(x, hy, "K")
    fig.put(hx + 1, hy, "Y")


def wash_detail(fig, J, p):
    """A loud shirt, open at the neck, all leaves and flowers, over a flight suit's khaki."""
    sx, sy, hx, hy = at(J)
    fig.put(sx, sy, "S"); fig.put(sx + 1, sy, "S"); fig.put(sx + 2, sy, "T")    # throat
    fig.put(sx + 1, sy + 1, "S")
    for y in range(sy + 2, hy + 1):                            # the button edge
        fig.put(sx + 1, y, "o")
    for k, (dx, dy) in enumerate(((-3, 2), (3, 3), (-1, 5), (4, 6), (-3, 7), (2, 9), (-2, 10), (4, 10), (0, 7))):
        if fig.get(sx + dx, sy + dy) in ("O", "o", "A"):       # the pattern
            fig.put(sx + dx, sy + dy, "w" if k % 2 else "R")
    for x in range(hx - 4, hx + 5):                            # the shirt hangs out over the trousers
        if fig.get(x, hy + 1) != ".":
            fig.put(x, hy + 1, "o" if x < hx + 3 else "O")


def inara_detail(fig, J, p):
    """Crimson silk to the floor, a gold sash, gold at the neck and the hem."""
    sx, sy, hx, hy = at(J)
    hem = int(J["hem_y"])
    fig.put(sx, sy, "S"); fig.put(sx + 1, sy, "S"); fig.put(sx + 2, sy, "T")    # a low neckline
    fig.put(sx, sy + 1, "S"); fig.put(sx + 1, sy + 1, "S"); fig.put(sx + 1, sy + 2, "Y")
    for x in range(W):                                         # the sash, and the hem's gold border
        if fig.get(x, hy - 1) in ("R", "r", "Q"):
            fig.put(x, hy - 1, "Y" if x > hx else "y")
        if fig.get(x, hem) in ("R", "r", "Q"):
            fig.put(x, hem, "Y" if x % 2 else "y")
    for y in range(hy, hy + 5):                                # the sash's end hangs down
        fig.put(hx + 2, y, "y")
    for y in range(hy + 2, hem, 3):                            # folds in the skirt
        fig.put(hx - 1, y, "r"); fig.put(hx - 1, y + 1, "r")


def jayne_detail(fig, J, p):
    """A tight t-shirt with short sleeves, dog tags, a knife on the belt."""
    sx, sy, hx, hy = at(J)
    fig.put(sx, sy, "S"); fig.put(sx + 1, sy, "S"); fig.put(sx + 2, sy, "T")    # the neck of the shirt
    fig.put(sx + 1, sy + 2, "4"); fig.put(sx + 1, sy + 3, "4")                  # dog tags
    for x in range(hx - 5, hx + 6):                            # the belt
        if fig.get(x, hy) != ".":
            fig.put(x, hy, "K")
    fig.put(hx + 1, hy, "4")
    fig.put(hx - 4, hy + 1, "K"); fig.put(hx - 4, hy + 2, "K"); fig.put(hx - 4, hy + 3, "4")    # the knife


def sleeves(side):
    """A t-shirt's short sleeves: the upper arm, shoulder to just above the elbow, in the shirt's cloth."""
    cloth = {"T": "J", "S": "G", "s": "g"} if side == "near" else {"T": "G", "S": "G", "s": "g"}

    def paint(fig, J, p):
        spec = J["spec"]
        sx = J["shoulder"][0] + (spec.sh if side == "far" else -spec.sh - 1)
        sy = J["shoulder"][1] + 1
        ex, ey = J[f"{side}_elbow"]
        for k in range(0, 9):
            t = k / 8 * 0.62
            cx, cy = sx + (ex - sx) * t, sy + (ey - sy) * t
            for dx in range(-3, 4):
                for dy in range(-3, 4):
                    x, y = int(round(cx)) + dx, int(round(cy)) + dy
                    if abs(dx) + abs(dy) <= 4 and fig.get(x, y) in cloth:
                        fig.put(x, y, cloth[fig.get(x, y)])
    return paint


def kaylee_detail(fig, J, p):
    """Coveralls with the top half undone over a pink flowered shirt, a patch on the leg."""
    sx, sy, hx, hy = at(J)
    for y in range(sy, sy + 5):                                # the shirt shows in the open front
        for x in range(sx - 1 + (y - sy) // 2, sx + 4 - (y - sy) // 2):
            fig.put(x, y, "Q")
    fig.put(sx, sy, "S"); fig.put(sx + 1, sy, "S"); fig.put(sx + 2, sy, "T")    # throat
    fig.put(sx + 1, sy + 2, "R"); fig.put(sx, sy + 3, "R")                      # its flowers
    for x in range(hx - 3, hx + 4):                            # the sleeves knotted round the waist
        if fig.get(x, hy) != ".":
            fig.put(x, hy, "6")
    fig.put(hx + 2, hy + 1, "6"); fig.put(hx + 3, hy + 1, "7")
    kx, ky = int(round(J["near_knee"][0])), int(round(J["near_knee"][1]))
    fig.put(kx, ky - 3, "Q"); fig.put(kx + 1, ky - 3, "Q"); fig.put(kx, ky - 2, "Q")    # the patch


def simon_detail(fig, J, p):
    """A waistcoat buttoned over a white shirt, the collar still done up."""
    sx, sy, hx, hy = at(J)
    for j, cols in enumerate(((-1, 0, 1, 2, 3), (0, 1, 2), (1,))):    # the shirt, in the V
        for i in cols:
            fig.put(sx + i, sy + j, "W" if i > 0 else "5")
    fig.put(sx - 2, sy - 1, "5"); fig.put(sx + 3, sy - 1, "W")       # collar
    for y in range(sy + 3, hy + 1, 2):                         # buttons
        fig.put(sx + 1, y, "4")
    for x in range(hx - 4, hx + 5):                            # the waistcoat's points
        if fig.get(x, hy + 1) in ("N", "n", "M") and abs(x - hx) > 1:
            fig.put(x, hy + 1, "1")


def river_detail(fig, J, p):
    """A loose dress with thin straps, nothing on her feet."""
    sx, sy, hx, hy = at(J)
    fig.put(sx, sy, "S"); fig.put(sx + 1, sy, "S"); fig.put(sx + 2, sy, "T")    # collarbones
    fig.put(sx - 1, sy, "S"); fig.put(sx + 3, sy, "T")
    fig.put(sx - 2, sy, "P"); fig.put(sx + 4, sy, "0")                          # the straps
    hem = int(J["hem_y"])
    for x in range(W):                                         # a darker band at the hem
        if fig.get(x, hem) in ("U", "P", "0") and x % 2 == 0:
            fig.put(x, hem, "P")


def book_detail(fig, J, p):
    """A shepherd's grey, buttoned to the neck, with the white of the collar."""
    sx, sy, hx, hy = at(J)
    fig.put(sx, sy - 1, "W"); fig.put(sx + 1, sy - 1, "W"); fig.put(sx + 2, sy - 1, "W")    # the collar
    fig.put(sx - 1, sy - 1, "2"); fig.put(sx + 3, sy - 1, "3")
    for y in range(sy + 1, hy + 1, 2):                         # buttons
        fig.put(sx + 1, y, "3")
    for y in range(hy + 1, hy + 4):                            # the jacket's skirt
        for x in range(hx - 5, hx + 6):
            fig.put(x, y, "3" if x == hx + 5 else ("K" if x == hx - 5 else "1"))


# ---- props ------------------------------------------------------------------------------------

def pistol(k=0):
    """A long-barrelled sidearm. k: 0 held level, 1 tipped up to look along, 2 the hammer back."""
    def prop(fig, h, angle, J, p):
        x, y = int(round(h[0])), int(round(h[1]))
        fig.put(x, y, "a"); fig.put(x - 1, y + 1, "a")         # the grip
        fig.put(x + 1, y - 1, "3"); fig.put(x + 1, y, "3"); fig.put(x + 2, y, "2")    # the cylinder
        for i in range(2, 7):                                  # the barrel
            fig.put(x + i, y - 1 - (i // 2 if k == 1 else 0), "4" if i % 2 else "3")
        fig.put(x, y - 1, "4" if k == 2 else "3")              # the hammer
        if k == 2:
            fig.put(x, y - 2, "4")
    return prop


def carbine(k=0):
    """Zoe's sawn-down lever-action, held across the body. k: the lever down (1), a round up (2)."""
    def prop(fig, h, angle, J, p):
        x, y = int(round(h[0])), int(round(h[1]))
        for i in range(-4, 0):                                 # the stock, back toward her
            fig.put(x + i, y + (1 if i < -2 else 0), "a")
        fig.put(x - 4, y, "f")
        for i in range(0, 12):                                 # receiver and barrel
            fig.put(x + i, y - 1, "4" if i in (1, 5, 11) else "3")
        for i in range(0, 5):
            fig.put(x + i, y, "2")
        if k == 1:                                             # the lever swings down
            fig.put(x + 1, y + 1, "3"); fig.put(x + 1, y + 2, "3"); fig.put(x, y + 2, "3")
        else:
            fig.put(x, y + 1, "3"); fig.put(x + 1, y + 1, "3")
        if k == 2:
            fig.put(x + 2, y - 2, "Y")                          # brass, thrown clear
            fig.put(x + 3, y - 3, "Y")
    return prop


def dino(kind, bob=0, roar=False):
    """A plastic dinosaur in the hand. kind "rex" faces left (it is in the far hand), "steg" faces
    right. `bob` lifts it a pixel or two; `roar` opens the rex's mouth or rears the stegosaurus."""
    def prop(fig, h, angle, J, p):
        x, y = int(round(h[0])), int(round(h[1])) - 2 - bob
        if kind == "rex":
            for dx, dy, c in ((0, 0, "R"), (1, 0, "R"), (0, -1, "R"), (1, -1, "o"), (-1, -2, "R"), (0, -2, "R"),
                              (-2, -2, "R"), (2, 0, "o"), (3, 1, "o"), (0, 1, "o"), (1, 1, "o")):
                fig.put(x + dx, y + dy, c)
            fig.put(x - 1, y - 3, "R"); fig.put(x - 1, y - 2, "K")         # the head and its eye
            if roar:
                fig.put(x - 2, y - 1, "R")                                 # the jaw drops
                fig.put(x - 2, y - 3, "R")
        else:
            for dx, dy, c in ((-2, 0, "w"), (-1, 0, "w"), (0, 0, "w"), (1, 0, "w"), (2, 0, "w"), (3, 0, "w"),
                              (-1, 1, "w"), (2, 1, "w"), (-3, 1, "w"), (4, -1 if roar else 0, "w")):
                fig.put(x + dx, y + dy, c)
            for dx in (-1, 1, 3):                                          # the plates along its back
                fig.put(x + dx, y - 1, "Y")
            fig.put(x + 4, y - (1 if roar else 0), "K")
    return prop


def teapot(tilt=0):
    """A small iron teapot held by its handle, the spout away from her. tilt 1 and 2 tip it."""
    def prop(fig, h, angle, J, p):
        x, y = int(round(h[0])), int(round(h[1]))
        for dx, dy, c in ((0, -1, "2"), (0, 0, "2"),                                    # the handle
                          (1, -2, "2"), (2, -2, "3"), (3, -2, "3"),
                          (1, -1, "2"), (2, -1, "3"), (3, -1, "3"),
                          (1, 0, "2"), (2, 0, "2"), (3, 0, "3"),
                          (1, 1, "2"), (2, 1, "2"), (3, 1, "2"),
                          (2, -3, "Y")):                                                # the lid's knob
            fig.put(x + dx, y + dy, c)
        tip = ((5, -2), (5, -1), (5, 1))[tilt]
        fig.put(x + 4, y + (-1 if tilt < 2 else 0), "3"); fig.put(x + tip[0], y + tip[1], "3")    # the spout
        J["spout"] = (x + tip[0], y + tip[1])
    return prop


def cup(steam=0):
    """A tea bowl on the far palm, and the tea going into it."""
    def prop(fig, h, angle, J, p):
        x, y = int(round(h[0])), int(round(h[1])) - 2
        fig.put(x - 1, y, "5"); fig.put(x, y, "W"); fig.put(x + 1, y, "5")
        fig.put(x, y + 1, "4")
        J["cup"] = (x, y)
        for k in range(steam):
            fig.put(x + (k % 2), y - 2 - k, "4")
    return prop


def pour(fig, J, p):
    """The tea itself: a thread from the spout to the bowl."""
    if "spout" in J and "cup" in J:
        (sx, sy), (cx, cy) = J["spout"], J["cup"]
        for y in range(sy + 1, cy):
            fig.put(sx + (1 if y > (sy + cy) // 2 and sx < cx else 0), y, "y")


def vera(rag=0, glint=False):
    """A very large rifle with a scope, held across both hands. `rag` is where along the barrel
    the cloth is (0 none)."""
    def prop(fig, h, angle, J, p):
        x, y = int(round(h[0])), int(round(h[1]))
        for i in range(-6, -1):                                # the stock
            fig.put(x + i, y + (1 if i < -3 else 0), "a")
            fig.put(x + i, y + (2 if i < -3 else 1), "a" if i < -2 else ".")
        for i in range(-2, 14):                                # body and barrel
            fig.put(x + i, y - 1, "3" if i < 8 else "4")
            if i < 7:
                fig.put(x + i, y, "2")
        for i in range(0, 5):                                  # the scope
            fig.put(x + i, y - 3, "4" if i in (0, 4) else "2")
        fig.put(x + 1, y - 2, "2"); fig.put(x + 3, y - 2, "2")
        fig.put(x + 3, y + 1, "2"); fig.put(x + 3, y + 2, "2"); fig.put(x + 4, y + 2, "2")    # the magazine
        if rag:
            rx = x + 5 + rag * 2
            fig.put(rx, y - 2, "J"); fig.put(rx + 1, y - 2, "J"); fig.put(rx, y - 1, "J"); fig.put(rx + 1, y, "G")
        if glint:
            fig.put(x + 13, y - 2, "J"); fig.put(x + 12, y - 1, "J")
    return prop


def wrench(turn=0):
    """A long spanner on a stubborn nut: `turn` is how far round it has gone (0, 1, 2)."""
    def prop(fig, h, angle, J, p):
        x, y = int(round(h[0])), int(round(h[1]))
        d = ((1, -1), (1, 0), (1, 1))[turn]
        for k in range(0, 5):
            fig.put(x + d[0] * k, y - 1 + d[1] * k, "5" if k % 2 else "4")
        ex, ey = x + d[0] * 5, y - 1 + d[1] * 5
        fig.put(ex, ey, "5"); fig.put(ex + 1, ey - 1, "5"); fig.put(ex + 1, ey + 1, "5")     # the jaws
        J["nut"] = (ex + 1, ey)
    return prop


def sparks(k):
    """What the nut gives back."""
    def fx(fig, J, p):
        if "nut" not in J or not k:
            return
        x, y = J["nut"]
        for i, (dx, dy) in enumerate(((2, -1), (3, 1), (2, -3), (4, -2), (3, 3))):
            if i < k * 2 + 1:
                fig.put(x + dx, y + dy, "Y" if i % 2 else "5")
    return fx


def syringe(k=0):
    """A hypodermic held upright: k 1 the plunger eased, 2 a bead at the needle's tip."""
    def prop(fig, h, angle, J, p):
        x, y = int(round(h[0])), int(round(h[1]))
        fig.put(x - 1, y - 1, "4"); fig.put(x + 1, y - 1, "4")   # the finger rests
        fig.put(x, y + (0 if k else 1), "4")                     # the plunger
        for j in range(1, 5):                                    # the barrel, part full
            fig.put(x, y - j, "B" if j > (1 if k else 2) else "5")
        fig.put(x, y - 5, "5"); fig.put(x, y - 6, "4")           # the needle
        if k == 2:
            fig.put(x, y - 7, "B"); fig.put(x + 1, y - 8, "B")
    return prop


def bible(page=0):
    """A worn black book open on the far hand: `page` 1 and 2 lift a leaf over."""
    def prop(fig, h, angle, J, p):
        x, y = int(round(h[0])), int(round(h[1])) - 1
        for i in range(-3, 4):                                 # the cover, and the pages on it
            fig.put(x + i, y, "K")
            if i not in (-3, 3):
                fig.put(x + i, y - 1, "5" if i < 0 else "W")
        fig.put(x, y - 1, "4")                                 # the gutter
        fig.put(x - 3, y - 1, "K"); fig.put(x + 3, y - 1, "K")
        fig.put(x + 1, y + 1, "L")                             # the ribbon
        if page == 1:
            fig.put(x + 1, y - 2, "W"); fig.put(x + 2, y - 3, "W")
        elif page == 2:
            fig.put(x, y - 2, "W"); fig.put(x, y - 3, "W")
    return prop


# ---- the crew ---------------------------------------------------------------------------------

CREW = {
    "mal": Spec("mal", shin=9, torso=14, top=MAROON, legs=SAND, coat=dict(len=11, flare=6, pal=DUSTER),
                detail=mal_detail, shoe=("K", "a")),
    "zoe": Spec("zoe", shin=9, torso=13, sh=4, waist=3, arm_w=(2, 2), top=MAROON, legs=LEATHER, skin=BROWN,
                detail=zoe_detail, eye="K", eye_blink="h", mouth=("h", "K"), shoe=("K", "a")),
    "wash": Spec("wash", torso=13, top=TAN, legs=KHAKI, detail=wash_detail, belly=1, shoe=("K", "2")),
    "inara": Spec("inara", torso=12, sh=3, waist=3, arm_w=(2, 2), top=RED, legs=RED,
                  coat=dict(len=30, flare=5, pal=RED), detail=inara_detail, mouth=("R", "r"), shoe=("r", "Q")),
    "jayne": Spec("jayne", shin=9, torso=14, sh=6, waist=5, upper=6, lower=6, arm_w=(4, 3), top=KHAKI,
                  sleeve=SKIN, legs=LEATHER, detail=jayne_detail, mouth=("a", "K"), shoe=("K", "a")),
    "kaylee": Spec("kaylee", torso=12, sh=3, waist=3, arm_w=(2, 2), top=OLIVE, legs=OLIVE,
                   detail=kaylee_detail, mouth=("Q", "K"), shoe=("K", "6")),
    "simon": Spec("simon", shin=9, torso=13, sh=4, top=NAVY, sleeve=WHITE, legs=DARK, detail=simon_detail,
                  shoe=("K", "3")),
    "river": Spec("river", thigh=7, shin=8, torso=11, sh=3, waist=3, upper=5, lower=5, arm_w=(2, 2),
                  leg_w=(2, 2), top=LILAC, sleeve=SKIN, legs=SKIN, coat=dict(len=8, flare=5, pal=LILAC),
                  detail=river_detail, mouth=("s", "K"), shoe=("s", "S")),
    "book": Spec("book", shin=9, torso=14, top=BLACK, legs=DARK, skin=BROWN, detail=book_detail,
                 eye="K", eye_blink="h", mouth=("h", "K"), shoe=("K", "3")),
}

THUMBS = dict(far_arm=(6, -40), near_arm=(14, 60), hands=(True, True))       # thumbs in the gunbelt
FOLDED = dict(far_arm=(18, -86), near_arm=(26, 92), hands=(False, False))
CLASPED = dict(far_arm=(14, -30), near_arm=(18, 48))                         # hands met in front


def frames_for(name):
    if name == "mal":
        rest = rest_frames(THUMBS, [dict(head=(1, 0)), dict(hem=1, head=(0, -1))])
        talk = talk_frames(dict(far_arm=(6, -40)))
        work = [   # the pistol out, looked along, the hammer thumbed back, and down again
            (260, pose(far_arm=(6, -40), near_arm=(40, 92), near_prop=pistol(0))),
            (180, pose(far_arm=(6, -40), near_arm=(44, 110), near_prop=pistol(1), head=(0, 1))),
            (420, pose(far_arm=(6, -40), near_arm=(46, 116), near_prop=pistol(1), head=(0, 1), blink=True)),
            (160, pose(far_arm=(6, -40), near_arm=(44, 104), near_prop=pistol(2), head=(0, 1))),
            (160, pose(far_arm=(6, -40), near_arm=(40, 92), near_prop=pistol(2))),
            (340, pose(far_arm=(6, -40), near_arm=(36, 84), near_prop=pistol(0), head=(1, 0), hem=1)),
        ]
    elif name == "zoe":
        rest = rest_frames(FOLDED, [dict(head=(1, 0)), dict(head=(0, -1))])
        talk = talk_frames(dict(far_arm=(-3, 2)))
        hold = dict(far_arm=(30, 84))
        work = [   # the lever worked once, a case thrown clear, the sights brought up
            (300, pose(**hold, near_arm=(24, 96), near_prop=carbine(0))),
            (120, pose(**hold, near_arm=(18, 84), near_prop=carbine(1), head=(0, 1))),
            (120, pose(**hold, near_arm=(24, 96), near_prop=carbine(2), head=(0, 1))),
            (300, pose(**hold, near_arm=(28, 104), near_prop=carbine(0))),
            (120, pose(**hold, near_arm=(18, 84), near_prop=carbine(1), head=(0, 1))),
            (460, pose(**hold, near_arm=(28, 104), near_prop=carbine(0), head=(1, 0), blink=True)),
        ]
    elif name == "wash":
        rest = rest_frames(HANG, [dict(head=(1, 0)), dict(head=(0, 1), near_arm=(6, 12))])
        talk = talk_frames(HANG)
        work = [   # the stegosaurus and the tyrannosaur: a conversation, and then a sudden but inevitable betrayal
            (260, pose(near_arm=(30, 100), far_arm=(34, 96), near_prop=dino("steg"), far_prop=dino("rex"))),
            (180, pose(near_arm=(30, 100), far_arm=(34, 96), near_prop=dino("steg", 1), far_prop=dino("rex"), mouth=1)),
            (260, pose(near_arm=(30, 100), far_arm=(34, 96), near_prop=dino("steg"), far_prop=dino("rex", 1, True), head=(1, 0))),
            (180, pose(near_arm=(30, 100), far_arm=(34, 96), near_prop=dino("steg", 1), far_prop=dino("rex"), mouth=1)),
            (140, pose(near_arm=(34, 106), far_arm=(28, 88), near_prop=dino("steg", 0, True), far_prop=dino("rex", 2, True), mouth=2)),
            (140, pose(near_arm=(36, 110), far_arm=(24, 84), near_prop=dino("steg", 1, True), far_prop=dino("rex", 1, True), mouth=2, head=(0, -1))),
            (320, pose(near_arm=(30, 100), far_arm=(34, 96), near_prop=dino("steg"), far_prop=dino("rex"), blink=True)),
        ]
    elif name == "inara":
        rest = rest_frames(CLASPED, [dict(head=(1, 0)), dict(head=(0, 1))])
        talk = talk_frames(dict(far_arm=(14, -30)))
        serve = dict(far_arm=(30, 80))
        work = [   # the pot lifted, tipped, the bowl filled, and the steam left to rise
            (300, pose(**serve, near_arm=(56, 124), near_prop=teapot(0), far_prop=cup(0))),
            (200, pose(**serve, near_arm=(60, 136), near_prop=teapot(1), far_prop=cup(0), head=(0, 1))),
            (240, pose(**serve, near_arm=(62, 142), near_prop=teapot(2), far_prop=cup(0), head=(0, 1), fx=pour)),
            (240, pose(**serve, near_arm=(62, 142), near_prop=teapot(2), far_prop=cup(1), head=(0, 1), fx=pour)),
            (200, pose(**serve, near_arm=(60, 136), near_prop=teapot(1), far_prop=cup(2), head=(0, 1))),
            (480, pose(**serve, near_arm=(56, 124), near_prop=teapot(0), far_prop=cup(3), blink=True)),
        ]
    elif name == "jayne":
        big = dict(far_arm=(-5, 4), near_arm=(5, 12))
        rest = rest_frames(big, [dict(head=(1, 0)), dict(head=(0, 1), mouth=1)])
        talk = talk_frames(big)
        hold = dict(near_arm=(16, 84))
        work = [   # Vera across his hands, and a cloth run the length of her
            (240, pose(**hold, far_arm=(30, 80), near_prop=vera(1), head=(0, 1))),
            (160, pose(**hold, far_arm=(40, 84), near_prop=vera(2), head=(0, 1))),
            (160, pose(**hold, far_arm=(50, 88), near_prop=vera(3), head=(0, 1))),
            (160, pose(**hold, far_arm=(40, 84), near_prop=vera(2), head=(0, 1))),
            (240, pose(**hold, far_arm=(30, 80), near_prop=vera(1), head=(0, 1))),
            (480, pose(**hold, far_arm=(30, 80), near_prop=vera(0, True), head=(1, 0), mouth=1)),
        ]
        rest, talk = [dict(f, mid=sleeves("far"), fx=sleeves("near")) for f in rest], [dict(f, mid=sleeves("far"), fx=sleeves("near")) for f in talk]
        work = [(ms, dict(f, mid=sleeves("far"), fx=sleeves("near"))) for ms, f in work]
    elif name == "kaylee":
        base = dict(far_arm=(-4, -2), near_arm=(4, 8))
        rest = rest_frames(base, [dict(head=(1, 0), mouth=1), dict(near_arm=(8, 14), head=(0, 1))])
        talk = talk_frames(dict(far_arm=(-4, -2)))
        brace = dict(far_arm=(40, 70))
        work = [   # leaning into a spanner until the nut gives, then a grin for the engine
            (200, pose(**brace, near_arm=(30, 96), near_prop=wrench(0), head=(0, 1))),
            (140, pose(**brace, near_arm=(34, 100), near_prop=wrench(1), head=(0, 1), lean=3)),
            (200, pose(**brace, near_arm=(40, 104), near_prop=wrench(2), head=(0, 1), lean=5, fx=sparks(1))),
            (140, pose(**brace, near_arm=(34, 100), near_prop=wrench(1), head=(0, 1), lean=3, fx=sparks(2))),
            (200, pose(**brace, near_arm=(30, 96), near_prop=wrench(0), head=(0, 1))),
            (420, pose(**brace, near_arm=(30, 96), near_prop=wrench(0), head=(1, 0), mouth=1, blink=True)),
        ]
    elif name == "simon":
        rest = rest_frames(CLASPED, [dict(head=(1, 0)), dict(head=(0, -1))])
        talk = talk_frames(dict(far_arm=(14, -30)))
        work = [   # the syringe held to the light, tapped, a bead pushed to the needle's tip
            (320, pose(far_arm=(50, 140), near_arm=(18, 48), far_prop=syringe(0))),
            (120, pose(far_arm=(50, 140), near_arm=(66, 98), far_prop=syringe(0), head=(1, 0))),
            (120, pose(far_arm=(52, 146), near_arm=(60, 90), far_prop=syringe(0), head=(1, 0))),
            (120, pose(far_arm=(50, 140), near_arm=(66, 98), far_prop=syringe(1), head=(1, 0))),
            (300, pose(far_arm=(50, 140), near_arm=(18, 48), far_prop=syringe(2), head=(1, 0))),
            (420, pose(far_arm=(46, 132), near_arm=(18, 48), far_prop=syringe(1), blink=True)),
        ]
    elif name == "river":
        still = dict(far_arm=(-2, 2), near_arm=(2, 4))
        rest = rest_frames(still, [dict(head=(1, 1)), dict(head=(0, -1), hem=1)])
        talk = talk_frames(still, lift=((40, 80), (58, 110), (52, 100), (64, 124)))
        work = [   # a slow turn on bare feet, arms out, the dress following a beat behind
            (320, pose(far_arm=(40, 60), near_arm=(-30, -50), head=(0, 1))),
            (220, pose(far_arm=(70, 100), near_arm=(-60, -90), head=(1, 0), dy=-1, hem=1,
                       near_leg=(-8, 6), far_leg=(8, 0))),
            (220, pose(far_arm=(110, 150), near_arm=(-90, -130), head=(1, -1), dy=-1, hem=2,
                       near_leg=(-14, 30), far_leg=(4, 0), lean=3)),
            (320, pose(far_arm=(130, 170), near_arm=(-100, -150), head=(1, -1), hem=1,
                       near_leg=(-10, 40), far_leg=(2, 0), lean=4, blink=True)),
            (220, pose(far_arm=(90, 120), near_arm=(-70, -100), head=(1, 0), dy=-1, hem=-1,
                       near_leg=(-6, 10), far_leg=(6, 0))),
            (260, pose(far_arm=(50, 70), near_arm=(-40, -60), head=(0, 1), hem=-1)),
        ]
    else:   # Shepherd Book
        rest = rest_frames(CLASPED, [dict(head=(1, 0)), dict(head=(0, 1))])
        talk = talk_frames(dict(far_arm=(14, -30)))
        read = dict(far_arm=(26, 96), head=(0, 1))
        work = [   # reading; a finger down the page, a leaf turned, and a look up to think on it
            (520, pose(**read, near_arm=(30, 110), far_prop=bible(0))),
            (300, pose(**read, near_arm=(34, 118), far_prop=bible(0))),
            (160, pose(**read, near_arm=(38, 126), far_prop=bible(1))),
            (160, pose(**read, near_arm=(34, 118), far_prop=bible(2))),
            (420, pose(**read, near_arm=(30, 110), far_prop=bible(0), blink=True)),
            (520, pose(**dict(read, head=(1, 0)), near_arm=(30, 110), far_prop=bible(0))),
        ]
    return dict(rest=list(zip(REST_MS, rest)), blocked=list(zip(TALK_MS, talk)), working=work)


register(CREW, frames_for)
