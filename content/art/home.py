"""Stages 1, 5 and 6."""
from draw import sprite
from kit import *


def tv(w, h, screen, mood):
    b = shadow(w / 2, h - 4, w * 0.42)
    b += line(w * .22, h - 16, w * .16, h - 4, sw=5) + line(w * .78, h - 16, w * .84, h - 4, sw=5)
    b += rect(3, 6, w - 6, h - 20, WOOD, r=16)
    sx, sy, sw_, sh = 13, 16, w * .66, h - 40
    b += screen(sx, sy, sw_, sh)
    b += rect(sx, sy, sw_, sh, "none", r=16, sw=3.5)
    kx = (sx + sw_ + w - 3) / 2
    b += circ(kx, sy + 12, 8, CARD) + line(kx, sy + 12, kx + 5, sy + 7)
    b += circ(kx, sy + 36, 8, CARD) + line(kx, sy + 36, kx - 5, sy + 31)
    for i in range(4):
        b += line(kx - 8, sy + 54 + i * 6, kx + 8, sy + 54 + i * 6, sw=2)
    return b + face(kx, h - 27, .7, mood) if h > 120 else b


def snow(x, y, w, h):
    b = rect(x, y, w, h, GREY, r=16, stroke=None)
    n = 0
    for i in range(int(w // 7) - 1):
        for j in range(int(h // 7) - 1):
            n = (i * 37 + j * 91 + i * j * 13) % 11
            if n < 7:
                b += rect(x + 6 + i * 7, y + 6 + j * 7, 3 + n % 3, 2.5, [INK, WHITE, GREY_D][n % 3], r=1, stroke=None)
    return b


def cartoon(x, y, w, h):
    b = rect(x, y, w, h, SKY, r=16, stroke=None)
    b += path(f"M{x+4} {y+h-4}q{w*.3} {-h*.45} {w*.6} 0z", JADE, stroke=None)
    b += path(f"M{x+w*.35} {y+h-4}q{w*.35} {-h*.6} {w*.62} 0z", TURQ, stroke=None)
    cx, cy = x + w * .45, y + h * .55
    b += ell(cx - 9, cy - 20, 5, 13, CARD, sw=2) + ell(cx + 9, cy - 20, 5, 13, CARD, sw=2)
    b += circ(cx, cy, 18, CARD) + face(cx, cy, .9, "grin")
    b += circ(x + w - 18, y + 16, 9, YELLOW, stroke=None)
    return b


sprite("tv-snow", .42, .34)(lambda w, h: tv(w, h, snow, "worry"))
sprite("tv-snow-tilted", .42, .34)(lambda w, h: group(tv(w, h, snow, "sulk"), f"rotate(-5 {w/2} {h/2}) translate(4 4) scale(.94)"))
sprite("tv-cartoon", .42, .34)(lambda w, h: tv(w, h, cartoon, "happy"))


def aerial(w, h, d):
    base = w / 2
    b = path(f"M{base-22} {h-2}L{base} {h-20}L{base+22} {h-2}z", BRICK)
    b += line(base, h - 18, base, h * .34, sw=4)
    boom = ""
    boom += line(base - 34, h * .34, base + 34, h * .34, sw=4)
    for i, half in enumerate((20, 16, 12, 9)):
        x = base + d * (-28 + i * 19)
        boom += line(x, h * .34 - half, x, h * .34 + half, sw=3.5)
    return b + group(boom, f"rotate({-8*d} {base} {h*.34})")


sprite("aerial-left", .3, .2)(lambda w, h: aerial(w, h, -1))
sprite("aerial-right", .3, .2)(lambda w, h: aerial(w, h, 1))


@sprite("socket-empty", .18, .14)
def _(w, h):
    return (rect(6, 6, w - 12, h - 12, CARD, r=8) + circ(w / 2, h / 2, 11, GREY) +
            circ(w / 2, h / 2, 4, INK) + circ(14, h / 2, 2, GREY_D, None) + circ(w - 14, h / 2, 2, GREY_D, None))


def plug(cx, cy):
    return (rect(cx - 9, cy - 9, 18, 18, ORANGE, r=5) + circ(cx, cy, 4, INK) +
            path(f"M{cx} {cy+9}q2 14 -16 16", sw=5))


sprite("socket-plugged", .18, .14)(lambda w, h: rect(6, 6, w - 12, h - 12, CARD, r=8) + plug(w / 2, h / 2 - 3))
sprite("cable-plugged", .18, .14)(lambda w, h: plug(w / 2, h / 2 - 3))


@sprite("cable-loose", .24, .14)
def _(w, h):
    b = path(f"M2 {h*.75}C{w*.25} {h*.1} {w*.4} {h*1.1} {w*.62} {h*.5}", sw=5)
    b += group(rect(0, -10, 16, 20, ORANGE, r=5) + rect(16, -4, 9, 8, GREY, r=2), f"translate({w*.6} {h*.5}) rotate(-12)")
    return b


def tub(w, h, lid_fill, hint):
    b = shadow(w / 2, h - 5, w * .4)
    b += path(f"M10 {h*.36}L{w-10} {h*.36}L{w-18} {h-6}L18 {h-6}z", CARD)
    b += rect(14, h * .54, w - 28, h * .2, ORANGE, r=3, sw=2)
    b += rect(5, h * .22, w - 10, h * .18, lid_fill, r=7)
    return b + hint(w, h)


def leaves(w, h):
    y = h * .3
    return "".join(ell(x, y + dy, 9, 4.5, JADE, sw=1.8, extra=f'transform="rotate({a} {x} {y+dy})"')
                   for x, dy, a in [(16, 3, 35), (26, -2, -15), (w - 18, 2, -40)])


def split_peas(w, h):
    return "".join(ell(x, h * y, 5, 4, YELLOW, sw=1.8)
                   for x, y in [(w * .3, .2), (w * .45, .24), (w * .58, .19), (w * .68, .27), (w * .4, .31)])


def dill(w, h):
    x, y = w * .72, h * .3
    b = line(x, y, x + 8, y - 24, JADE, 2.5)
    for t in (0, 1, 2):
        px, py = x + 2.5 * t + 1, y - 8 * t - 4
        b += line(px, py, px - 9, py - 6, JADE, 1.8) + line(px, py, px + 10, py - 3, JADE, 1.8)
    return b


def tub_open(w, h):
    b = shadow(w / 2, h - 5, w * .4)
    b += path(f"M10 {h*.42}L{w-10} {h*.42}L{w-18} {h-6}L18 {h-6}z", CARD)
    b += ell(w / 2, h * .42, w / 2 - 10, 11, "#6E8B3D")
    b += "".join(ell(w * x, h * y, 4, 3, YELLOW, sw=1.2) for x, y in [(.35, .41), (.52, .45), (.63, .39)])
    b += face(w / 2, h * .7, .9, "grin")
    b += group(rect(0, 0, w * .66, 10, GREY, r=5), f"translate({w*.3} {h*.06}) rotate(20)")
    return b


for key, lid, hint, mood in [("herb", JADE, leaves, "happy"), ("split", TURQ, split_peas, "flat"), ("dill", BRICK, dill, "peek")]:
    sprite(f"home-ice-cream-tub-{key}-closed", .26, .24)(
        lambda w, h, lid=lid, hint=hint, mood=mood: tub(w, h, lid, hint) + face(w / 2, h * .82, .65, mood))
    sprite(f"home-ice-cream-tub-{key}-open", .26, .24)(lambda w, h: tub_open(w, h))


def popsicle(cx, cy, s=1.0):
    return (rect(cx - 4 * s, cy + 14 * s, 8 * s, 22 * s, "#E5C79A", r=4) +
            rect(cx - 15 * s, cy - 26 * s, 30 * s, 42 * s, PINK, r=14 * s) +
            face(cx, cy - 6 * s, .8 * s, "grin"))


@sprite("home-ice-cream-pack-closed", .4, .24)
def _(w, h):
    b = shadow(w / 2, h - 5, w * .42)
    b += group(rect(-4, -4, 8, 26, "#E5C79A", r=4), f"translate({w-14} {h*.14}) rotate(52)")
    b += rect(8, 18, w - 22, h - 26, SKY, r=14)
    b += path(f"M{18} 30l14 -6M{20} {h-18}l20 4", stroke=WHITE, sw=3)
    b += rect(22, h * .4, w - 50, 30, CARD, r=5, sw=2)
    b += text((22 + w - 28) / 2, h * .4 + 21, "سبزی قورمه", 16)
    for x in (w * .3, w * .45, w * .62):
        b += ell(x, h * .82, 9, 4, JADE, sw=1.5)
    return b


@sprite("home-ice-cream-pack-open", .4, .24)
def _(w, h):
    b = shadow(w / 2, h - 5, w * .42)
    b += path(f"M8 {h*.48}L{w-14} {h*.48}L{w-20} {h-8}L14 {h-8}z", SKY)
    b += popsicle(w * .5, h * .45, 1.1)
    b += path(f"M8 {h*.48}l24 14l30 -10l30 12l{w-106} -16L{w-20} {h-8}L14 {h-8}z", SKY)
    return b


@sprite("tap-dry", .24, .22)
def _(w, h):
    b = rect(6, h - 30, w - 12, 24, CARD, r=10) + ell(w / 2, h - 27, w / 2 - 14, 6, GREY)
    b += line(20, h - 30, 20, 26, GREY_D, 11) + path(f"M20 28Q20 14 36 14L{w*.62} 14q12 0 12 14", stroke=GREY_D, sw=11)
    b += rect(12, 34, 16, 8, GREY, r=3) + line(20, 26, 20, 4, sw=4) + rect(6, 0, 28, 9, BRICK, r=4)
    return b + face(w * .62, 15, .55, "flat")


@sprite("lion-toy", .26, .24)
def _(w, h):
    cx = w / 2
    b = rect(2, h - 12, w - 4, 9, WOOD_D, r=3)
    b += ell(cx, h - 30, 22, 20, YELLOW) + ell(cx - 14, h - 15, 9, 6, YELLOW) + ell(cx + 14, h - 15, 9, 6, YELLOW)
    b += path(f"M{cx+20} {h-28}q22 4 14 -20", sw=4) + circ(cx + 34, h - 49, 5, ORANGE)
    for i in range(12):
        import math
        a = i * math.pi / 6
        b += circ(cx + 25 * math.cos(a), 32 + 24 * math.sin(a), 9, ORANGE, sw=2)
    b += circ(cx, 32, 24, YELLOW) + face(cx, 30, 1.0, "happy") + path(f"M{cx-4} 34h8l-4 4z", INK, sw=1.5)
    return b


def carton(w, h, clipped):
    cx = w / 2
    b = shadow(cx, h - 4, w * .36)
    b += path(f"M{cx} 10L{w-12} {h-7}L12 {h-7}z", WHITE, sw=3)
    b += path(f"M{cx-24} {h*.55}L{cx+24} {h*.55}L{cx+34} {h*.74}L{cx-34} {h*.74}z", TURQ, sw=2)
    b += face(cx, h * .83, .85, "happy" if clipped else "worry")
    b += text(cx, h * .685, "شیر", 13, CARD)
    if clipped:
        b += group(rect(-18, -6, 36, 12, ORANGE, r=4) + circ(0, 0, 3, GREY), f"translate({cx} 22)")
    else:
        b += path(f"M{cx-4} 11l12 -6l2 12", WHITE)
        for dx, dy in [(14, 12), (19, 30), (26, 48)]:
            b += path(f"M{cx+dx} {dy}q7 9 0 12q-7 -3 0 -12z", WHITE, sw=2)
    return b


sprite("milk-leaking", .28, .26)(lambda w, h: carton(w, h, False))
sprite("milk-clipped", .28, .26)(lambda w, h: carton(w, h, True))


def puddle(w, h, smile):
    b = path(f"M8 {h*.6}q-4 -{h*.4} {w*.25} -{h*.3}q{w*.15} -{h*.3} {w*.35} -{h*.1}q{w*.35} -{h*.05} {w*.3} {h*.35}"
             f"q0 {h*.4} -{w*.3} {h*.3}q-{w*.3} {h*.2} -{w*.45} -{h*.05}q-{w*.17} {h*.05} -{w*.15} -{h*.2}z", WHITE, sw=2)
    if smile:
        b += face(w / 2, h * .52, .7, "happy")
    return b


sprite("puddle-white", .32, .08)(lambda w, h: puddle(w, h, False))
sprite("puddle-white-smiling", .32, .08)(lambda w, h: puddle(w, h, True))


@sprite("clip", .2, .14)
def _(w, h):
    cy = h / 2
    b = shadow(w / 2, h - 8, w * .4)
    b += group(rect(-27, -10, 54, 8, ORANGE, r=4), f"translate({w/2} {cy}) rotate(-9)")
    b += group(rect(-27, 2, 54, 8, ORANGE, r=4), f"translate({w/2} {cy}) rotate(9)")
    return b + circ(w / 2 + 4, cy, 7, GREY) + circ(w / 2 + 4, cy, 2.5, INK, None)
