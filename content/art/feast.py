"""Stages 19, 20, 22 and 23, and the new candle props of 24."""
from draw import art
from kit import *
from party import candle
from people import mustache, person

T = "party-tea-"
art(T + "bowl-empty")(lambda w, h: shadow(w / 2, h - 5, 36) + path(f"M10 34q4 48 38 48t38 -48z", CARD) + ell(w / 2, 34, 38, 11, GREY) + path("M20 52q28 14 56 0", stroke=TURQ, sw=4) + face(w / 2, 66, .7, "sulk"))


def glass(w, h, sweet):
    cx = w / 2
    b = ell(cx, h - 10, 36, 9, CARD)
    b += path(f"M{cx-22} 20q10 26 2 44q-6 24 6 40h28q12 -16 6 -40q-8 -18 2 -44z", "#FFFFFF")
    b += path(f"M{cx-18} 40q4 14 -2 28q-4 20 6 32h28q10 -12 6 -32q-6 -14 -2 -28z", BRICK, sw=1.5)
    b += path(f"M{cx-8} 14q-6 -6 0 -12M{cx+8} 14q-6 -6 0 -12", stroke=GREY_D, sw=2)
    return b + face(cx, 70, .9, "grin" if sweet else "sulk")


art(T + "glass-bitter")(lambda w, h: glass(w, h, False))
art(T + "glass-sweet")(lambda w, h: glass(w, h, True))


def saucer(w, h, over):
    cx = w / 2
    b = shadow(cx, h - 8, 46)
    if over:
        b += path(f"M8 {h-18}q8 -34 {cx-8} -36q{cx-16} 4 {cx} 30q-30 16 {-w+24} 6z", CARD) + ell(cx + 2, h * .34, 17, 5, "none", TURQ, 2)
        b += "".join(rect(x, y, 5, 5, WHITE, r=1, sw=1.2) for x, y in [(8, h - 9), (20, h - 7), (w - 16, h - 11), (w - 28, h - 7)])
    else:
        b += ell(cx, h / 2 + 4, 48, 20, CARD) + ell(cx, h / 2 + 4, 28, 10, "none", TURQ, 2)
    return b


art(T + "saucer-over")(lambda w, h: saucer(w, h, True))
art(T + "saucer-lifted")(lambda w, h: saucer(w, h, False))
art(T + "cube-shown")(lambda w, h: rect(14, 10, 36, 36, WHITE, r=5) + face(w / 2, h / 2 + 1, .75, "peek"))

S = "party-shoes-"
SHOES = {"stripe": TEAL, "dots": BRICK, "bow": PINK, "lace": JADE, "boot": WOOD_D, "odd": INK}


def shoe(kind, x, y, s=1.0):
    c = SHOES[kind]
    if kind == "boot":
        b = path("M6 2h20v22q20 2 24 10v8H6z", c)
    elif kind == "stripe":
        b = ell(28, 30, 26, 11, c) + path("M16 22q12 -8 24 0", stroke=INK, sw=5) + "".join(line(a, 24, a - 6, 37, CARD, 3) for a in (20, 32, 44))
    else:
        b = path("M4 22q4 -10 18 -6q6 10 30 14v10H4z", c)
        if kind == "dots":
            b += "".join(circ(a, z, 3, CARD, None) for a, z in [(12, 28), (26, 33), (40, 34), (16, 36)])
        if kind == "bow":
            b += path("M24 18l-12 -9v16zM24 18l12 -9v16z", YELLOW, sw=1.8) + circ(24, 18, 3, ORANGE, sw=1.5)
        if kind == "lace":
            b += path("M18 20l14 8M22 16l14 9M28 18l-8 10", stroke=CARD, sw=2.5) + rect(4, 36, 48, 7, CARD, r=3, sw=1.8)
        if kind == "odd":
            b += rect(20, 20, 13, 11, "none", r=2, stroke=YELLOW, sw=3) + line(26, 20, 26, 31, YELLOW, 2)
    return group(b, f"translate({x} {y}) scale({s})")


for name in [f"{k}-{h}" for k in ("stripe", "dots", "bow", "lace", "boot") for h in "ab"] + ["odd-a"]:
    kind = name.split("-")[0]
    art(f"{S}{name}-shoe")(lambda w, h, k=kind: shadow(w / 2, h - 6, 26) + shoe(k, 4, 6))
    if kind != "odd":
        art(f"{S}{name}-paired")(lambda w, h, k=kind: rect(2, 2, w - 4, h - 4, CARD, r=10, stroke=JADE, sw=3) + shoe(k, 2, 0, .75) + shoe(k, 20, 20, .75))


@art(S + "curtain-feet")
def _(w, h):
    b = line(2, 6, w - 2, 6, WOOD_D, 5)
    b += path(f"M8 8h{w-16}l-4 {h-26}q-10 8 -20 0q-10 8 -20 0q-10 8 -20 0q-10 8 -20 0z", BRICK)
    b += "".join(line(x, 14, x - 3, h - 24, "#8C3426", 4) for x in (28, 48, 68))
    return b + line(w * .62, h - 20, w * .62, h - 8, TEAL, 8) + shoe("odd", w * .5, h - 36, .7)


F = "party-photo-frame-"


def frame(w, h):
    b = rect(5, 5, w - 10, h - 10, "none", r=6, stroke=INK, sw=13) + rect(5, 5, w - 10, h - 10, "none", r=6, stroke=WOOD, sw=8)
    return b + "".join(circ(x, y, 7, YELLOW) for x in (8, w - 8) for y in (8, h - 8))


for n in ("small", "medium", "tall", "wide"):
    art(F + "frame-" + n)(frame)


def clock(w, h):
    r = min(w, h) / 2 - 4
    cx, cy = w / 2, h / 2
    return circ(cx, cy, r, CARD) + circ(cx, cy, r - 5, "none", TURQ, 2.5) + line(cx, cy, cx, cy - r + 9, sw=3) + line(cx, cy, cx + r - 11, cy, sw=3)


art(F + "clock-wall")(lambda w, h: circ(w / 2, 4, 3, INK, None) + clock(w, h))
art(F + "clock-table")(clock)
art(F + "shelf-wood")(lambda w, h: rect(3, h - 30, w - 6, 10, WOOD, r=3) + line(14, h - 20, 12, h - 2, WOOD_D, 6) + line(w - 14, h - 20, w - 12, h - 2, WOOD_D, 6))
art(F + "mum-here")(lambda w, h: person(w / 2, h - 3, 82, PINK, "happy", hair="#2E2A26"))
art(F + "uncle-here")(lambda w, h: person(w / 2, h - 3, 90, JADE, "grin", extra=mustache(w / 2, h - 90 + 21, .6)))
art(F + "aunt-here")(lambda w, h: person(w / 2, h - 3, 92, ORANGE, "happy", arms="open"))
art(F + "grandpa-here")(lambda w, h: person(w / 2, h - 3, 100, GREY_D, "happy", hair=GREY, extra=mustache(w / 2, h - 100 + 23, .7)) + path(f"M{w-6} {h-4}V{h-52}q0 -8 -9 -5", sw=4))
art(F + "tea-away")(lambda w, h: ell(w / 2, h - 14, 36, 11, GREY) + "".join(path(f"M{x-7} 18h14l-2 22h-10z", BRICK, sw=2) for x in (22, 39, 56)))

O = "party-sofreh-"


def fish(cx, cy, vertical):
    b = ell(0, 0, 36, 22, CARD) + ell(-3, 0, 22, 10, TEAL) + path("M19 0l12 -9v18z", TEAL) + circ(-17, -2, 2.2, CARD, None)
    return group(b, f"translate({cx} {cy}) rotate({90 if vertical else 0})")


def bread(cx, cy, up):
    b = path("M0 -30L28 22H-28z", "#E0B15F") + "".join(line(-12 + i * 10, -2 + i * 4, -4 + i * 10, 10 + i * 3, WOOD_D, 3) for i in range(3))
    return group(b, f"translate({cx} {cy}) rotate({0 if up else 90})")


art(O + "fish-crooked")(lambda w, h: group(fish(w / 2, h / 2, False), f"translate({w*.1} {h*.1}) scale(.8)"))
art(O + "fish-straight")(lambda w, h: fish(w / 2, h / 2, True))
art(O + "bread-crooked")(lambda w, h: bread(w / 2, h / 2, False))
art(O + "bread-straight")(lambda w, h: bread(w / 2, h / 2 + 3, True))
art(O + "soup-straight")(lambda w, h: circ(w / 2, h / 2, 28, CARD) + circ(w / 2, h / 2, 20, ORANGE, sw=2) + face(w / 2, h / 2, .8, "happy"))
art(O + "greens-straight")(lambda w, h: ell(w / 2, h / 2 + 8, 28, 22, CARD) + "".join(ell(w / 2 + x, h / 2 + y, 8, 13, JADE, sw=1.8, extra=f'transform="rotate({a} {w/2+x} {h/2+y})"') for x, y, a in [(-13, 0, -30), (0, -8, 0), (13, 0, 30), (-4, 8, 60), (8, 10, -50)]))


@art(O + "sofreh-spread")
def _(w, h):
    b = rect(2, 2, w - 4, h - 4, CARD, r=14) + rect(9, 9, w - 18, h - 18, "none", r=10, stroke=BRICK, sw=3, extra='stroke-dasharray="10 6"')
    # Empty places, shaped like each dish the way it has to lie.
    dash = 'stroke-dasharray="5 5"'
    y = 184
    b += ell(40, y, 23, 37, "none", GREY_D, 2.5, dash)
    b += path(f"M117 {y-28}L146 {y+25}H88z", "none", GREY_D, 2.5, dash)
    b += circ(193, y, 29, "none", GREY_D, 2.5, dash)
    return b + ell(270, y + 8, 29, 24, "none", GREY_D, 2.5, dash)


K = "party-birthday-candle-"


@art(K + "candle-wicked")
def _(w, h):
    return candle(w, h, 8, False) + path(f"M{w/2} 40q-8 -8 0 -14q6 -4 2 -10", stroke=INK, sw=3)


@art(K + "candle-lit")
def _(w, h):
    x = w / 2
    return (candle(w, h, 8, False) + line(x, 40, x, 24, INK, 3) + path(f"M{x} 26q-10 -9 0 -24q10 15 0 24z", YELLOW, sw=2) + ell(x, 18, 2.5, 5, ORANGE, None))


art(K + "thread-spool")(lambda w, h: rect(20, 8, 36, 40, BRICK, r=3) + "".join(line(20, y, 56, y + 3, PINK, 2) for y in range(13, 45, 6)) + rect(14, 4, 48, 8, WOOD, r=3) + rect(14, 44, 48, 8, WOOD, r=3) + path("M56 22q18 0 14 22", sw=2))
art(K + "match-box")(lambda w, h: rect(8, 12, w - 16, h - 20, TURQ, r=5) + rect(14, 20, 44, h - 36, CARD, r=3, sw=2) + rect(w - 24, 12, 12, h - 20, WOOD_D, r=2, sw=1.5) + line(20, 12, 52, 2, "#E5C79A", 4) + circ(53, 2, 4, BRICK, sw=1.5))
