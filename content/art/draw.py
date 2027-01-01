#!/usr/bin/env python3
"""Original art for the 8 sample stages, written as SVG.

    python3 content/art/draw.py OUT_DIR     # one .svg per sprite

render.sh turns them into content/pack/sprites/*.webp. Every shape here is our
own drawing; nothing is traced or taken from another product.
"""
import json
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from kit import *  # noqa: E402,F403

SPRITES = {}  # id -> (width dp, height dp, svg body)


def sprite(name, wf, hf):
    """`wf`, `hf` are the object's size as fractions of the scene."""
    def register(fn):
        w, h = round(wf * 320, 2), round(hf * 400, 2)
        SPRITES[name] = (w, h, fn(w, h))
        return fn
    return register


def _sizes():
    """Sprite id -> size in dp of the first object state that uses it."""
    out = {}
    for f in sorted((pathlib.Path(__file__).resolve().parent.parent / "pack/stages").glob("*.json")):
        for o in json.loads(f.read_bytes())["objects"]:
            for st in o["states"].values():
                if "sprite" in st:
                    r = st.get("rect", o["rect"])
                    out.setdefault(st["sprite"], (round(r["w"] * 320, 2), round(r["h"] * 400, 2)))
    return out


SIZES = _sizes()


def art(name):
    """Like `sprite`, with the size taken from the stage that uses the id."""
    def register(fn):
        w, h = SIZES[name]
        SPRITES[name] = (w, h, fn(w, h))
        return fn
    return register


sys.modules.setdefault("draw", sys.modules[__name__])
import home  # noqa: E402,F401
import outside  # noqa: E402,F401
import party  # noqa: E402,F401
import people  # noqa: E402,F401
import rooms  # noqa: E402,F401
import school  # noqa: E402,F401
import street  # noqa: E402,F401
import feast  # noqa: E402,F401
import road  # noqa: E402,F401
