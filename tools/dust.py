"""The layout's one rule against neon: no colour may be more saturated than DUST.

Chroma here is OKLCH's C (0 is grey; the old pastel cyan was about 0.07, a pure sRGB red is 0.26).
The theme builder holds every ink under it, and the sprite and art generators pass every pixel
through dust(), which keeps a colour's hue and lightness and only takes saturation off. So a
character's red coat stays a red, just a dusty one.
"""
import math

DUST = 0.065          # the ceiling for anything drawn or inked
DUST_RED = 0.09       # `blocked` only: an alarm has to read as red
DUST_TERM = 0.13      # the terminal's ANSI hues: rich, where the work is read (kept dark, so not neon)
                      # (Claude Code on its ANSI theme draws with these)


def _lin(v):
    v /= 255
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def _gam(v):
    v = v * 12.92 if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055
    return max(0, min(255, round(v * 255)))


def _rgb(c):
    if isinstance(c, str):
        return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(c[:3])


def oklch(c):
    """(L, C, h) of an (r, g, b) tuple or a #rrggbb string."""
    r, g, b = (_lin(v) for v in _rgb(c))
    l = (0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b) ** (1 / 3)
    m = (0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b) ** (1 / 3)
    s = (0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b) ** (1 / 3)
    L = 0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s
    a = 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s
    bb = 0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def from_oklch(L, C, h):
    """An (r, g, b) tuple, clipped into sRGB."""
    a, b = C * math.cos(math.radians(h)), C * math.sin(math.radians(h))
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076127010 * s
    return _gam(r), _gam(g), _gam(bl)


def hexed(rgb):
    return "#%02x%02x%02x" % tuple(rgb)


def dust(rgb, ceiling=DUST):
    """The colour with its saturation capped at `ceiling`; hue and lightness kept."""
    L, C, h = oklch(rgb)
    if C <= ceiling:
        return _rgb(rgb)
    return from_oklch(L, ceiling, h)
