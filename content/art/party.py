"""Stages 21 and 24."""
from draw import sprite
from kit import *

T = "party-taarof-"


def apple(x, y, r=11):
    return (circ(x, y, r, BRICK) + line(x, y - r, x + 3, y - r - 6, WOOD_D, 2.5) +
            ell(x + 8, y - r - 4, 5, 3, JADE, sw=1.5))


def guest(w, h, n):
    cx = 46
    b = rect(6, 40, 82, h - 48, BRICK, r=18) + rect(2, h - 56, 104, 36, "#8C3426", r=12)
    b += line(14, h - 20, 12, h - 4, sw=6) + line(92, h - 20, 94, h - 4, sw=6)
    b += path(f"M{cx-30} {h-42}L{cx-24} 104Q{cx} 84 {cx+24} 104L{cx+30} {h-42}z", JADE)
    b += path(f"M{cx-24} {h-44}h56q8 4 4 16l-6 {h*.14}h-16l4 -18h-42z", INK)
    b += circ(cx, 62, 29, SKIN)
    b += path(f"M{cx-29} 60q0 -36 31 -33q28 2 27 33q-10 -24 -24 -22q-14 14 -34 22z", "#5A3B2A")
    b += face(cx, 66, 1.25, ["peek", "worry", "peek", "grin"][n])
    hand = lambda x, y: circ(x, y, 8, SKIN)
    if n == 0:
        b += path(f"M{cx-22} 112q4 30 40 20M{cx+22} 112q-4 30 -40 20", sw=10) + path(f"M{cx-22} 112q4 30 40 20M{cx+22} 112q-4 30 -40 20", stroke=JADE, sw=5.5)
        b += hand(cx + 18, 132) + hand(cx - 18, 132)
    elif n in (1, 2):
        reach = cx + (38 if n == 1 else 60)
        d = f"M{cx+20} 110Q{cx+28} 140 {reach} {132-n*4}"
        b += path(d, sw=11) + path(d, stroke=JADE, sw=6) + hand(reach, 132 - n * 4)
        b += path(f"M{cx-20} 112q-6 24 12 34", sw=10) + hand(cx - 8, 146)
        for i in range(n * 2 - 1):
            x, y = [(cx + 34, 46), (cx - 36, 58), (cx + 38, 70)][i]
            b += path(f"M{x} {y}q7 9 0 12q-7 -3 0 -12z", SKY, sw=1.8)
    else:
        for side in (-1, 1):
            d = f"M{cx+side*22} 110q{side*20} 20 {side*6} 30"
            b += path(d, sw=11) + path(d, stroke=JADE, sw=6)
        b += apple(cx - 28, 130) + apple(cx + 28, 130) + apple(cx, 134, 13) + hand(cx - 24, 143) + hand(cx + 24, 143)
    return b


for i in range(4):
    sprite(f"{T}guest-n{i}", .36, .5)(lambda w, h, i=i: guest(w, h, i))


def bowl(w, h, full):
    cx = w / 2
    b = shadow(cx, h - 5, w * .34)
    if full:
        b += apple(cx - 26, 40, 17) + apple(cx + 26, 40, 17) + apple(cx, 32, 19) + face(cx, 33, .7, "grin")
    b += path(f"M6 46Q{cx} 62 {w-6} 46Q{w-20} {h-14} {cx} {h-13}Q20 {h-14} 6 46z", TURQ)
    b += rect(cx - 18, h - 16, 36, 9, TEAL, r=3)
    b += path(f"M22 66q{cx-22} 16 {w-44} 0", stroke=CARD, sw=3)
    return b


sprite(T + "bowl-full", .38, .24)(lambda w, h: bowl(w, h, True))
sprite(T + "bowl-empty", .38, .24)(lambda w, h: bowl(w, h, False))


@sprite(T + "knife-rest", .3, .12)
def _(w, h):
    b = ell(w / 2, h / 2 + 4, w / 2 - 4, h / 2 - 8, CARD) + ell(w / 2, h / 2 + 4, w / 2 - 18, h / 2 - 14, "none", TURQ, 1.5)
    knife = rect(0, -4, 34, 9, WOOD_D, r=4) + path("M34 -4h30q12 2 14 6l-44 3z", GREY)
    return b + group(knife, f"translate({w/2-38} {h/2+6}) rotate(-8)")


C = "party-birthday-candle-"


@sprite(C + "cake-plain", .6, .34)
def _(w, h):
    cx = w / 2
    b = ell(cx, h - 16, w / 2 - 6, 13, GREY)
    b += path(f"M22 46v{h-74}q{cx-22} 22 {w-44} 0V46z", PINK)
    b += ell(cx, 46, cx - 22, 24, CREAM)
    b += path(f"M22 50q14 26 28 6q12 28 30 8q14 26 32 4q14 24 30 0q14 20 36 -14", stroke=CREAM, sw=8)
    b += ell(cx, 40, 17, 6, "#E0C9A0", sw=1.8)
    for x in (44, 70, w - 70, w - 44):
        b += circ(x, 45, 6, BRICK, sw=2)
    return b + face(cx, h * .66, 1.2, "happy")


def candle(w, h, digit, lit):
    cx = w / 2
    # Persian 7 is a V and 8 is the same shape upside down.
    top, bot = 44, h - 14
    d = (f"M10 {top}L{cx} {bot}L{w-10} {top}" if digit == 7 else f"M10 {bot}L{cx} {top}L{w-10} {bot}")
    b = path(d, stroke=INK, sw=17) + path(d, stroke=ORANGE, sw=12) + path(d, stroke=CARD, sw=3, extra='stroke-dasharray="4 9"')
    b += rect(cx - 9, h - 13, 18, 11, GREY, r=3)
    # The wick sits at the tip of the 7, so turning the candle puts it underneath.
    wick_x, wick_y = (10, top - 8) if digit == 7 else (10, bot + 8)
    b += line(wick_x, wick_y, wick_x, wick_y + (-7 if digit == 7 else 7), sw=2.5)
    if lit:
        x, y = wick_x, wick_y - 7
        b += path(f"M{x} {y}q-9 -8 0 -22q9 14 0 22z", YELLOW, sw=2) + ell(x, y - 7, 2.5, 5, ORANGE, None)
    return b


sprite(C + "candle-seven", .18, .32)(lambda w, h: candle(w, h, 7, False))
sprite(C + "candle-eight", .18, .32)(lambda w, h: candle(w, h, 8, False))


@sprite(C + "shop-closed", .3, .18)
def _(w, h):
    b = shadow(w / 2, h - 5, w * .42)
    b += rect(10, 30, w - 20, h - 38, CARD, r=5)
    b += path(f"M10 30l10 -20h{w-40}l10 20z", "#E5D5B0")
    b += line(w / 2, 30, w / 2, h - 8, BRICK, 3)
    return b + path(f"M{w/2-12} {h*.6}h24", stroke=GREY_D, sw=2) + face(w * .28, h * .66, .7, "flat")
