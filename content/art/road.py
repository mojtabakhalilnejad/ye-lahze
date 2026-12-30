"""Stages 25, 26, 28, 29, 30 and the pegs of 27 are in outside.py."""
from draw import art
from kit import *
from people import person

R_ = "travel-roof-rack-"


@art(R_ + "rack-car")
def _(w, h):
    b = shadow(w / 2, h - 4, w * .45) + path(f"M20 {h-22}v-34q6 -10 34 -10h{w-108}q28 0 34 10v34z", TEAL)
    b += circ(64, h - 20, 17, INK) + circ(w - 64, h - 20, 17, INK) + face(w / 2, h - 42, .9, "happy")
    b += line(14, h - 74, w - 14, h - 74, GREY_D, 7) + line(40, h - 74, 44, h - 64, GREY_D, 5) + line(w - 40, h - 74, w - 44, h - 64, GREY_D, 5)
    return b + line(14, h - 90, 14, h - 74, GREY_D, 6) + line(w - 14, h - 90, w - 14, h - 74, GREY_D, 6)


def tag(cx, cy, s, size=15):
    return rect(cx - 17, cy - 11, 34, 22, CARD, r=5, sw=2) + text(cx, cy + 6, s, size)


@art(R_ + "melon-item")
def _(w, h):
    b = ell(w / 2, h / 2, w / 2 - 3, h / 2 - 8, JADE) + "".join(path(f"M{x} 14q-8 {h/2-14} 0 {h-28}", stroke="#1F5A40", sw=3) for x in (18, w - 16))
    return b + rect(5, h * .5, w - 10, 30, CARD, r=4, sw=2) + text(w / 2, h * .5 + 12, "رو من", 11) + text(w / 2, h * .5 + 26, "نذار!", 12) + face(w / 2, h * .34, .8, "worry")


art(R_ + "case-item")(lambda w, h: path(f"M22 18q0 -14 12 -14t12 14", sw=5) + rect(3, 16, w - 6, h - 22, BRICK, r=8) + tag(w / 2, h * .62, "۲۰") + face(w / 2, h * .38, .8, "flat"))
art(R_ + "blanket-item")(lambda w, h: ell(w / 2, h / 2 + 6, w / 2 - 3, h / 2 - 14, PINK) + path(f"M{w/2} 20l-12 -14M{w/2} 20l12 -14", sw=6) + tag(w / 2, h * .68, "۴") + face(w / 2, h * .45, .8, "happy"))
art(R_ + "icebox-item")(lambda w, h: rect(3, 22, w - 6, h - 28, TURQ, r=8) + rect(1, 14, w - 2, 16, CARD, r=6) + tag(w / 2, h * .68, "۱۲") + face(w / 2, h * .46, .8, "happy"))

def load(w, h, fill, label):
    """The same load seen lying on the rack: low and wide, with its tag."""
    x, bw = 8, w - 16
    b = rect(x, 3, bw, h - 6, fill, r=14) + rect(w / 2 - 42, h / 2 - 11, 84, 22, CARD, r=5, sw=2) + text(w / 2, h / 2 + 6, label, 14)
    return b + face(w * .2, h / 2, .7, "happy")


art(R_ + "melon-flat")(lambda w, h: load(w, h, JADE, "رو من نذار!"))
art(R_ + "case-flat")(lambda w, h: load(w, h, BRICK, "۲۰"))
art(R_ + "blanket-flat")(lambda w, h: load(w, h, PINK, "۴"))
art(R_ + "icebox-flat")(lambda w, h: load(w, h, TURQ, "۱۲"))

P = "travel-picnic-"


@art(P + "stream-water")
def _(w, h):
    b = path(f"M8 0q-10 {h/4} 2 {h/2}t-2 {h/2}h{w-16}q12 -{h/4} 0 -{h/2}t2 -{h/2}z", SKY)
    return b + "".join(path(f"M{20+(i%2)*22} {20+i*34}q10 -6 20 0t20 0", stroke=TEAL, sw=2) for i in range(8))


def stones(w, h):
    return ell(10, h / 2, 9, 17, GREY) + ell(w - 10, h / 2, 9, 17, GREY)


art(P + "gap-open")(stones)
art(P + "gap-bridged")(lambda w, h: stones(w, h) + rect(3, h / 2 - 12, w - 6, 24, "#C9A06A", r=4) + line(12, h / 2, w - 12, h / 2, WOOD_D, 2))
art(P + "far-grass")(lambda w, h: rect(2, 2, w - 4, h - 4, "#A9C98F", r=20) + "".join(path(f"M{x} {y}l4 -10l4 10l4 -8", stroke=JADE, sw=2) for x, y in [(14, 30), (56, 52), (24, 130), (60, 146)]))


def football(w, h):
    return shadow(w / 2, h - 5, 22) + circ(w / 2, h / 2 - 2, 26, ORANGE) + path(f"M{w/2-24} {h/2-12}q24 12 48 0", stroke=CARD, sw=3) + face(w / 2, h / 2 + 4, .8, "happy")


art(P + "ball-here")(football)
art(P + "ball-there")(football)


def cardboard(w, h):
    return rect(3, 10, w - 6, h - 22, "#C9A06A", r=4) + line(10, h / 2 - 1, w - 10, h / 2 - 1, WOOD_D, 2, 'stroke-dasharray="7 5"')


art(P + "long-flat")(cardboard)
art(P + "short-flat")(cardboard)

H_ = "travel-phone-"


@art(H_ + "box-phone")
def _(w, h):
    b = shadow(w / 2, h - 3, w * .45) + rect(3, 3, w - 6, h - 8, YELLOW, r=18) + rect(16, h - 40, w - 32, 22, GREY_D, r=6)
    return b + text(w / 2, h - 58, "تلفن عمومی", 18)


art(H_ + "note-paper")(lambda w, h: rect(6, 4, w - 12, h - 10, WHITE, r=3, extra=f'transform="rotate(-4 {w/2} {h/2})"') + text(w / 2, 24, "خونه", 13) + text(w / 2, 43, "۵۵۲۱۷", 15))
art(H_ + "cradle-empty")(lambda w, h: rect(8, h - 24, w - 16, 14, GREY_D, r=6) + rect(16, 12, 14, h - 28, GREY, r=5) + rect(w - 30, 12, 14, h - 28, GREY, r=5))


def dial(w, h, done):
    cx, cy = w / 2, h / 2
    b = circ(cx, cy, 42, CARD) + circ(cx, cy, 14, JADE if done else GREY)
    import math
    for i in range(10):
        a = -.3 + i * .55
        b += circ(cx + 29 * math.cos(a), cy + 29 * math.sin(a), 6, GREY_D, sw=1.5)
    return b + (face(cx, cy, .45, "grin") if done else "")


art(H_ + "dial-idle")(lambda w, h: dial(w, h, False))
art(H_ + "dial-done")(lambda w, h: dial(w, h, True))


def handset(w, h):
    cy = h / 2
    return path(f"M14 {cy+8}q0 -22 18 -18h{w-64}q18 -4 18 18v10h-24v-12h-{w-76}v12H14z", BRICK)


art(H_ + "handset-hanging")(lambda w, h: handset(w, h) + rect(w / 2 - 38, h - 17, 76, 16, CARD, r=8, sw=1.5) + text(w / 2, h - 5, "بوق... بوق...", 13))
art(H_ + "handset-onhook")(handset)
art(H_ + "handset-lifted")(lambda w, h: handset(w, h) + path(f"M{w-8} 14q8 10 0 22", stroke=JADE, sw=3))

M = "travel-folding-map-"


def paper(x, w, h):
    return rect(x, 4, w, h - 8, "#F7EED2", r=6)


def road(d):
    return path(d, stroke=INK, sw=15) + path(d, stroke=GREY_D, sw=11) + path(d, stroke=CARD, sw=2, extra='stroke-dasharray="7 7"')


@art(M + "map-flat")
def _(w, h):
    b = paper(3, w - 6, h)
    b += "".join(line(x, 8, x, h - 8, GREY_D, 2, 'stroke-dasharray="6 6"') for x in (w * .33, w * .67))
    b += road(f"M74 132C110 132 80 40 154 40S190 210 {w-76} 210") + path(f"M{w*.3} 200q20 -16 40 0", stroke=TEAL, sw=3)
    return b + text(w / 2, h - 18, "راه شمال", 15, GREY_D)


@art(M + "map-folded")
def _(w, h):
    b = paper(w * .24, w * .52, h) + line(w * .5, 8, w * .5, h - 8, GREY_D, 2)
    b += road(f"M{w*.26} 132H{w*.74}")
    return b + face(w / 2, 70, 1.4, "grin")


def flap(w, h, label, road_y, flip, end):
    # The flaps sit 80 dp below the top of the map, so road heights are relative to that.
    b = rect(2, 2, w - 4, h - 4, "#EFE2BC", r=5)
    b += road(f"M6 {road_y}H{w-6}")
    t = text(w / 2, h - 12, label, 13)
    if flip:
        t = group(t, f"rotate(180 {w/2} {h-17})")
    return b + t + end(w)


art(M + "left-open")(lambda w, h: flap(w, h, "خونه", 66, False, lambda w: path("M14 40l14 -12l14 12v12H14z", BRICK, sw=2)))
art(M + "right-straight")(lambda w, h: flap(w, h, "دریا", 66, False, lambda w: path(f"M{w-44} 40q7 -10 14 0t14 0", stroke=TEAL, sw=4)))
art(M + "right-upside")(lambda w, h: flap(w, h, "دریا", 24, True, lambda w: path(f"M{w-44} 56q7 10 14 0t14 0", stroke=TEAL, sw=4)))


def cup(w, h):
    return ell(w / 2, h - 9, 24, 7, CARD) + path(f"M{w/2-13} 8q5 14 0 24q0 10 6 14h14q6 -4 6 -14q-5 -10 0 -24z", BRICK)


art(M + "cup-on-map")(cup)
art(M + "cup-aside")(cup)
art(M + "car-waiting")(lambda w, h: path(f"M6 {h-20}v-14l16 -4l10 -18h26l10 18l9 4v14z", BRICK) + circ(22, h - 18, 9, INK) + circ(w - 22, h - 18, 9, INK) + face(w / 2, h - 30, .6, "happy"))
art(M + "tray-empty")(lambda w, h: ell(w / 2, h / 2, w / 2 - 4, h / 2 - 18, GREY) + ell(w / 2, h / 2, w / 2 - 14, h / 2 - 28, "none", CARD, 3))

S = "travel-souvenir-photo-"


def group_photo(w, h, five):
    xs = [28, 68, 108, 146, 182]
    b = "".join(ell(x, h - 12, 20, 7, INK, None, 0, 'opacity="0.28"') for x in xs)
    looks = [(108, TEAL), (132, PINK), (96, ORANGE), (120, JADE), (128, BRICK)]
    for i, (x, (tall, c)) in enumerate(zip(xs, looks)):
        if i < 4 or five:
            b += person(x, h - 14, tall, c, "grin")
    return b


art(S + "group-four")(lambda w, h: group_photo(w, h, False))
art(S + "group-five")(lambda w, h: group_photo(w, h, True))


def photographer(w, h, holding):
    b = person(w / 2, h - 4, 108, BRICK, "happy", arms="down")
    if holding:
        b += rect(w / 2 - 14, h - 52, 28, 18, INK, r=4) + circ(w / 2, h - 43, 5, GREY)
    return b


art(S + "shutter-holding")(lambda w, h: photographer(w, h, True))
art(S + "shutter-free")(lambda w, h: photographer(w, h, False))
art(S + "icebox-box")(lambda w, h: shadow(w / 2, h - 3, 42) + rect(8, 20, w - 16, h - 24, TURQ, r=8) + rect(5, 10, w - 10, 16, CARD, r=6) + face(w / 2, h * .62, .9, "happy"))
art(S + "melon-here")(lambda w, h: shadow(w / 2, h - 5, 28) + ell(w / 2, h / 2, 34, 28, JADE) + "".join(path(f"M{x} 14q-8 22 0 44", stroke="#1F5A40", sw=3) for x in (24, 56)) + face(w / 2, h / 2, .9, "grin"))


def camera(w, h, ticking):
    b = rect(16, 4, 20, 10, GREY_D, r=3) + rect(5, 11, w - 10, h - 15, INK, r=8) + circ(w / 2, h / 2 + 4, 15, GREY) + circ(w / 2, h / 2 + 4, 8, TEAL)
    return b + circ(w - 15, 21, 4.5, BRICK if ticking else CARD, sw=1.5) + (path(f"M{w-6} 6l5 -5M{w-16} 7v-6", stroke=BRICK, sw=2) if ticking else "")


art(S + "camera-camera")(lambda w, h: camera(w, h, False))
art(S + "camera-ticking")(lambda w, h: camera(w, h, True))
