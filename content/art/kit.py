"""Drawing kit for the sample art. Units are dp on the 320x400 reference scene.

Palette and line weight follow docs/DESIGN.md: 2.5dp ink outlines, round
corners, flat shadows, a face made of brows and a mouth.
"""
PAPER, CARD, INK = "#F3E7CC", "#FFF9EA", "#2E2A26"
ORANGE, TURQ, TEAL = "#E98A2B", "#1E9AA0", "#0F6A70"
JADE, BRICK = "#2F7D5B", "#A8432F"
CREAM, WOOD, WOOD_D = "#FFF3D6", "#C08A55", "#8E5F38"
GREY, GREY_D, SKY = "#C9C3B4", "#8A857A", "#BFE3E0"
SKIN, YELLOW, PINK, WHITE = "#F2C396", "#F4C84A", "#E99A8E", "#FFFFFF"
LW = 2.5


def _a(fill, stroke, sw, extra=""):
    s = f'fill="{fill}"'
    if stroke:
        s += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'
    return f"{s} {extra}"


def rect(x, y, w, h, fill, r=4, stroke=INK, sw=LW, extra=""):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" {_a(fill, stroke, sw, extra)}/>'


def ell(cx, cy, rx, ry, fill, stroke=INK, sw=LW, extra=""):
    return f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" {_a(fill, stroke, sw, extra)}/>'


def circ(cx, cy, r, fill, stroke=INK, sw=LW, extra=""):
    return ell(cx, cy, r, r, fill, stroke, sw, extra)


def path(d, fill="none", stroke=INK, sw=LW, extra=""):
    return f'<path d="{d}" {_a(fill, stroke, sw, extra)}/>'


def line(x1, y1, x2, y2, stroke=INK, sw=LW, extra=""):
    return path(f"M{x1} {y1}L{x2} {y2}", "none", stroke, sw, extra)


def text(x, y, s, size, fill=INK):
    return (f'<text x="{x}" y="{y}" font-family="VZ" font-size="{size}" fill="{fill}" '
            f'text-anchor="middle" direction="rtl">{s}</text>')


def shadow(cx, cy, rx, ry=4):
    return ell(cx, cy, rx, ry, INK, None, 0, 'opacity="0.18"')


def group(body, transform):
    return f'<g transform="{transform}">{body}</g>'


def face(cx, cy, s=1.0, mood="happy"):
    """Eyes, brows and mouth; about 24s wide."""
    out = []
    ex, ey = 6 * s, cy - 3 * s
    for side in (-1, 1):
        x = cx + side * ex
        if mood == "sleep":
            out.append(path(f"M{x-3*s} {ey}q{3*s} {3*s} {6*s} 0", sw=2))
        elif mood == "squint":
            out.append(line(x - 3 * s, ey + side * 1.5 * s, x + 3 * s, ey - side * 1.5 * s))
        else:
            look = 1.2 * s if mood == "peek" else 0
            out.append(circ(x + look, ey, 2 * s, INK, None))
        if mood == "sulk":
            out.append(line(x - 3.5 * s, ey - (7 if side < 0 else 4) * s, x + 3.5 * s, ey - (4 if side < 0 else 7) * s, sw=2))
        elif mood in ("worry", "peek"):
            out.append(line(x - 3.5 * s, ey - (4 if side < 0 else 7) * s, x + 3.5 * s, ey - (7 if side < 0 else 4) * s, sw=2))
        else:
            out.append(path(f"M{x-3.5*s} {ey-5*s}q{3.5*s} {-3*s} {7*s} 0", sw=2))
    my = cy + 6 * s
    if mood in ("happy", "peek"):
        out.append(path(f"M{cx-5*s} {my}q{5*s} {6*s} {10*s} 0", sw=2))
    elif mood == "grin":
        out.append(path(f"M{cx-7*s} {my-1}q{7*s} {12*s} {14*s} 0z", BRICK, sw=2))
    elif mood in ("oh", "sleep"):
        out.append(ell(cx, my + 2 * s, 3 * s, 3.5 * s, BRICK, sw=2))
    else:  # sulk, worry, squint, flat
        out.append(path(f"M{cx-5*s} {my+3*s}q{5*s} {-5*s} {10*s} 0", sw=2))
    return "".join(out)
