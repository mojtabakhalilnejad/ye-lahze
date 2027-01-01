"""Stages 13, 14, 17 and 18."""
from draw import art
from kit import *
from people import glasses, mustache, person

B = "alley-double-ball-"


def ball(cx, cy, r, fill, mood):
    return circ(cx, cy, r, fill) + path(f"M{cx-r*.9} {cy-r*.35}q{r*.9} {r*.45} {r*1.8} 0", stroke=CARD, sw=3) + face(cx, cy + r * .2, r / 34, mood)


@art(B + "chalk-drawing")
def _(w, h):
    cx, cy = w / 2, h / 2
    b = rect(2, 2, w - 4, h - 4, "#8E8376", r=6)
    b += path(f"M{cx-48} {cy}a48 48 0 1 0 96 0a48 48 0 1 0 -96 0", stroke=WHITE, sw=4)
    b += path(f"M{cx-32} {cy}a32 32 0 1 0 64 0a32 32 0 1 0 -64 0", stroke=WHITE, sw=4)
    return b + path(f"M{cx} {cy-48}L{cx+14} {cy}L{cx} {cy+48}", stroke="#8E8376", sw=14)


def wind(w, h, tired):
    cx, cy = w * .6, h / 2
    b = ell(cx, cy, 34, 30, SKY) + ell(cx - 26, cy + 8, 20, 17, SKY) + ell(cx + 18, cy - 14, 22, 18, SKY)
    b += face(cx, cy, 1.1, "sulk" if tired else "oh")
    if tired:
        b += path(f"M{cx+30} {cy-6}q8 10 0 13q-8 -3 0 -13z", WHITE, sw=1.8)
    else:
        b += "".join(path(f"M{cx-48} {y}q-20 -6 -{int(w*.3)} 0", stroke=TEAL, sw=3) for y in (cy - 8, cy + 8, cy + 24))
    return b


art(B + "wind-blowing")(lambda w, h: wind(w, h, False))
art(B + "wind-tired")(lambda w, h: wind(w, h, True))
art(B + "good-light")(lambda w, h: shadow(w / 2, h - 5, 24) + ball(w / 2, h / 2 - 6, 36, ORANGE, "worry") +
                      path(f"M4 {h*.3}h14M2 {h*.5}h12", stroke=GREY_D, sw=2.5))
art(B + "good-double")(lambda w, h: shadow(w / 2, h - 5, 36) + circ(w / 2, h / 2, 44, BRICK) + ball(w / 2, h / 2, 36, ORANGE, "grin"))
art(B + "torn-flat")(lambda w, h: ball(w / 2, h / 2, 33, BRICK, "sulk") + ell(w * .68, h * .36, 4, 3, INK))
art(B + "torn-cut")(lambda w, h: ball(w / 2, h / 2, 33, BRICK, "oh") + path(f"M{w*.42} 4L{w*.5} {h*.52}L{w*.6} 4z", PAPER, sw=3))
art(B + "scissors-idle")(lambda w, h: line(18, 14, w - 8, h - 16, GREY_D, 7) + line(18, h - 14, w - 8, 16, GREY_D, 7) +
                         circ(14, 12, 9, "none", BRICK, 6) + circ(14, h - 12, 9, "none", BRICK, 6) + circ(w * .53, h / 2, 3, INK, None))
art(B + "stone-idle")(lambda w, h: shadow(w / 2, h - 5, 24) + path(f"M8 {h-8}q-2 -26 18 -32q24 -6 30 14q6 18 -6 18z", GREY))

G = "alley-small-goal-"


@art(G + "steps-prints")
def _(w, h):
    def foot(x, y):
        return ell(x, y, 9, 5.5, GREY_D, None) + circ(x + 12, y, 3.5, GREY_D, None)
    # Four strides inside the left goal, two inside the right one.
    return "".join(foot(24 + i * 40, 14 + (i % 2) * 18) for i in range(4)) + "".join(foot(196 + i * 34, 14 + (i % 2) * 18) for i in range(2))


art(G + "keeper-waiting")(lambda w, h: person(w / 2, h - 4, 92, JADE, "squint", arms="open"))
art(G + "wall-brick")(lambda w, h: rect(2, 2, w - 4, h - 4, "#C9896B", r=3) + "".join(line(2, y, w - 2, y, sw=1.2) + line(w * (.35 if (y // 18) % 2 else .65), y, w * (.35 if (y // 18) % 2 else .65), min(y + 18, h - 2), sw=1.2) for y in range(2, int(h) - 4, 18)))


def brick(w, h, mood):
    return rect(4, 8, w - 8, h - 14, "#C9896B", r=4) + face(w / 2, h / 2 + 2, .65, mood)


art(G + "right-fixed")(lambda w, h: brick(w, h, "flat"))
art(G + "brick-brick")(lambda w, h: brick(w, h, "happy"))
art(G + "post-stone")(lambda w, h: shadow(w / 2, h - 3, 11) + rect(4, 6, w - 8, h - 10, GREY, r=9))
for n, dots in [("four", 4), ("three", 3), ("two", 2)]:
    art(f"{G}mark-{n}-chalk")(lambda w, h, dots=dots: rect(3, 7, w - 6, h - 12, "none", r=4, stroke=GREY_D, sw=2, extra='stroke-dasharray="5 4"'))


@art(G + "cat-asleep")
def _(w, h):
    cx, cy = w / 2, h - 28
    b = ell(cx, cy + 10, 25, 16, ORANGE)
    b += path(f"M{cx-20} {cy-14}l2 -15l11 9M{cx+20} {cy-14}l-2 -15l-11 9", ORANGE)
    return b + circ(cx, cy - 7, 18, ORANGE) + face(cx, cy - 7, 1.0, "sleep")


Q = "alley-bread-queue-"


@art(Q + "counter-open")
def _(w, h):
    b = rect(2, 30, w - 4, h - 32, WOOD, r=4) + rect(0, 22, w, 12, WOOD_D, r=3)
    return b + "".join(ell(w / 2, y, 22, 6, "#E0B15F") for y in (20, 12, 5)) + text(w / 2, h - 30, "نان", 20, CARD)


art(Q + "fifth-waiting")(lambda w, h: rect(4, 4, w - 8, h - 8, SKY, r=8) + person(w / 2, h + 8, 76, PINK, "peek"))


def queued(w, h, lines, shirt, extra):
    b = rect(1, 2, w - 2, 42, WHITE, r=10, sw=2) + path(f"M{w/2-6} 43l6 10l6 -10", WHITE, sw=2)
    for i, s in enumerate(lines):
        b += text(w / 2, 19 + i * 17 if len(lines) == 2 else 28, s, 11.5)
    return b + person(w / 2, h - 3, 100, shirt, "happy") + extra(w / 2, h - 3 - 100 + 20, h)


art(Q + "first-person")(lambda w, h: queued(w, h, ["من اولم"], TURQ, lambda cx, y, hh: rect(cx + 6, hh - 46, 19, 18, YELLOW, r=4) + path(f"M{cx+9} {hh-46}q7 -14 13 0", sw=2)))
art(Q + "glasses-person")(lambda w, h: queued(w, h, ["فقط نون", "می‌خوام"], JADE, lambda cx, y, hh: glasses(cx, y, 1.0)))
art(Q + "after-person")(lambda w, h: queued(w, h, ["من بعد از", "عینکی‌ام"], ORANGE, lambda cx, y, hh: circ(cx - 11, hh - 14, 10, "none", INK, 3) + circ(cx + 12, hh - 14, 10, "none", INK, 3) + path(f"M{cx-11} {hh-14}l9 -14l14 14M{cx-2} {hh-28}h9", sw=2.5)))
art(Q + "last-person")(lambda w, h: queued(w, h, ["پشت من", "کسی نیست"], GREY_D, lambda cx, y, hh: path(f"M{cx+20} {hh-4}V{hh-48}q0 -8 -8 -6", sw=4) + mustache(cx, y + 6, .8)))

C = "alley-push-car-"
art(C + "front-zone-road")(lambda w, h: rect(3, 3, w - 6, h - 6, "none", r=14, stroke=GREY_D, sw=2, extra='stroke-dasharray="8 8"') + text(w / 2, 28, "جلو", 18, GREY_D))
art(C + "rear-zone-road")(lambda w, h: rect(3, 3, w - 6, h - 6, "none", r=14, stroke=GREY_D, sw=2, extra='stroke-dasharray="8 8"') + text(w / 2, 28, "عقب", 18, GREY_D))


def car(w, h, going):
    b = shadow(w / 2, h - 6, w * .45)
    b += path(f"M6 {h-20}v-26q4 -8 20 -10l22 -30q4 -6 12 -6h34q10 0 14 8l8 28q8 4 8 14v22z", BRICK)
    b += path(f"M38 {h-56}l16 -23h20v23zM80 {h-79}h14q6 0 8 6l5 17h-27z", SKY, sw=2)
    b += circ(10, h - 36, 5, YELLOW) + circ(32, h - 18, 13, INK) + circ(w - 32, h - 18, 13, INK) + circ(32, h - 18, 5, GREY) + circ(w - 32, h - 18, 5, GREY)
    if going:
        b += "".join(path(f"M{w-2} {y}h-12", stroke=GREY_D, sw=3) for y in (30, 46, 62))
    return b + face(w * .52, h - 36, .8, "grin" if going else "sulk")


art(C + "car-stuck")(lambda w, h: car(w, h, False))
art(C + "car-going")(lambda w, h: car(w, h, True))
art(C + "driver-asleep")(lambda w, h: circ(w / 2, h / 2 + 4, 17, SKIN) + face(w / 2, h / 2 + 6, .9, "sleep") + text(w - 9, 14, "z", 14))
for k, shirt, deco in [("front-one", TEAL, "mustache"), ("front-two", JADE, "hat"), ("rear-one", ORANGE, "glasses"), ("rear-two", PINK, "ball")]:
    def pusher(w, h, side, shirt=shirt, deco=deco):
        d = "right" if side == "front" else "left"
        cx = w * (.38 if side == "front" else .62)
        y = h - 3 - 74 + 15
        extra = {"mustache": mustache(cx, y + 6, .65), "glasses": glasses(cx, y, .72),
                 "hat": rect(cx - 13, y - 18, 26, 9, BRICK, r=4), "ball": circ(cx, h - 10, 8, YELLOW)}[deco]
        arrow = (f"M{w-22} 8h14l-6 -5m6 5l-6 5" if side == "front" else f"M22 8h-14l6 -5m-6 5l6 5")
        return person(cx, h - 3, 74, shirt, "squint", arms=d, extra=extra) + path(arrow, stroke=BRICK, sw=3)
    for side in ("front", "rear"):
        art(f"{C}{k}-{side}")(lambda w, h, f=pusher, side=side: f(w, h, side))
