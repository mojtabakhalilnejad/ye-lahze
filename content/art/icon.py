#!/usr/bin/env python3
"""Draws the launcher icon and the store pictures. Nothing here shows an answer.

    python3 content/art/icon.py FONT_DIR res
        writes the launcher icon into app/android/app/src/main/res
    python3 content/art/icon.py FONT_DIR store SCREENS_DIR OUT_DIR
        writes the store icon, the banner and captioned screenshots; SCREENS_DIR
        is the output of `content/app/build.sh DIR --screens`, of which only
        opening positions are used

Needs node with Playwright's Chromium, like render.py. FONT_DIR is app/assets/fonts.
"""
import base64
import pathlib
import subprocess
import sys

ART = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(ART))
sys.dont_write_bytecode = True

from kit import *  # noqa: E402,F403

RES = ART.parents[1] / "app/android/app/src/main/res"
SHOTS = [
    ("home-snowy-tv", "هر چی فکر کردی جوابشه،", "یه لحظه دیگه فکر کن!"),
    ("home", "۳۰ معمای تصویری", "خونه، مدرسه، کوچه، مهمونی، سفر"),
    ("school-last-bell", "هر مرحله یه شوخی،", "هر شوخی یه منطق"),
    ("travel-roof-rack", "لمس کن، بکش، بچرخون", "نشونه‌ها همیشه توی صحنه‌ان"),
    ("party-tea", "گیر کردی؟", "راهنما رایگانه، رد کردن هم آزاده"),
    ("alley-kite", "بدون اینترنت، بدون تبلیغ", "بدون پرداخت و ثبت‌نام"),
]


def tv():
    """A puzzled television inside the 66dp safe circle of a 108dp icon."""
    return "".join([
        line(54, 35, 44, 24, sw=3), line(54, 35, 64, 24, sw=3),
        circ(44, 24, 2.6, ORANGE), circ(64, 24, 2.6, ORANGE),
        line(40, 75, 37, 81, sw=3.5), line(68, 75, 71, 81, sw=3.5),
        rect(28, 35, 52, 41, WOOD, 8, sw=3),
        rect(33, 40, 42, 31, CARD, 7, sw=3),
        circ(46, 54, 3, INK, None), circ(62, 54, 3, INK, None),
        path("M41 48Q46 44 50 47", sw=2.8), path("M58 49L67 49", sw=2.8),
        path("M49 63Q55 60 60 64", sw=2.8),
    ])


def svg(w, h, body, box=None):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="{box or f"0 0 {w} {h}"}">{body}</svg>')


def css(fonts):
    def data(n):
        return base64.b64encode((fonts / n).read_bytes()).decode()
    return "".join(
        f"@font-face{{font-family:VZ;font-weight:{w};src:url(data:font/ttf;base64,{data(f'Vazirmatn-{n}.ttf')})}}"
        for w, n in ((400, "Regular"), (700, "Bold"))) + (
        "html,body{margin:0}body{font-family:VZ;direction:rtl;color:#2E2A26}svg{display:block}"
        ".page{position:relative;overflow:hidden;background:#F3E7CC;text-align:center}")


def shoot(jobs, fonts):
    js = """const{chromium}=require('playwright');(async()=>{let s='';for await(const c of process.stdin)s+=c;
const{css,jobs}=JSON.parse(s);const b=await chromium.launch();const p=await b.newPage();
for(const[out,w,h,html]of jobs){await p.setViewportSize({width:w,height:h});
await p.setContent(`<style>${css}</style>${html}`);await p.evaluate(()=>document.fonts.ready);
await p.screenshot({path:out,omitBackground:true});}await b.close();})();"""
    import json
    subprocess.run(["node", "-e", js], input=json.dumps({"css": css(fonts), "jobs": jobs}),
                   text=True, check=True)


def launcher():
    jobs = []
    for name, k in (("mdpi", 1), ("hdpi", 1.5), ("xhdpi", 2), ("xxhdpi", 3), ("xxxhdpi", 4)):
        d = RES / f"mipmap-{name}"
        n = int(108 * k)
        jobs.append([str(d / "ic_launcher_foreground.png"), n, n, svg(n, n, tv(), "0 0 108 108")])
        n = int(48 * k)
        # Android 7 has no adaptive icons and shows this one as it is.
        jobs.append([str(d / "ic_launcher.png"), n, n,
                     svg(n, n, circ(54, 54, 37, TURQ, None) + tv(), "17 17 74 74")])
    return jobs


def store(screens, out):
    out.mkdir(parents=True, exist_ok=True)
    jobs = [[str(out / "icon-512.png"), 512, 512,
             svg(512, 512, rect(0, 0, 108, 108, TURQ, 0, None) + tv(), "15 15 78 78")]]
    jobs.append([str(out / "banner-1024x500.png"), 1024, 500,
                 '<div class="page" style="width:1024px;height:500px;background:#1E9AA0">'
                 f'<div style="position:absolute;left:30px;top:10px">{svg(480, 480, tv(), "18 16 72 72")}</div>'
                 '<div style="position:absolute;right:60px;top:130px;width:430px;color:#FFF9EA">'
                 '<div style="font-size:92px;font-weight:700;line-height:1.3">یه لحظه!</div>'
                 '<div style="font-size:33px;font-weight:700;line-height:1.7">معماهای تصویری بامزه</div>'
                 '</div></div>'])
    for i, (name, top, below) in enumerate(SHOTS, 1):
        file = "home.png" if name == "home" else f"{name}-start.png"
        img = base64.b64encode((screens / file).read_bytes()).decode()
        ground = (TURQ, JADE, BRICK)[(i - 1) % 3]
        jobs.append([str(out / f"screenshot-{i}.png"), 1080, 1920,
                     f'<div class="page" style="width:1080px;height:1920px;background:{ground};color:#FFF9EA">'
                     f'<div style="font-size:66px;font-weight:700;padding-top:70px;line-height:1.5">{top}</div>'
                     f'<div style="font-size:48px;line-height:1.5">{below}</div>'
                     f'<img src="data:image/png;base64,{img}" style="margin-top:60px;width:760px;height:1520px;'
                     'border:12px solid #2E2A26;border-radius:56px"></div>'])
    return jobs


def main():
    fonts = pathlib.Path(sys.argv[1])
    if sys.argv[2] == "res":
        jobs = launcher()
    else:
        jobs = store(pathlib.Path(sys.argv[3]), pathlib.Path(sys.argv[4]))
    shoot(jobs, fonts)
    print(len(jobs), "pictures")


if __name__ == "__main__":
    main()
