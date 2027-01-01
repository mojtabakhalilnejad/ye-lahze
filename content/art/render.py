#!/usr/bin/env python3
"""Draws every sample sprite into content/pack/sprites/*.webp.

    python3 content/art/render.py /path/to/Vazirmatn-Bold.ttf

Needs node with Playwright's Chromium, and Pillow. The font is Vazirmatn 33.0.3
(OFL 1.1, hash in docs/DESIGN.md); it is only rasterised here, not shipped.
Run content/tool/build.py afterwards to record the new hashes.
"""
import base64
import pathlib
import subprocess
import sys
import tempfile

from PIL import Image

ART = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ART))
sys.dont_write_bytecode = True

import draw  # noqa: E402


def main():
    font = base64.b64encode(pathlib.Path(sys.argv[1]).read_bytes()).decode()
    out = ART.parent / "pack" / "sprites"
    out.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory() as svg_dir, tempfile.TemporaryDirectory() as png_dir:
        for name, (w, h, body) in draw.SPRITES.items():
            style = f"<style>@font-face{{font-family:VZ;src:url(data:font/ttf;base64,{font})}}</style>" \
                if "<text" in body else ""
            pathlib.Path(svg_dir, f"{name}.svg").write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
                f'viewBox="0 0 {w} {h}">{style}{body}</svg>', "utf-8")
        subprocess.run(["node", str(ART / "render.js"), svg_dir, png_dir], check=True)
        for png in pathlib.Path(png_dir).glob("*.png"):
            Image.open(png).save(out / f"{png.stem}.webp", "WEBP", lossless=True, method=6)
    print(len(draw.SPRITES), "sprites")


if __name__ == "__main__":
    main()
