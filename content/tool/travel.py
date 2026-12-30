"""Stages 25, 26, 28, 29 and 30."""
from dsl import *

# 25
s = Stage("travel-roof-rack", "travel", 2, "order", "باربند", "بارها رو بچین که چیزی له نشه.")
s.obj("rack", 0, R(0.04, 0.04, 0.92, 0.58), {"car": S("باربند خالی روی سقف ماشین")})
loads = [  # id, name, description, ground x
    ("melon", "هندوانه", "هندوانه با برچسب «هیچی روی من نذار»", 0.02),
    ("case", "چمدان", "چمدان بزرگ با نشان وزن ۲۰", 0.27),
    ("blanket", "بقچهٔ پتو", "بقچهٔ پتو با نشان وزن ۴", 0.52),
    ("icebox", "یخدان", "یخدان با نشان وزن ۱۲", 0.77),
]
ORDER = ["case", "icebox", "blanket", "melon"]
level = {oid: 0.46 - 0.13 * i for i, oid in enumerate(ORDER)}
for oid, name, look, x in loads:
    s.obj(oid, 1, R(x, 0.72, 0.21, 0.2), {
        "ground": S(f"{look}، روی زمین", sprite="item"),
        "loaded": S(f"{name} روی باربند", rect=R(0.14, level[oid], 0.5, 0.12), sprite="item")})
    i = ORDER.index(oid)
    ok = is_(ORDER[i - 1], "loaded") if i else None
    s.act(f"load-{oid}", DRAG, oid, f"گذاشتن {name} روی باربند", target="rack",
          when=all_(is_(oid, "ground"), ok) if ok else is_(oid, "ground"), set={oid: "loaded"})
    if ok:
        s.act(f"early-{oid}", DRAG, oid, f"گذاشتن {name} روی باربند", target="rack",
              when=all_(is_(oid, "ground"), not_(ok)), fb=f"{name}: اول سنگین‌تر از من رو بذار، وگرنه زیرش له می‌شم!")
    s.act(f"poke-{oid}", TAP, oid, f"زدن روی {name}", when=is_(oid, "ground"), fb=f"{name}: من رو هم با خودتون ببرین!")
s.end(all_(*[is_(o, "loaded") for o in ORDER]),
      ["سنگین‌ترین کدومه؟ کدوم نباید زیر بار بره؟",
       "به ترتیب بذار: چمدان، یخدان، بقچهٔ پتو و آخر هندوانه."],
      "بارِ سنگین زیر، سبک‌تر بالا؛ هندوانه هم که نباید چیزی روش باشه.",
      "هندوانه بالای همه نشست و کمربند بست!",
      ["load-case", "load-icebox", "load-blanket", "load-melon"])

# 26
s = Stage("travel-picnic", "travel", 1, "spatial", "پیک‌نیک", "توپ رو از جوی رد کن.")
s.obj("stream", 0, R(0.36, 0.0, 0.28, 0.72), {"water": S("جوی آب با دو سنگ پهن در کناره‌ها")})
s.obj("gap", 1, R(0.34, 0.36, 0.32, 0.14), {
    "open": S("فاصلهٔ دو سنگ دو طرف جوی"), "bridged": S("مقوای بلند مثل پل روی جوی است")})
s.obj("far", 0, R(0.7, 0.24, 0.28, 0.4), {"grass": S("چمن آن طرف جوی")})
s.obj("ball", 2, R(0.06, 0.34, 0.2, 0.16), {
    "here": S("توپ این طرف جوی"), "there": S("توپ آن طرف جوی", rect=R(0.74, 0.36, 0.2, 0.16))})
s.obj("long", 2, R(0.04, 0.78, 0.44, 0.14), {"flat": S("مقوای بلند، درازتر از فاصلهٔ دو سنگ"), "used": HIDDEN})
s.obj("short", 2, R(0.62, 0.8, 0.22, 0.14), {"flat": S("مقوای کوتاه، کوتاه‌تر از فاصلهٔ دو سنگ")})
s.act("bridge", DRAG, "long", "گذاشتن مقوای بلند روی جوی", target="gap", set={"long": "used", "gap": "bridged"})
s.act("short-gap", DRAG, "short", "گذاشتن مقوای کوتاه روی جوی", target="gap", when=is_("gap", "open"),
      fb="مقوای کوتاه: من دفتر نقاشی بودم، پل نبودم! (شلپ)")
s.act("splash", DRAG, "ball", "بردن توپ آن طرف جوی", target="far", when=is_("gap", "open"),
      fb="توپ: قل خوردم توی جوی! ...یکی درم آورد.")
s.act("cross", DRAG, "ball", "بردن توپ آن طرف جوی", target="far", when=is_("gap", "bridged"), set={"ball": "there"})
s.act("kick", TAP, "ball", "شوت کردن توپ", when=is_("ball", "here"), fb="بابا: شوت نکن، می‌خوره توی آش!")
s.end(is_("ball", "there"),
      ["اندازهٔ مقواها رو با پهنای جوی مقایسه کن.",
       "مقوای بلند رو روی جوی پل کن، بعد توپ رو ببر اون طرف."],
      "فقط مقوای بلند به هر دو سنگ می‌رسید.",
      "مقوا: از امروز به من بگید پل!",
      ["bridge", "cross"])

# 28
s = Stage("travel-phone", "travel", 3, "order", "تلفن راه دور", "به مامان زنگ بزن.")
s.obj("box", 1, R(0.22, 0.2, 0.56, 0.66), {"phone": S("تلفن عمومی")})
s.obj("note", 2, R(0.02, 0.04, 0.3, 0.14), {"paper": S("کاغذی با شمارهٔ خانه")})
s.obj("cradle", 2, R(0.26, 0.24, 0.48, 0.14), {"empty": S("جای گوشی، خالی"), "busy": HIDDEN})
s.obj("dial", 2, R(0.36, 0.46, 0.28, 0.24), {"idle": S("شماره‌گیر چرخشی"), "done": S("شماره گرفته شده")})
s.obj("handset", 3, R(0.04, 0.72, 0.3, 0.14), {
    "hanging": S("گوشی آویزان است و از آن «بوق... بوق...» می‌آید"),
    "onhook": S("گوشی سر جایش است", rect=R(0.26, 0.24, 0.48, 0.14)),
    "lifted": S("گوشی در دست، صدای بوق آزاد", rect=R(0.04, 0.42, 0.3, 0.14))})
s.act("hang-up", DRAG, "handset", "گذاشتن گوشی سر جایش", target="cradle", when=is_("handset", "hanging"),
      set={"handset": "onhook", "cradle": "busy"})
s.act("listen", TAP, "handset", "گوش دادن به گوشی", when=is_("handset", "hanging"), fb="گوشی: بوق... بوق... (اشغاله)")
s.act("lift", TAP, "handset", "برداشتن گوشی", when=is_("handset", "onhook"),
      set={"handset": "lifted", "cradle": "empty"})
s.act("put-back", DRAG, "handset", "گذاشتن گوشی سر جایش", target="cradle", when=is_("handset", "lifted"),
      set={"handset": "onhook", "cradle": "busy"})
s.act("dial-busy", ROTATE, "dial", "گرفتن شماره", when=not_(is_("handset", "lifted")),
      fb="تلفن: اول یه بوق درست‌وحسابی بشنو!")
s.act("dial", ROTATE, "dial", "گرفتن شماره", when=is_("handset", "lifted"), set={"dial": "done"})
s.act("read-note", TAP, "note", "خواندن شماره", fb="کاغذ: من فقط شماره‌ام، خودم زنگ نمی‌زنم.")
s.end(is_("dial", "done"),
      ["اون «بوق بوق» یعنی خط آزاده؟",
       "گوشی رو بذار سر جاش، دوباره بردار و بعد شماره بگیر."],
      "گوشی آویزون مونده بود و خط اشغال بود؛ اول باید قطع می‌شد.",
      "مامان: الو؟ رسیدین؟ غذا خوردی؟",
      ["hang-up", "lift", "dial"])

# 29
s = Stage("travel-folding-map", "travel", 5, "spatial", "نقشهٔ تاشو", "راه رو کوتاه کن.")
s.obj("map", 0, R(0.02, 0.08, 0.96, 0.62), {
    "flat": S("نقشهٔ باز با دو خط تا؛ راه دراز است و دو تکهٔ نیمه‌تمام در دو لبه دارد"),
    "folded": S("نقشهٔ تاشده؛ دو سر راه به هم رسیده")})
s.obj("left", 1, R(0.04, 0.28, 0.22, 0.26), {"open": S("لبهٔ چپ نقشه؛ سرِ راه پایین‌تر کشیده شده"), "gone": HIDDEN})
s.obj("right", 1, R(0.74, 0.28, 0.22, 0.26), {
    "upside": S("لبهٔ راست نقشه، وارونه؛ سرِ راه بالاست و نوشته‌اش سر و ته"),
    "straight": S("لبهٔ راست نقشه، صاف؛ سرِ راه روبه‌روی لبهٔ چپ"), "gone": HIDDEN})
s.obj("cup", 2, R(0.78, 0.2, 0.17, 0.14), {
    "on-map": S("استکان چای روی گوشهٔ نقشه"), "aside": S("استکان کنار گذاشته شده", rect=R(0.74, 0.8, 0.17, 0.14))})
s.obj("car", 1, R(0.04, 0.76, 0.26, 0.18), {"waiting": S("ماشین منتظر")})
s.obj("tray", 0, R(0.68, 0.74, 0.3, 0.24), {"empty": S("سینی خالی")})
done = {"map": "folded", "left": "gone", "right": "gone"}
s.act("cup-aside", DRAG, "cup", "گذاشتن استکان در سینی", target="tray", when=is_("cup", "on-map"), set={"cup": "aside"})
aside, on = is_("cup", "aside"), is_("cup", "on-map")
s.act("turn-held", ROTATE, "right", "چرخاندن لبهٔ راست", when=on, fb="استکان: بچرخونی، چایی می‌ریزه روی جاده!")
s.act("turn", ROTATE, "right", "چرخاندن لبهٔ راست", when=all_(aside, is_("right", "upside")), set={"right": "straight"})
s.act("turn-back", ROTATE, "right", "چرخاندن لبهٔ راست", when=all_(aside, is_("right", "straight")), set={"right": "upside"},
      fb="راننده: دوباره وارونه شد!")
s.act("fold-crooked", DRAG, "left", "تا کردن لبهٔ چپ روی لبهٔ راست", target="right", when=is_("right", "upside"),
      fb="نقشه: دو سر راه به هم نمی‌خورن، می‌ریم توی دره!")
s.act("fold", DRAG, "left", "تا کردن لبهٔ چپ روی لبهٔ راست", target="right", when=all_(is_("right", "straight"), aside), set=done)
s.act("car-right", DRAG, "car", "راندن ماشین تا لبهٔ راست", target="right", fb="ماشین: این همه راه؟ وسطش جوش آوردم!")
s.act("tap-car", TAP, "car", "بوق زدن", fb="ماشین: بوق! راه با بوق کوتاه نمی‌شه.")
s.end(is_("map", "folded"),
      ["دو سر راه رو نگاه کن. همین‌جوری تا کنی به هم می‌رسن؟",
       "استکان رو بردار، لبهٔ راست رو بچرخون تا راهش صاف بشه، بعد تا کن."],
      "لبهٔ راست وارونه باز شده بود؛ تا صاف نمی‌شد، دو سر راه به هم نمی‌رسیدن.",
      "راننده: کاش جاده هم تا می‌شد!",
      ["cup-aside", "turn", "fold"])

# 30
s = Stage("travel-souvenir-photo", "travel", 6, "combine", "عکس یادگاری", "همه توی عکس باشن.")
s.obj("group", 0, R(0.04, 0.2, 0.64, 0.5), {
    "four": S("چهار نفر کنار هم، ولی پنج سایه روی زمین است"), "five": S("هر پنج نفر کنار هم")})
s.obj("shutter", 1, R(0.72, 0.24, 0.26, 0.3), {
    "holding": S("عکاس با دوربین، بیرون از قاب عکس"), "free": S("عکاس با دست خالی"), "joined": HIDDEN})
s.obj("icebox", 1, R(0.4, 0.76, 0.3, 0.2), {"box": S("یخدان، هم‌قد سه‌پایه")})
s.obj("melon", 1, R(0.04, 0.78, 0.24, 0.18), {"here": S("هندوانهٔ سفر")})
s.obj("camera", 2, R(0.74, 0.58, 0.22, 0.14), {
    "hand": S("دوربین در دست عکاس، با دکمهٔ تایمر", sprite="camera"),
    "placed": S("دوربین روی یخدان", rect=R(0.44, 0.76, 0.22, 0.13), sprite="camera"),
    "ticking": S("دوربین روی یخدان، چراغ تایمر چشمک می‌زند", rect=R(0.44, 0.76, 0.22, 0.13))})
s.act("place", DRAG, "camera", "گذاشتن دوربین روی یخدان", target="icebox", when=is_("camera", "hand"),
      set={"camera": "placed", "shutter": "free"})
s.act("shoot-hand", TAP, "camera", "زدن دکمهٔ دوربین", when=is_("camera", "hand"), fb="چیلیک! عکاس باز هم توی عکس نیست.")
s.act("timer", TAP, "camera", "زدن دکمهٔ دوربین", when=is_("camera", "placed"), set={"camera": "ticking"})
s.act("join-early", DRAG, "shutter", "بردن عکاس کنار بقیه", target="group", when=not_(is_("camera", "ticking")),
      fb="عکاس: من برم اونجا، دکمه رو کی بزنه؟")
s.act("join", DRAG, "shutter", "بردن عکاس کنار بقیه", target="group", when=is_("camera", "ticking"),
      set={"shutter": "joined", "group": "five"})
s.act("melon-group", DRAG, "melon", "بردن هندوانه کنار بقیه", target="group", fb="هندوانه: منم هستم! ولی سایهٔ پنجم مال من نیست.")
s.end(is_("group", "five"),
      ["چند تا سایه هست و چند نفر؟ نفر پنجم کجاست و چرا؟",
       "دوربین رو بذار روی یخدان، دکمه‌اش رو بزن و عکاس رو ببر کنار بقیه."],
      "عکاس سایهٔ پنجم بود؛ با تایمر خودش هم تونست توی عکس باشه.",
      "عکس عالی شد؛ هندوانه هم خودش رو توی عکس جا داد!",
      ["place", "timer", "join"])
