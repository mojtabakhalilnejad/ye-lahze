"""Stages 7 to 12."""
from draw import art
from kit import *
from people import glasses, person

P = "school-last-bell-"


@art(P + "wires-plain")
def _(w, h):
    def wire(a, c, dash, colour):
        d = f"M{a*w} 0C{a*w} {h*.55} {c*w} {h*.45} {c*w} {h}"
        extra = f'stroke-dasharray="{dash}"' if dash else ""
        return path(d, stroke=PAPER, sw=10) + path(d, stroke=colour, sw=4, extra=extra)
    return wire(.5, .2, "", INK) + wire(.8, .5, "1 10", INK) + wire(.2, .8, "14 9", INK)


def bell(w, h, ringing):
    cx = w / 2
    b = path(f"M{cx-28} {h-26}q2 -46 28 -48q26 2 28 48z", YELLOW) + rect(cx - 33, h - 28, 66, 9, ORANGE, r=4)
    b += circ(cx, h - 13, 6, GREY) + line(cx, h - 7, cx, h, INK, 4, 'stroke-dasharray="3 3"')
    if ringing:
        b += path(f"M8 20q-8 16 0 32M{w-8} 20q8 16 0 32", stroke=BRICK, sw=3)
    return b + face(cx, h - 46, .9, "oh" if ringing else "sleep")


art(P + "bell-ringing")(lambda w, h: bell(w, h, True))
art(P + "bell-quiet")(lambda w, h: bell(w, h, False))


def fan(w, h, on):
    cx, cy = w / 2, h * .42
    b = line(cx, cy, cx, h - 6, sw=6) + ell(cx, h - 8, 20, 6, TEAL) + circ(cx, cy, 29, SKY)
    for a in (0, 120, 240):
        b += group(ell(cx, cy - 14, 9, 13, TURQ), f"rotate({a + (35 if on else 0)} {cx} {cy})")
    b += circ(cx, cy, 7, CARD)
    if on:
        b += rect(2, 8, 13, 17, WHITE, r=1, sw=1.5, extra='transform="rotate(-25 8 16)"') + rect(w - 16, 40, 13, 17, WHITE, r=1, sw=1.5, extra=f'transform="rotate(30 {w-9} 48)"')
    return b


art(P + "fan-off")(lambda w, h: fan(w, h, False))
art(P + "fan-on")(lambda w, h: fan(w, h, True))


def lamp(w, h, on):
    cx = w / 2
    b = line(cx, 0, cx, 18, sw=3)
    if on:
        b += circ(cx, 46, 30, YELLOW, None, 0, 'opacity="0.35"')
    b += circ(cx, 44, 18, YELLOW if on else CARD) + rect(cx - 9, 16, 18, 14, GREY_D, r=3)
    return b + face(cx, 45, .75, "grin" if on else "sleep")


art(P + "lamp-off")(lambda w, h: lamp(w, h, False))
art(P + "lamp-on")(lambda w, h: lamp(w, h, True))


def key(w, h, down):
    b = rect(12, 4, w - 24, h - 8, CARD, r=9)
    b += rect(w / 2 - 14, 34 if down else 14, 28, 24, JADE if down else BRICK, r=6)
    return b + circ(w / 2, 9, 2, INK, None) + circ(w / 2, h - 9, 2, INK, None)


for k in ("key-right", "key-mid", "key-bell"):
    art(f"{P}{k}-up")(lambda w, h: key(w, h, False))
    art(f"{P}{k}-down")(lambda w, h: key(w, h, True))


def page(w, h, rows):
    b = shadow(w / 2, h - 5, w * .45) + rect(8, 6, w - 16, h - 14, WHITE, r=6) + line(w / 2, 8, w / 2, h - 10, GREY_D, 2)
    for i in range(5):
        y = 36 + i * 26
        b += line(22, y, w - 22, y, SKY, 2)
        if i < rows:
            b += path(f"M{w-30} {y-7}q-12 -8 -22 0t-22 0t-22 0t-22 0t-22 0t-22 0", stroke=TEAL, sw=2.5)
    return b


for name, rows in [("empty", 0), ("one", 1), ("five", 5)]:
    art(f"school-five-lines-book-{name}")(lambda w, h, rows=rows: page(w, h, rows))


def pen(x, y, colour):
    return rect(x, y, 14, 52, colour, r=4) + path(f"M{x} {y+52}l7 12l7 -12z", CARD) + rect(x + 2, y - 6, 10, 9, INK, r=2)


@art("school-five-lines-pens-loose")
def _(w, h):
    return "".join(pen(12 + i * 29, 6, c) for i, c in enumerate([BRICK, TEAL, JADE, ORANGE, INK]))


@art("school-five-lines-pens-tied")
def _(w, h):
    return "".join(pen(38 + i * 16, 6, c) for i, c in enumerate([BRICK, TEAL, JADE, ORANGE, INK])) + rect(32, 28, 92, 9, YELLOW, r=4)


art("school-five-lines-band-free")(lambda w, h: ell(w / 2, h / 2, 24, 16, "none", INK, 8) + ell(w / 2, h / 2, 24, 16, "none", YELLOW, 4))


def desk(w, h, bag, who):
    top = h * .5
    b = ""
    if who == "kid":
        b += person(w * .5, top + 34, 76, JADE, "happy")
    if who == "shy":
        b += person(w * .5, top + 34, 76, ORANGE, "peek")
    if who == "feet":
        b += line(w * .4, h - 24, w * .34, h - 8, INK, 9) + line(w * .56, h - 24, w * .62, h - 8, INK, 9)
        b += ell(w * .32, h - 7, 9, 5, BRICK) + ell(w * .64, h - 7, 9, 5, BRICK)
    b += line(14, top, 14, h - 4, WOOD_D, 6) + line(w - 14, top, w - 14, h - 4, WOOD_D, 6) + rect(6, top - 4, w - 12, 15, WOOD, r=4)
    if who == "shy":
        b += rect(w * .3, top - 34, w * .4, 30, TEAL, r=3) + line(w / 2, top - 34, w / 2, top - 5, CARD, 2)
    if bag:
        b += path(f"M{w-30} {top+10}q0 -12 10 -10", sw=3) + rect(w - 30, top + 8, 24, 30, BRICK, r=7) + rect(w - 26, top + 22, 16, 9, ORANGE, r=2, sw=1.5)
    return b


D = "school-absent-desk-"
art(D + "a-plain")(lambda w, h: desk(w, h, True, "kid"))
art(D + "b-plain")(lambda w, h: desk(w, h, True, "feet"))
art(D + "c-plain")(lambda w, h: desk(w, h, False, None))
art(D + "c-marked")(lambda w, h: desk(w, h, False, None) + circ(w / 2, h * .25, 17, CARD) + path(f"M{w/2-8} {h*.25-8}l16 16M{w/2+8} {h*.25-8}l-16 16", stroke=BRICK, sw=4))
art(D + "d-plain")(lambda w, h: desk(w, h, True, "shy"))

M = "school-missing-letter-"


@art(M + "board-plain")
def _(w, h):
    b = rect(2, 2, w - 4, h - 4, WOOD_D, r=8) + rect(10, 10, w - 20, h - 20, "#2F5E4A", r=4, sw=2)
    return b + text(w * .6, 45, "روی درخت حیاط،", 26, CARD) + text(w * .5, h - 36, "رسیده", 26, CARD)


@art(M + "drawing-fruit")
def _(w, h):
    cx, cy = w / 2, h / 2 + 6
    b = circ(cx, cy, 34, BRICK, CARD, 3) + path(f"M{cx-11} {cy-32}l-5 -13l10 6l6 -9l6 9l10 -6l-5 13z", BRICK, CARD, 2.5)
    return b + "".join(circ(cx + dx, cy + dy, 3.4, PINK, None) for dx, dy in [(-8, 2), (2, -6), (8, 8), (-2, 14), (12, -4)])


art(M + "slot-blank")(lambda w, h: rect(5, 4, w - 10, h - 8, "none", r=5, stroke=CARD, sw=2, extra='stroke-dasharray="6 6"'))
art(M + "slot-filled")(lambda w, h: line(14, 9, 14, h - 14, CARD, 6))
art(M + "word-nar")(lambda w, h: text(w * .6, h * .68, "نار", 34, CARD))


@art(M + "chalk-standing")
def _(w, h):
    return shadow(w / 2, h - 5, 16) + rect(w / 2 - 6, 8, 12, h - 16, WHITE, r=4) + face(w / 2, h * .45, .42, "happy")


art(M + "eraser-idle")(lambda w, h: rect(8, 12, w - 16, 16, WOOD, r=5) + rect(10, 28, w - 20, 16, GREY_D, r=3) + face(w / 2, 22, .5, "flat"))

L = "school-line-up-"


@art(L + "ruler-wall")
def _(w, h):
    b = rect(14, 2, 26, h - 4, YELLOW, r=3)
    return b + "".join(line(14, y, 24 if y % 20 else 30, y, sw=1.5) for y in range(12, int(h) - 6, 10))


def kid(w, h, tall, shirt, pattern="", brick=0, hat=False):
    cx, foot = w / 2, h - 4 - brick
    b = ""
    if brick:
        b += rect(8, foot, w - 16, brick, "#C9896B", r=3) + line(w / 2, foot + 3, w / 2, foot + brick - 3, sw=1.5)
    b += person(cx, foot, tall, shirt, "happy")
    r = tall * .17
    if pattern == "stripes":
        b += "".join(line(cx - r * .7, foot - tall * d, cx + r * .7, foot - tall * d, CARD, 3) for d in (.36, .46, .56))
    if pattern == "dots":
        b += "".join(circ(cx + dx, foot - tall * d, 2.6, CARD, None) for dx, d in [(-7, .36), (6, .42), (-3, .52), (9, .55), (-9, .48)])
    if hat:
        top = foot - tall
        b += path(f"M{cx-15} {top+9}L{cx} {top-42}L{cx+15} {top+9}z", PINK) + circ(cx, top - 43, 5, YELLOW)
    return b


art(L + "kid-a-up")(lambda w, h: kid(w, h, 86, BRICK, "stripes", brick=52))
art(L + "kid-a-down")(lambda w, h: kid(w, h, 86, BRICK, "stripes"))
art(L + "kid-b-up")(lambda w, h: kid(w, h, 112, TEAL, "dots", hat=True))
art(L + "kid-b-down")(lambda w, h: kid(w, h, 112, TEAL, "dots"))
art(L + "kid-c-down")(lambda w, h: kid(w, h, 146, JADE))

H = "school-heavy-bag-"


def shape(kind, cx, cy, r, fill):
    if kind == "circle":
        return circ(cx, cy, r, fill, sw=2)
    if kind == "square":
        return rect(cx - r, cy - r, 2 * r, 2 * r, fill, r=1, sw=2)
    if kind == "triangle":
        return path(f"M{cx} {cy-r}L{cx+r} {cy+r*.8}L{cx-r} {cy+r*.8}z", fill, sw=2)
    if kind == "heart":
        return path(f"M{cx} {cy+r}C{cx-2*r} {cy-r*.3} {cx-r*.5} {cy-r*1.6} {cx} {cy-r*.4}C{cx+r*.5} {cy-r*1.6} {cx+2*r} {cy-r*.3} {cx} {cy+r}z", fill, sw=2)
    pts = [(0, -1.3), (.38, -.4), (1.3, -.4), (.6, .25), (.85, 1.2), (0, .65), (-.85, 1.2), (-.6, .25), (-1.3, -.4), (-.38, -.4)]
    return path("M" + "L".join(f"{cx+x*r} {cy+y*r}" for x, y in pts) + "z", fill, sw=2)


@art(H + "plan-wall")
def _(w, h):
    b = rect(2, 2, w - 4, h - 4, CARD, r=6) + text(w - 32, h / 2 + 5, "شنبه", 15)
    return b + "".join(shape(k, x, h / 2, 9, c) for k, x, c in [("circle", 78, ORANGE), ("square", 48, TURQ), ("triangle", 18, JADE)])


@art(H + "bag-open")
def _(w, h):
    return (path(f"M{w*.3} 26q0 -34 {w*.2} -22q{w*.2} -12 {w*.2} 22", stroke=INK, sw=8) +
            rect(4, 14, w - 8, h - 18, "#8C3426", r=30) + rect(14, 24, w - 28, h - 40, "#5E2318", r=22))


art(H + "desk-wood")(lambda w, h: rect(2, 2, w - 4, h - 4, WOOD, r=10) + line(10, 22, w - 10, 20, WOOD_D, 2) + line(10, h - 18, w - 10, h - 20, WOOD_D, 2))
for k, c in [("circle", TEAL), ("star", INK), ("square", JADE), ("heart", "#8C3426"), ("triangle", ORANGE)]:
    art(f"{H}book-{k}-item")(lambda w, h, k=k, c=c: rect(5, 2, w - 10, h - 4, c, r=4) + rect(w - 16, 4, 7, h - 8, CARD, r=1, sw=1.5) + shape(k, w / 2 - 4, h / 2, 12, CARD))
art(H + "melon-item")(lambda w, h: ell(w / 2, h / 2, w / 2 - 4, h / 2 - 4, JADE) + "".join(path(f"M{x} 8q-8 {h/2-8} 0 {h-16}", stroke="#1F5A40", sw=3) for x in (w * .3, w * .72)) + face(w / 2, h / 2, .8, "grin"))
