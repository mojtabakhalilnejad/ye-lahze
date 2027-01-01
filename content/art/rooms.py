"""Stages 2, 3, 4 and the new states of 6."""
from draw import art
from kit import *
from people import mustache, person, wave


def remote(w, h, happy):
    b = rect(2, 2, w - 4, h - 4, "#5B5650", r=24)
    b += rect(12, 16, w - 24, h - 40, GREY, r=10)
    for y in (52, 124):
        b += text(25, y + 7, "+", 24, INK) + text(w - 25, y + 6, "−", 24, INK)
    return b + face(w / 2, h - 13, .85, "grin" if happy else "sulk")


art("home-remote-remote-sulk")(lambda w, h: remote(w, h, False))
art("home-remote-remote-happy")(lambda w, h: remote(w, h, True))


def battery(w, h, plus_left):
    cy = h / 2
    body = rect(16, 8, w - 34, h - 16, ORANGE, r=7) + rect(16, 8, 44, h - 16, INK, r=7)
    body += rect(w - 18, cy - 9, 9, 18, GREY, r=2)
    body += text(38, cy + 8, "−", 24, CARD) + text(w - 40, cy + 9, "+", 26, INK)
    if not plus_left:
        return body
    # Turn the cell end for end, then keep the signs upright.
    body = rect(16, 8, w - 34, h - 16, ORANGE, r=7) + rect(w - 62, 8, 44, h - 16, INK, r=7)
    body += rect(7, cy - 9, 9, 18, GREY, r=2)
    return body + text(40, cy + 9, "+", 26, INK) + text(w - 40, cy + 8, "−", 24, CARD)


for pos in ("top", "bottom"):
    art(f"home-remote-battery-{pos}-wrong")(lambda w, h: battery(w, h, False))
    art(f"home-remote-battery-{pos}-right")(lambda w, h: battery(w, h, True))


def cat(cx, cy, s=1.0):
    b = ell(cx, cy + 12 * s, 26 * s, 17 * s, ORANGE)
    b += path(f"M{cx-22*s} {cy-14*s}l{3*s} {-16*s}l{12*s} {9*s}M{cx+22*s} {cy-14*s}l{-3*s} {-16*s}l{-12*s} {9*s}", ORANGE)
    b += circ(cx, cy - 6 * s, 19 * s, ORANGE) + face(cx, cy - 6 * s, s, "sleep")
    return b + path(f"M{cx+22*s} {cy+18*s}q{14*s} {2*s} {10*s} {-14*s}", stroke=ORANGE, sw=6 * s)


art("home-remote-cat-sleep")(lambda w, h: rect(4, h - 12, w - 8, 9, WOOD_D, r=3) + cat(w / 2, h * .55))


def tv(w, h, football):
    b = rect(2, 4, w - 4, h - 14, WOOD, r=14) + line(20, h - 10, 14, h - 2, sw=5) + line(w - 20, h - 10, w - 14, h - 2, sw=5)
    b += rect(10, 12, w - 20, h - 32, JADE if football else SKY, r=10, sw=3)
    if football:
        b += line(w / 2, 14, w / 2, h - 22, CARD, 2) + circ(w / 2, h / 2 - 4, 14, "none", CARD, 2)
        b += circ(w * .66, h * .4, 7, WHITE, sw=2) + wave(22, h - 34, w - 44, CARD, 3)
    else:
        b += circ(w / 2, h * .45, 20, CARD) + face(w / 2, h * .45, 1.0, "grin")
        b += path(f"M{w/2-18} {h*.3}l-4 -18l14 10M{w/2+18} {h*.3}l4 -18l-14 10", CARD)
    return b


art("home-dad-sleeping-tv-one")(lambda w, h: tv(w, h, True))
art("home-dad-sleeping-tv-two")(lambda w, h: tv(w, h, False))
art("home-dad-sleeping-knob-idle")(lambda w, h: circ(w / 2, h / 2, 21, CARD) + line(w / 2, h / 2, w / 2 + 12, h / 2 - 12, sw=4) +
                                   "".join(circ(w / 2 + dx, h / 2 + dy, 2, INK, None) for dx, dy in [(-25, 0), (25, 0), (0, -24)]))


@art("home-dad-sleeping-dad-asleep")
def _(w, h):
    b = ell(w * .36, h * .16, 46, 19, WHITE) + wave(w * .36 - 30, h * .16, 60)
    b += circ(w * .62, h * .34, 5, WHITE, sw=2) + circ(w * .68, h * .4, 3, WHITE, sw=2)
    b += rect(24, h - 64, w - 34, 56, BRICK, r=18)
    b += person(w * .6, h - 14, 86, TEAL, "sleep", extra=mustache(w * .6, h - 14 - 86 + 25, .8))
    return b + rect(18, h - 34, w - 24, 30, "#8C3426", r=10)


def radio(w, h, on):
    b = line(w - 20, 18, w - 6, 2, sw=3) + rect(3, 16, w - 6, h - 20, ORANGE if on else "#B7A488", r=10)
    b += circ(20, h / 2 + 8, 11, CARD) + rect(36, 24, w - 46, 24, CARD, r=4, sw=2) + wave(40, 36, w - 54)
    b += circ(46, h - 13, 4, INK, None) + circ(62, h - 13, 4, JADE if on else GREY_D, None)
    if on:
        b += path("M8 12q-6 -4 -4 -10M18 10q-2 -5 1 -9", stroke=BRICK, sw=2)
    return b


art("home-dad-sleeping-radio-off")(lambda w, h: radio(w, h, False))
art("home-dad-sleeping-radio-on")(lambda w, h: radio(w, h, True))


def roach(cx, cy, s=1.0):
    b = "".join(line(cx + d * 8 * s, cy + y * s, cx + d * 24 * s, cy + (y + 7) * s, INK, 3 * s) for d in (-1, 1) for y in (-4, 8, 20))
    b += path(f"M{cx-8*s} {cy-22*s}q-12 -14 -16 -4M{cx+8*s} {cy-22*s}q12 -14 16 -4", sw=2)
    b += ell(cx, cy + 4 * s, 15 * s, 27 * s, WOOD_D) + face(cx, cy - 10 * s, .75 * s, "happy")
    return b + path(f"M{cx-16*s} {cy+6*s}l{32*s} {10*s}l{-3*s} {12*s}l{-31*s} {-10*s}z", SKY, sw=2)


art("home-cockroach-roach-waiting")(lambda w, h: roach(w / 2, h / 2))


def drain(w, h, happy):
    cx, cy = w / 2, h - 22
    b = ell(cx, cy, 40, 17, GREY) + "".join(line(cx + d, cy - 9, cx + d, cy + 9, INK, 4) for d in (-18, -6, 6, 18))
    if happy:
        b += roach(cx, cy - 16, .7)
    return b


art("home-cockroach-drain-empty")(lambda w, h: drain(w, h, False))
art("home-cockroach-drain-happy")(lambda w, h: drain(w, h, True))


@art("home-cockroach-slipper-ready")
def _(w, h):
    b = shadow(w / 2, h - 5, w * .42) + ell(w / 2, h / 2 + 3, 34, 19, TURQ)
    return b + path(f"M{w*.44} {h*.26}q18 -2 20 16M{w*.44} {h*.8}q18 2 20 -16", stroke=INK, sw=6) + face(w * .28, h / 2 + 3, .65, "squint")


ENDS = {"h": ("w", "e"), "v": ("n", "s"), "wn": ("w", "n"), "ne": ("n", "e"), "es": ("e", "s"), "sw": ("s", "w")}


def tile(w, h, turn):
    b = rect(2, 2, w - 4, h - 4, "#DCE9E4", r=8)
    b += rect(9, 9, w - 18, h - 18, "none", r=5, stroke=GREY, sw=1.5)
    at = {"w": (2, h / 2), "e": (w - 2, h / 2), "n": (w / 2, 2), "s": (w / 2, h - 2)}
    a, c = (at[k] for k in ENDS[turn])
    d = f"M{a[0]} {a[1]}Q{w/2} {h/2} {c[0]} {c[1]}"
    return b + path(d, stroke=INK, sw=20) + path(d, stroke=TURQ, sw=14) + path(d, stroke=CARD, sw=2.5, extra='stroke-dasharray="6 8"')


for name, turns in [("a", ["h", "v"]), ("b", ["wn", "ne", "es", "sw"]), ("c", ["h", "v"]), ("d", ["wn", "ne", "es", "sw"])]:
    for t in turns:
        art(f"home-cockroach-tile-{name}-{t}")(lambda w, h, t=t: tile(w, h, t))


def sock(x, y, s=1.0):
    return group(path("M0 0h16v22l14 10q4 10 -8 10l-22 -12z", BRICK) + rect(0, 0, 16, 7, CARD, r=2, sw=2), f"translate({x} {y}) scale({s})")


@art("clip-sock")
def _(w, h):
    b = path(f"M0 24Q{w/2} 34 {w} 22", stroke=INK, sw=2.5) + sock(w / 2 - 12, 30)
    return b + rect(w / 2 - 10, 10, 9, 36, ORANGE, r=4) + rect(w / 2 + 1, 10, 9, 36, ORANGE, r=4) + circ(w / 2, 27, 5, GREY)


art("sock-floor")(lambda w, h: group(sock(0, 0, .8), f"translate({w*.75} 2) rotate(80)"))
