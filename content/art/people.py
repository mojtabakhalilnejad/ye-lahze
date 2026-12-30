"""Shared figures."""
from kit import *

HAIR = "#4A3226"


def person(cx, foot, h, shirt, mood="happy", hair=HAIR, legs=INK, arms="down", extra=""):
    """A grown-up or child `h` tall with feet on `foot`."""
    r = h * .17
    hy = foot - h + r
    leg = foot - h * .28
    sw = max(3, h * .07)
    b = line(cx - r * .45, leg, cx - r * .5, foot, legs, sw) + line(cx + r * .45, leg, cx + r * .5, foot, legs, sw)
    top = hy + r * .9
    b += path(f"M{cx-r*.95} {leg+3}L{cx-r*.7} {top+4}Q{cx} {top-4} {cx+r*.7} {top+4}L{cx+r*.95} {leg+3}z", shirt)
    ay = top + 8
    if arms == "down":
        b += line(cx - r * .75, ay, cx - r * 1.15, leg, INK, sw * .65) + line(cx + r * .75, ay, cx + r * 1.15, leg, INK, sw * .65)
    elif arms == "open":
        b += line(cx - r * .75, ay, cx - r * 1.6, ay - 4, INK, sw * .65) + line(cx + r * .75, ay, cx + r * 1.6, ay - 4, INK, sw * .65)
    elif arms in ("right", "left"):
        d = 1 if arms == "right" else -1
        for k in (0, 9):
            b += line(cx + d * r * .6, ay + k, cx + d * r * 1.8, ay + k - 3, INK, sw * .65)
    b += circ(cx, hy, r, SKIN)
    b += path(f"M{cx-r} {hy-r*.15}Q{cx-r*.8} {hy-r*1.35} {cx+r*.1} {hy-r*1.12}Q{cx+r*1.05} {hy-r} {cx+r} {hy-r*.1}Q{cx+r*.3} {hy-r*.8} {cx-r} {hy-r*.15}z", hair)
    return b + face(cx, hy + r * .15, r / 17, mood) + extra


def mustache(cx, y, s=1.0):
    return path(f"M{cx-9*s} {y}q{5*s} {-5*s} {9*s} 0q{4*s} {-5*s} {9*s} 0", sw=3.2 * s)


def glasses(cx, y, s=1.0):
    return (circ(cx - 6 * s, y, 4.6 * s, "none", INK, 1.8) + circ(cx + 6 * s, y, 4.6 * s, "none", INK, 1.8) +
            line(cx - 1.5 * s, y, cx + 1.5 * s, y, sw=1.8))


def wave(x, y, w, colour=BRICK, sw=2.5):
    """The one sound shape shared by the match, the radio and the dream."""
    s = w / 4
    return path(f"M{x} {y}q{s/2} {-s} {s} 0t{s} 0q{s/2} {-s*1.8} {s} 0t{s} 0", stroke=colour, sw=sw)
