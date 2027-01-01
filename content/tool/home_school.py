"""Stages 2-4 and 7-12."""
from itertools import permutations

from dsl import *

# 2
s = Stage("home-remote", "home", 3, "spatial", "کنترل قهر", "کنترل کار نمی‌کنه. آشتیش بده.")
s.obj("remote", 0, R(0.1, 0.34, 0.8, 0.44), {
    "sulk": S("کنترل با جاباتری باز، دست‌به‌سینه؛ علامت‌های + و − داخلش حک شده"),
    "happy": S("کنترل خندان است")})
s.obj("cat", 1, R(0.68, 0.06, 0.26, 0.2), {"sleep": S("گربه روی طاقچه چرت می‌زند")})
for oid, y, pos, name in [("battery-top", 0.4, "بالایی", "top"), ("battery-bottom", 0.58, "پایینی", "bottom")]:
    other = "battery-bottom" if name == "top" else "battery-top"
    s.obj(oid, 1, R(0.22, y, 0.56, 0.14), {
        "wrong": S(f"باتری {pos}، سر + آن روبه‌روی علامت − است"),
        "right": S(f"باتری {pos}، سر + آن روبه‌روی علامت + است")})
    s.act(f"turn-{name}", ROTATE, oid, f"برگرداندن باتری {pos}",
          when=all_(is_(oid, "wrong"), is_(other, "wrong")), set={oid: "right"}, fb="کنترل: یه کم دلم نرم شد...")
    s.act(f"finish-{name}", ROTATE, oid, f"برگرداندن باتری {pos}",
          when=all_(is_(oid, "wrong"), is_(other, "right")), set={oid: "right", "remote": "happy"})
    s.act(f"undo-{name}", ROTATE, oid, f"برگرداندن باتری {pos}",
          when=is_(oid, "right"), set={oid: "wrong"}, fb="کنترل: دوباره قهر کردم.")
    s.act(f"bang-{name}", TAP, oid, f"ضربه زدن به باتری {pos}", fb="باتری: با کتک که درست نمی‌شم!")
s.act("poke-cat", TAP, "cat", "زدن روی گربه", fb="گربه: کنترل دست من نیست. این دفعه.")
s.end(is_("remote", "happy"),
      ["داخل کنترل رو نگاه کن. باتری‌ها به علامت‌ها گوش دادن؟",
       "هر دو باتری رو بچرخون تا + روبه‌روی + و − روبه‌روی − باشه."],
      "باتری‌ها برعکس جا افتاده بودن؛ تا + و − سر جاشون نباشن، کنترل کار نمی‌کنه.",
      "کنترل آشتی کرد و از خوشحالی خودش کانال رو عوض کرد!",
      ["turn-top", "finish-bottom"])

# 3
s = Stage("home-dad-sleeping", "home", 4, "order", "بابا خوابه", "کانال رو عوض کن، بابا بیدار نشه.")
s.obj("tv", 1, R(0.06, 0.34, 0.4, 0.3), {
    "one": S("تلویزیون فوتبال پخش می‌کند و موج صدایش تا حباب خواب بابا می‌رود"),
    "two": S("تلویزیون کارتون پخش می‌کند")})
s.obj("knob", 2, R(0.28, 0.66, 0.18, 0.13), {"idle": S("پیچ کانال تلویزیون")})
s.obj("dad", 1, R(0.52, 0.32, 0.44, 0.34), {
    "asleep": S("بابا خواب است؛ در حباب خوابش همان موج صدای تلویزیون دیده می‌شود")})
s.obj("radio", 1, R(0.62, 0.72, 0.28, 0.18), {
    "off": S("رادیو خاموش، روی آن شکل موجی مثل موج صدای تلویزیون"),
    "on": S("رادیو روشن است و همان موج صدا از آن بیرون می‌آید")})
s.act("radio-on", TAP, "radio", "زدن دکمهٔ رادیو", when=is_("radio", "off"), set={"radio": "on"},
      fb="رادیو: من هم فوتبال دارم!")
s.act("radio-off", TAP, "radio", "زدن دکمهٔ رادیو", when=is_("radio", "on"), set={"radio": "off"})
s.act("switch-loud", ROTATE, "knob", "چرخاندن پیچ کانال", when=is_("radio", "off"),
      fb="بابا: داشتم می‌دیدم! ...خر و پف.")
s.act("switch-quiet", ROTATE, "knob", "چرخاندن پیچ کانال", when=is_("radio", "on"), set={"tv": "two"})
s.act("poke-dad", TAP, "dad", "زدن روی شانهٔ بابا", fb="بابا: بیدارم، فقط چشمام بسته‌ست.")
s.act("tap-tv", TAP, "tv", "زدن روی تلویزیون", fb="تلویزیون: گل! ...آروم‌تر، بابا خوابه.")
s.end(is_("tv", "two"),
      ["بابا با چی خوابش برده؟ به حباب بالای سرش نگاه کن.",
       "اول رادیو رو روشن کن که همون صدا بیاد، بعد پیچ کانال رو بچرخون."],
      "بابا با صدای فوتبال خوابیده بود؛ رادیو همون صدا رو نگه داشت تا نفهمه کانال عوض شده.",
      "بابا توی خواب: آفرین، عجب پاسی داد!",
      ["radio-on", "switch-quiet"])

# 4
s = Stage("home-cockroach", "home", 6, "spatial", "فرار سوسک", "راه سوسک رو تا چاهک باز کن.")
s.obj("roach", 1, R(0.0, 0.2, 0.18, 0.2), {
    "waiting": S("سوسک حوله به دوش، کنار کاشی اول منتظر است"), "home": HIDDEN})
s.obj("drain", 1, R(0.5, 0.82, 0.3, 0.16), {
    "empty": S("چاهک حمام"), "happy": S("سوسک از چاهک دست تکان می‌دهد")})
s.obj("slipper", 1, R(0.04, 0.72, 0.24, 0.14), {"ready": S("دمپایی آماده‌به‌خدمت")})
TURNS = {
    "straight": [("h", "خط افقی، از چپ به راست"), ("v", "خط عمودی، از بالا به پایین")],
    "elbow": [("wn", "خط خمیده از چپ به بالا"), ("ne", "خط خمیده از بالا به راست"),
              ("es", "خط خمیده از راست به پایین"), ("sw", "خط خمیده از پایین به چپ")],
}
tiles = [  # id, rect, kind, initial, goal, where
    ("tile-a", R(0.2, 0.2, 0.3, 0.3), "straight", "v", "h", "بالا چپ"),
    ("tile-b", R(0.5, 0.2, 0.3, 0.3), "elbow", "ne", "sw", "بالا راست"),
    ("tile-c", R(0.5, 0.5, 0.3, 0.3), "straight", "h", "v", "پایین راست"),
    ("tile-d", R(0.2, 0.5, 0.3, 0.3), "elbow", "wn", None, "پایین چپ"),
]
open_path = all_(*[is_(t[0], t[4]) for t in tiles if t[4]])
for oid, rect, kind, start, goal, where in tiles:
    turns = TURNS[kind]
    s.obj(oid, 0, rect, {n: S(f"کاشی {where}، {d}") for n, d in turns}, initial=start)
    for i, (n, _) in enumerate(turns):
        nxt = turns[(i + 1) % len(turns)][0]
        s.act(f"turn-{oid}-{n}", TAP, oid, f"چرخاندن کاشی {where}", when=is_(oid, n), set={oid: nxt})
s.act("send", TAP, "roach", "راهی کردن سوسک", when=open_path, set={"roach": "home", "drain": "happy"})
s.act("blocked", TAP, "roach", "راهی کردن سوسک", when=not_(open_path), fb="سوسک: راه بسته‌ست، با حوله که نمی‌تونم بپرم!")
s.act("slipper-roach", DRAG, "slipper", "بردن دمپایی سمت سوسک", target="roach", fb="سوسک: نزن! دارم خودم می‌رم حموم.")
s.act("slipper-drain", DRAG, "slipper", "بردن دمپایی روی چاهک", target="drain", fb="دمپایی: من شیرجه بلد نیستم.")
s.end(is_("roach", "home"),
      ["سوسک فقط از روی خط رد می‌شه. خط کاشی‌ها رو تا چاهک دنبال کن.",
       "روی کاشی بزنی می‌چرخه. بالا چپ، بالا راست و پایین راست رو وصل کن، بعد سوسک رو بزن."],
      "وقتی خط‌ها پشت هم شدن، راه از کنار سوسک تا چاهک باز شد.",
      "سوسک: آخیش! آب هم که گرمه.",
      ["turn-tile-a-v", "turn-tile-b-ne", "turn-tile-b-es", "turn-tile-c-h", "send"])

# 7
s = Stage("school-last-bell", "school", 3, "spatial", "زنگ آخر", "بدون دست زدن به زنگ، ساکتش کن.")
s.obj("wires", 0, R(0.0, 0.27, 1.0, 0.42), {
    "plain": S("سه سیم درهم از وسیله‌ها به کلیدها: خط‌چین، ساده و نقطه‌چین")})
s.obj("bell", 1, R(0.08, 0.06, 0.24, 0.2), {
    "ringing": S("زنگ مدرسه می‌لرزد؛ سیمِ خط‌چین از آن پایین می‌رود"), "quiet": S("زنگ ساکت است")})
s.obj("fan", 1, R(0.38, 0.06, 0.24, 0.2), {
    "off": S("پنکه خاموش؛ سیم ساده دارد"), "on": S("پنکه می‌چرخد و ورق‌ها را می‌برد")})
s.obj("lamp", 1, R(0.68, 0.06, 0.24, 0.2), {
    "off": S("چراغ خاموش؛ سیمِ نقطه‌چین دارد"), "on": S("چراغ روشن است")})
s.obj("key-right", 1, R(0.08, 0.7, 0.24, 0.18), {
    "up": S("کلید سمت چپ؛ سیم ساده به آن می‌رسد"), "down": S("کلید سمت چپ زده شده")})
s.obj("key-mid", 1, R(0.38, 0.7, 0.24, 0.18), {
    "up": S("کلید وسط؛ سیمِ نقطه‌چین به آن می‌رسد"), "down": S("کلید وسط زده شده")})
s.obj("key-bell", 1, R(0.68, 0.7, 0.24, 0.18), {
    "up": S("کلید سمت راست؛ سیمِ خط‌چین به آن می‌رسد"), "down": S("کلید سمت راست زده شده")})
for key, device, where, fb in [("key-right", "fan", "سمت چپ", "ناظم: ورق‌های امتحان رفت هوا!"),
                               ("key-mid", "lamp", "وسط", "چراغ: روز روشن منو بیدار کردی؟")]:
    s.act(f"on-{device}", TAP, key, f"زدن کلید {where}", when=is_(key, "up"), set={key: "down", device: "on"}, fb=fb)
    s.act(f"off-{device}", TAP, key, f"زدن کلید {where}", when=is_(key, "down"), set={key: "up", device: "off"})
s.act("off-bell", TAP, "key-bell", "زدن کلید سمت راست", set={"key-bell": "down", "bell": "quiet"})
s.act("touch-bell", TAP, "bell", "دست زدن به زنگ", fb="زنگ: قرار شد به من دست نزنی!")
s.end(is_("bell", "quiet"),
      ["زنگ با سیم کار می‌کنه. سیمش چه شکلیه؟",
       "سیمِ خط‌چینِ زنگ رو دنبال کن و همون کلید رو بزن."],
      "هر وسیله سیم خودش رو داشت؛ سیمِ خط‌چین از زنگ به کلید سمت راست می‌رسید.",
      "زنگ: باشه، فردا زودتر جبران می‌کنم!",
      ["off-bell"])

# 8
s = Stage("school-five-lines", "school", 4, "combine", "پنج خط مشق", "پنج خط بنویس. وقتِ یه خط نوشتن داری!")
s.obj("book", 1, R(0.18, 0.12, 0.64, 0.42), {
    "empty": S("دفتر مشق با پنج خط خالی"), "one": S("دفتر مشق، فقط یک خط نوشته شده"),
    "five": S("دفتر مشق، هر پنج خط نوشته شده")})
s.obj("pens", 1, R(0.12, 0.64, 0.48, 0.18), {
    "loose": S("پنج خودکار، کنار هم و جدا از هم"), "tied": S("پنج خودکار با کش به هم بسته شده‌اند")})
s.obj("band", 2, R(0.68, 0.66, 0.2, 0.14), {"free": S("یک کش حلقه‌ای"), "used": HIDDEN})
s.act("tie", DRAG, "band", "انداختن کش دور خودکارها", target="pens", set={"band": "used", "pens": "tied"})
s.act("band-book", DRAG, "band", "گذاشتن کش روی دفتر", target="book", fb="دفتر: من که کش‌لقمه نیستم!")
for state, label in [("empty", "empty"), ("one", "one")]:
    s.act(f"five-from-{label}", DRAG, "pens", "نوشتن با خودکارها در دفتر", target="book",
          when=all_(is_("pens", "tied"), is_("book", state)), set={"book": "five"})
s.act("one-line", DRAG, "pens", "نوشتن با خودکارها در دفتر", target="book",
      when=all_(is_("pens", "loose"), is_("book", "empty")), set={"book": "one"},
      fb="معلم: یه خط شد. وقت هم تموم شد!")
s.act("no-time", DRAG, "pens", "نوشتن با خودکارها در دفتر", target="book",
      when=all_(is_("pens", "loose"), is_("book", "one")), fb="دست: من فقط یکی رو می‌تونم بگیرم... مگر اینکه با هم باشن.")
s.act("erase", TAP, "book", "پاک کردن نوشتهٔ دفتر", when=is_("book", "one"), set={"book": "empty"},
      fb="پاک‌کن: از اول.")
s.act("open-book", TAP, "book", "ورق زدن دفتر", when=is_("book", "empty"), fb="دفتر: ورق بزنی هم خالیه.")
s.end(is_("book", "five"),
      ["وقت یه بار نوشتنه. چی کار کنی که یه بار، پنج تا بشه؟",
       "کش رو دور خودکارها بنداز، بعد همه رو با هم روی دفتر بکش."],
      "پنج خودکارِ بسته‌شده با یک حرکت، پنج خط کشیدن.",
      "معلم: چه خطِ هماهنگی!",
      ["tie", "five-from-empty"])

# 9
s = Stage("school-absent", "school", 1, "search", "غایب کیه؟", "کی امروز نیومده؟")
desks = [
    ("desk-a", R(0.08, 0.2, 0.36, 0.26), "نیمکت بالا چپ، دانش‌آموز نشسته و کیفش کنار آن است", "دانش‌آموز: من که اینجام!"),
    ("desk-b", R(0.56, 0.2, 0.36, 0.26), "نیمکت بالا راست، کسی پشتش نیست؛ کیف آویزان و دو پا زیر میز پیداست", "صدای زیر میز: حاضر! دارم مدادم رو پیدا می‌کنم."),
    ("desk-c", R(0.08, 0.58, 0.36, 0.26), "نیمکت پایین چپ، خالی؛ نه کیف دارد نه پایی زیرش است", None),
    ("desk-d", R(0.56, 0.58, 0.36, 0.26), "نیمکت پایین راست، دانش‌آموز پشت کتاب قایم شده و کیفش پیداست", "دانش‌آموز: غایب نیستم، خجالتی‌ام."),
]
for oid, rect, label, fb in desks:
    states = {"plain": S(label)}
    if fb is None:
        states["marked"] = S("نیمکت خالی، در دفتر حضور و غیاب علامت خورده")
    s.obj(oid, 1, rect, states)
names = {"desk-a": "بالا چپ", "desk-b": "بالا راست", "desk-c": "پایین چپ", "desk-d": "پایین راست"}
for oid, rect, label, fb in desks:
    s.act(f"mark-{oid}", TAP, oid, f"ثبت غیبت برای نیمکت {names[oid]}",
          set=None if fb else {oid: "marked"}, fb=fb)
s.end(is_("desk-c", "marked"),
      ["نیمکت خالی همیشه یعنی غایب نیست. هر کی اومده، یه چیزی با خودش آورده.",
       "نیمکتی رو بزن که نه کیف داره نه پا: پایین چپ."],
      "یکی زیر میز بود؛ غایب واقعی کسی بود که کیفش هم نیومده بود.",
      "معلم: پس بالاخره یکی پیدا شد که پیدا نشه!",
      ["mark-desk-c"])

# 10
s = Stage("school-missing-letter", "school", 2, "language", "جملهٔ ناقص", "جمله رو با نقاشی کنارش جور کن.")
s.obj("board", 0, R(0.04, 0.06, 0.92, 0.5), {"plain": S("تخته‌سیاه با این جمله: «روی درخت حیاط، نار رسیده»")})
s.obj("drawing", 1, R(0.08, 0.16, 0.26, 0.24), {"fruit": S("نقاشی یک انار")})
s.obj("slot", 1, R(0.66, 0.24, 0.18, 0.14), {
    "blank": S("جای خالی پیش از کلمهٔ «نار» در جمله"), "filled": S("جای خالی با یک خط ایستاده پر شده")})
s.obj("word", 1, R(0.4, 0.24, 0.26, 0.14), {"nar": S("کلمهٔ «نار» روی تخته")})
s.obj("chalk", 2, R(0.3, 0.7, 0.16, 0.2), {"standing": S("یک گچ باریک و ایستاده"), "used": HIDDEN})
s.obj("eraser", 2, R(0.6, 0.74, 0.24, 0.14), {"idle": S("تخته‌پاک‌کن")})
s.act("chalk-slot", DRAG, "chalk", "گذاشتن گچ در جای خالی", target="slot", set={"chalk": "used", "slot": "filled"})
s.act("chalk-drawing", DRAG, "chalk", "بردن گچ روی نقاشی", target="drawing", fb="انار: من کامل کشیده شدم، دست نزن.")
s.act("chalk-word", DRAG, "chalk", "بردن گچ روی کلمه", target="word", fb="نار: من سه تا حرف دارم، جا ندارم!")
s.act("wipe", DRAG, "eraser", "کشیدن تخته‌پاک‌کن روی کلمه", target="word", fb="معلم: پاک نکن! هنوز ننوشتن.")
s.end(is_("slot", "filled"),
      ["نقاشی چی نشون می‌ده؟ جمله همون رو می‌گه؟",
       "گچِ ایستاده شبیه «ا» است. بذارش قبل از «نار»."],
      "نقاشی انار بود ولی جمله «نار» داشت؛ خود گچ شد «ا».",
      "گچ: همیشه می‌دونستم حرف مهمی‌ام!",
      ["chalk-slot"])

# 11: three children, a brick under the short one and a tall hat on the middle one.
s = Stage("school-line-up", "school", 6, "order", "صف قد", "از کوتاه به بلند صف ببند.")
SLOTS = [("p1", 0.06, "چپ"), ("p2", 0.39, "وسط"), ("p3", 0.72, "راست")]
KIDS = {  # id -> (name, {variant: description})
    "kid-a": ("بچهٔ راه‌راه", {"up": "ریزنقش، روی آجر ایستاده", "down": "ریزنقش، روی زمین ایستاده"}),
    "kid-b": ("بچهٔ خال‌خالی", {"up": "قد متوسط، کلاه بلند به سر دارد", "down": "قد متوسط، بدون کلاه"}),
    "kid-c": ("بچهٔ پیراهن ساده", {"down": "قدبلند، چیزی اضافه ندارد"}),
}
s.obj("ruler", 0, R(0.0, 0.02, 0.17, 0.3), {"wall": S("خط‌کش قد روی دیوار")})


def state(kid, slot, variant):
    return f"{slot}-{variant}"


start = {"kid-c": "p1", "kid-a": "p2", "kid-b": "p3"}
for kid, (name, variants) in KIDS.items():
    states = {state(kid, p, v): S(f"{name}، {d}، جای {where}", rect=R(x, 0.4, 0.22, 0.46), sprite=v)
              for p, x, where in SLOTS for v, d in variants.items()}
    s.obj(kid, 1, R(SLOTS[0][1], 0.4, 0.22, 0.46), states,
          initial=state(kid, start[kid], next(iter(variants))))


def down(kid):
    return any_(*[is_(kid, state(kid, p, "down")) for p, _, _ in SLOTS])


for kid, what, fb in [("kid-a", "برداشتن آجر", "آجر: من هم توی صف بودم!"),
                      ("kid-b", "برداشتن کلاه", "کلاه: بدون من کوتاه می‌شی‌ها!")]:
    for p, _, where in SLOTS:
        s.act(f"strip-{kid}-{p}", TAP, kid, f"{what} از {KIDS[kid][0]}",
              when=is_(kid, state(kid, p, "up")), set={kid: state(kid, p, "down")}, fb=fb)
s.act("tap-kid-c", TAP, "kid-c", "زدن روی بچهٔ پیراهن ساده", fb="بچه: من همینم که هستم، چیزی ندارم بردارم.")
s.act("tap-ruler", TAP, "ruler", "نگاه کردن به خط‌کش", fb="خط‌کش: آجر و کلاه رو جزو قد حساب نمی‌کنم.")
# Dragging a child onto a neighbour swaps the two.
for x, y in permutations(KIDS, 2):
    for i, j in [(0, 1), (1, 0), (1, 2), (2, 1)]:
        px, py = SLOTS[i][0], SLOTS[j][0]
        for vx in KIDS[x][1]:
            for vy in KIDS[y][1]:
                # a-b-c in order with nothing added is already won, so no move starts there.
                if {x, y} == {"kid-a", "kid-b"} and vx == vy == "down" and \
                        {(x, i), (y, j)} in ({("kid-a", 0), ("kid-b", 1)}, {("kid-a", 2), ("kid-b", 1)}):
                    continue
                s.act(f"swap-{x[-1]}{px}{vx}-{y[-1]}{py}{vy}", DRAG, x,
                      f"عوض کردن جای {KIDS[x][0]} و {KIDS[y][0]}", target=y,
                      when=all_(is_(x, state(x, px, vx)), is_(y, state(y, py, vy))),
                      set={x: state(x, py, vx), y: state(y, px, vy)})
sorted_line = any_(*[all_(*[is_(f"kid-{k}", f"{p}-down") for k, p in zip("abc", order)])
                     for order in [("p1", "p2", "p3"), ("p3", "p2", "p1")]])
s.end(sorted_line,
      ["قدِ خودشون رو مقایسه کن، نه چیزی که اضافه کردن.",
       "اول روی آجر و کلاه بزن، بعد بچه‌ها رو از کوتاه به بلند بچین."],
      "آجر و کلاه قد رو الکی بلند نشون می‌دادن.",
      "ناظم: دیدی؟ صف که تقلب نداره!",
      ["strip-kid-a-p2", "strip-kid-b-p3", "swap-cp1down-ap2down"])
# order now: a p1, c p2, b p3 -> swap b and c
s.tail["solution"].append("swap-bp3down-cp2down")

# 12
s = Stage("school-heavy-bag", "school", 5, "search", "کیف سنگین", "فقط وسایل شنبه رو توی کیف نگه دار.")
s.obj("plan", 1, R(0.04, 0.02, 0.5, 0.14), {"wall": S("برنامهٔ دیواری: شنبه دایره، مربع و مثلث دارد")})
s.obj("bag", 0, R(0.04, 0.18, 0.92, 0.48), {"open": S("کیف مدرسه، باز")})
s.obj("desk", 0, R(0.04, 0.68, 0.92, 0.3), {"wood": S("روی میز")})
items = [  # id, name, saturday, in-bag (x, y), on-desk x
    ("book-circle", "کتاب دایره‌دار", True, (0.1, 0.22), 0.04),
    ("book-star", "کتاب ستاره‌دار", False, (0.4, 0.22), 0.20),
    ("book-square", "کتاب مربع‌دار", True, (0.7, 0.22), 0.36),
    ("book-heart", "کتاب قلب‌دار", False, (0.1, 0.4), 0.52),
    ("book-triangle", "کتاب مثلث‌دار", True, (0.4, 0.4), 0.68),
    ("melon", "هندوانه", False, (0.7, 0.4), 0.84),
]
for oid, name, keep, (x, y), dx in items:
    w = 0.15
    s.obj(oid, 1, R(x, y, 0.2, 0.15), {
        "in": S(f"{name} داخل کیف", sprite="item"),
        "out": S(f"{name} روی میز", rect=R(dx, 0.84, w, 0.13), sprite="item")})
    s.act(f"out-{oid}", DRAG, oid, f"درآوردن {name} از کیف", target="desk", when=is_(oid, "in"), set={oid: "out"},
          fb="کیف: آخ کمرم... ولی اون رو شنبه لازم داشتی!" if keep else None)
    s.act(f"in-{oid}", DRAG, oid, f"برگرداندن {name} به کیف", target="bag", when=is_(oid, "out"), set={oid: "in"})
s.act("read-plan", TAP, "plan", "خواندن برنامه", fb="برنامه: شنبه فقط دایره، مربع، مثلث. هندوانه نداریم!")
s.end(all_(*[is_(i[0], "in" if i[2] else "out") for i in items]),
      ["برنامهٔ روی دیوار برای شنبه چه شکل‌هایی داره؟",
       "کتاب ستاره، کتاب قلب و هندوانه رو بذار روی میز."],
      "فقط کتاب‌هایی که شکلشون توی برنامهٔ شنبه بود باید می‌موندن.",
      "ته کیف هندوانه بود! کیف: من فکر کردم زنگ تفریحه.",
      ["out-book-star", "out-book-heart", "out-melon"])
