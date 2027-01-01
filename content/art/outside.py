"""Stages 15, 16 and 27."""
from draw import sprite
from kit import *

P = "alley-ring-and-run-"


@sprite(P + "door-shut", .28, .46)
def _(w, h):
    b = rect(2, 4, w - 4, h - 8, "#D9B98C", r=6) + path(f"M10 {h-4}V44Q{w/2} 6 {w-10} 44V{h-4}z", TEAL, sw=3)
    b += line(w / 2, 26, w / 2, h - 5)
    for x in (17, w / 2 + 7):
        for y in (58, 120):
            b += rect(x, y, w / 2 - 24, 44, TURQ, r=4, sw=2)
    b += circ(w / 2 - 8, h * .55, 4, YELLOW) + circ(w / 2 + 8, h * .55, 4, YELLOW)
    return b


def bell(w, h, ringing):
    cx, cy = w / 2, h / 2
    b = rect(cx - 16, cy - 19, 32, 38, CARD, r=7) + circ(cx, cy, 10, ORANGE if ringing else BRICK)
    if ringing:
        for s in (-1, 1):
            b += path(f"M{cx+s*19} {cy-14}q{s*6} 14 0 28M{cx+s*23} {cy-19}q{s*4} 6 {s*3} 12", stroke=BRICK, sw=2)
    return b + face(cx, cy, .55, "oh" if ringing else "flat")


sprite(P + "bell-quiet", .16, .13)(lambda w, h: bell(w, h, False))
sprite(P + "bell-ringing", .16, .13)(lambda w, h: bell(w, h, True))


def kid(cx, foot, s, shirt, mood, pose="stand"):
    """A child, about 84s tall, feet on `foot`."""
    hy = foot - 66 * s
    b = ""
    if pose == "run":
        b += line(cx - 2 * s, foot - 24 * s, cx + 10 * s, foot - 12 * s, INK, 7 * s) + line(cx + 10 * s, foot - 12 * s, cx + 8 * s, foot, INK, 7 * s)
        b += line(cx - 4 * s, foot - 24 * s, cx - 22 * s, foot - 10 * s, INK, 7 * s) + line(cx - 22 * s, foot - 10 * s, cx - 30 * s, foot - 2, INK, 7 * s)
    else:
        b += line(cx - 7 * s, foot - 24 * s, cx - 8 * s, foot, INK, 7 * s) + line(cx + 7 * s, foot - 24 * s, cx + 8 * s, foot, INK, 7 * s)
    b += path(f"M{cx-13*s} {foot-22*s}L{cx-10*s} {foot-50*s}Q{cx} {foot-57*s} {cx+10*s} {foot-50*s}L{cx+13*s} {foot-22*s}z", shirt)
    if pose == "run":
        b += path(f"M{cx-9*s} {foot-46*s}l{-13*s} {4*s}l{-2*s} {-11*s}M{cx+9*s} {foot-46*s}l{11*s} {10*s}l{8*s} {-6*s}", sw=4.5 * s)
    else:
        b += path(f"M{cx-10*s} {foot-47*s}l{-7*s} {20*s}M{cx+10*s} {foot-47*s}l{7*s} {20*s}", sw=4.5 * s)
    b += circ(cx, hy, 17 * s, SKIN)
    b += path(f"M{cx-17*s} {hy-3*s}Q{cx-14*s} {hy-23*s} {cx+2*s} {hy-19*s}Q{cx+18*s} {hy-17*s} {cx+17*s} {hy-2*s}Q{cx+6*s} {hy-14*s} {cx-17*s} {hy-3*s}z", INK)
    return b + face(cx, hy + 2 * s, .85 * s, mood)


@sprite(P + "boy-ready", .2, .26)
def _(w, h):
    b = shadow(w / 2, h - 5, 24) + kid(w / 2 + 2, h - 8, 1.05, ORANGE, "peek", "run")
    for y in (h * .55, h * .68, h * .81):
        b += line(2, y, 11, y - 1, GREY_D, 2)
    return b


def wall(w, h):
    b = rect(w * .42, 2, w * .58 - 2, h - 4, "#C9896B", r=3)
    for j in range(int(h // 18)):
        y = 2 + j * 18
        b += line(w * .42, y, w - 2, y, sw=1.2) + line(w * (.62 if j % 2 else .78), y, w * (.62 if j % 2 else .78), min(y + 18, h - 2), sw=1.2)
    return b


@sprite(P + "corner-friend", .24, .44)
def _(w, h):
    b = shadow(w * .4, h - 6, 24) + kid(w * .42, h - 8, 1.15, JADE, "grin")
    b += wall(w, h)
    b += path(f"M{w*.28} {h*.62}l-12 -18", sw=5) + circ(w * .28 - 13, h * .62 - 22, 6, SKIN)
    return b


@sprite(P + "corner-both", .24, .44)
def _(w, h):
    b = kid(w * .46, h - 30, .95, JADE, "grin") + kid(w * .42, h - 8, .9, ORANGE, "grin")
    return b + wall(w, h)


@sprite(P + "arrow-chalk", .3, .12)
def _(w, h):
    y = h / 2
    chalk = dict(stroke=WHITE, sw=6)
    d = f"M8 {y+6}Q{w*.45} {y-8} {w-14} {y}M{w-30} {y-12}L{w-12} {y}L{w-32} {y+11}"
    return path(d, stroke=GREY_D, sw=9) + path(d, **chalk)


@sprite("alley-kite-kite-stuck", .3, .16)
def _(w, h):
    cx = w * .52
    b = path(f"M{cx} 4L{cx+26} 26L{cx} 56L{cx-26} 26z", BRICK)
    b += line(cx, 4, cx, 56, sw=1.8) + line(cx - 26, 26, cx + 26, 26, sw=1.8) + face(cx, 29, .75, "worry")
    b += path(f"M{cx} 56q-8 6 -22 4q-14 -2 -{cx-24} 2", sw=1.6)
    return b


@sprite("alley-kite-kite-flying", .3, .16)
def _(w, h):
    cx = w * .5
    body = path(f"M{cx} 3L{cx+22} 24L{cx} 48L{cx-22} 24z", BRICK) + face(cx, 25, .75, "grin")
    body += path(f"M{cx} 48q10 6 2 10t4 6", sw=1.6)
    vest = path(f"M0 0h6q2 8 6 0h6l-2 6l2 14h-18l2 -14z", WHITE, sw=1.8)
    return group(body, f"rotate(14 {cx} 26)") + group(vest, f"translate({cx+24} 34) rotate(-18)")


def loop(w, h, fill, mood, fx, fy):
    """A ring of thick string; the paper-coloured halo shows which is on top."""
    d = f"M{w/2} 9C{w*.86} 7 {w-8} {h*.24} {w-9} {h/2}S{w*.82} {h-8} {w/2} {h-9}S8 {h*.8} 9 {h/2}S{w*.16} 9 {w/2} 9z"
    return (path(d, stroke=PAPER, sw=17) + path(d, stroke=INK, sw=11) + path(d, stroke=fill, sw=6) +
            circ(w * fx, h * fy, 11, fill) + face(w * fx, h * fy, .55, mood))


for key, fill, mood, fx, fy in [("tr", ORANGE, "happy", .78, .16), ("bl", TURQ, "happy", .22, .84),
                                ("tl", YELLOW, "worry", .22, .16), ("br", PINK, "sulk", .78, .84)]:
    sprite(f"alley-kite-loop-{key}-tied", .46, .36)(
        lambda w, h, f=fill, m=mood, x=fx, y=fy: loop(w, h, f, m, x, y))

T = "travel-sun-in-eyes-"


@sprite(T + "sun-glaring", .24, .2)
def _(w, h):
    import math
    cx, cy = w / 2, h / 2
    b = ""
    for i in range(12):
        a = i * math.pi / 6
        b += line(cx + 27 * math.cos(a), cy + 27 * math.sin(a), cx + 37 * math.cos(a), cy + 37 * math.sin(a), ORANGE, 4)
    return b + circ(cx, cy, 23, YELLOW) + face(cx, cy, 1.0, "grin")


@sprite(T + "card-card", .46, .14)
def _(w, h):
    b = rect(12, 17, w - 16, h - 19, INK, r=10, stroke=None, extra='opacity="0.18"')
    b += line(30, 14, 22, 0) + line(w - 30, 14, w - 22, 0)
    b += rect(4, 10, w - 14, h - 18, CARD, r=10)
    return b + circ(30, 16, 3, INK, None) + circ(w - 36, 16, 3, INK, None)


def _peg(w, h):
    cx = w / 2
    b = line(0, 6, w, 3, GREY_D, 3)
    b += group(rect(-7, -18, 14, 38, ORANGE, r=4) + circ(0, -2, 4, GREY) + line(0, 4, 0, 20, sw=1.5), f"translate({cx} 16) scale(.75)")
    return b + face(cx, 15, .3, "happy")


sprite(T + "peg-left-peg", .15, .12)(_peg)
sprite(T + "peg-right-peg", .15, .12)(_peg)


@sprite(T + "shade-cast", .46, .1)
def _(w, h):
    road = rect(2, 3, w - 4, h - 6, GREY_D, r=8, stroke=None, extra='opacity="0.3"')
    dashes = line(14, h / 2, w - 14, h / 2, CARD, 3, 'stroke-dasharray="12 10"')
    card_shadow = rect(20, 8, w - 40, h - 16, INK, r=9, stroke=None, extra='opacity="0.35"')
    return road + dashes + card_shadow


def driver(w, h, happy):
    cx = w / 2
    b = path(f"M{cx-38} {h-10}q2 -44 38 -44t38 44z", TEAL)
    b += circ(cx, h * .38, 27, SKIN)
    b += path(f"M{cx-27} {h*.36}q4 -36 30 -30q24 4 24 30q-12 -18 -54 0z", INK)
    b += face(cx, h * .41, 1.25, "grin" if happy else "squint")
    b += path(f"M{cx-10} {h*.41+11}q5 -4 10 0q5 -4 10 0", sw=3.5)
    b += ell(cx, h - 16, 44, 14, "none", INK, 9) + line(cx, h - 16, cx, h - 4, sw=7)
    if not happy:
        b += path(f"M{cx+34} {h*.2}q8 10 0 13q-8 -3 0 -13z", SKY, sw=1.8)
    return b


sprite(T + "driver-squint", .34, .3)(lambda w, h: driver(w, h, False))
sprite(T + "driver-happy", .34, .3)(lambda w, h: driver(w, h, True))


@sprite(T + "visor-broken", .28, .13)
def _(w, h):
    b = circ(14, 9, 5, GREY_D)
    b += group(rect(0, 0, w - 24, 26, "#B7A488", r=9) + face(w / 2 - 12, 13, .65, "sulk") + line(8, 5, w - 34, 5, GREY_D, 1.5),
               f"translate(14 9) rotate(17)")
    return b


@sprite(T + "glasses-broken", .26, .13)
def _(w, h):
    cy = h / 2
    b = shadow(w / 2, h - 5, w * .4)
    b += path(f"M8 {cy-4}l-5 -10M{w-8} {cy-4}l5 -10M{w/2-7} {cy-3}q7 -7 14 0", sw=3)
    b += rect(8, cy - 10, w / 2 - 15, 24, TEAL, r=10, sw=3.5)
    b += rect(w / 2 + 7, cy - 10, w / 2 - 15, 24, "none", r=10, sw=3.5)
    b += path(f"M{w/2+10} {cy-6}l8 7l-4 3l9 8", stroke=GREY_D, sw=1.5)
    b += path(f"M{w*.62} {h-6}l10 -6l8 7z", TEAL, sw=1.5)
    return b
