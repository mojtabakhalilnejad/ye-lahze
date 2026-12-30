"""Stages 13, 14, 17-20, 22 and 23."""
from itertools import permutations

from dsl import *

# 13
s = Stage("alley-double-ball", "alley", 3, "combine", "توپ دولایه", "باد توپ رو می‌بره. سنگینش کن.")
s.obj("chalk", 0, R(0.06, 0.04, 0.4, 0.3), {"drawing": S("نقاشی گچی روی دیوار: برش توپی که دو پوسته روی هم دارد")})
s.obj("wind", 1, R(0.62, 0.06, 0.32, 0.22), {"blowing": S("باد با لپ‌های پرباد فوت می‌کند"), "tired": S("باد نفسش گرفته")})
s.obj("good", 1, R(0.14, 0.52, 0.3, 0.24), {
    "light": S("توپ پلاستیکی سالم که باد تکانش می‌دهد"), "double": S("توپ دولایه، محکم روی زمین")})
s.obj("torn", 2, R(0.6, 0.54, 0.26, 0.2), {
    "flat": S("توپ کهنه با یک سوراخ کوچک"), "cut": S("توپ کهنه که تا نصف قاچ خورده و دهانه‌اش باز است"), "used": HIDDEN})
s.obj("scissors", 2, R(0.68, 0.82, 0.24, 0.14), {"idle": S("قیچی")})
s.obj("stone", 2, R(0.3, 0.83, 0.2, 0.13), {"idle": S("یک سنگ")})
s.act("cut", DRAG, "scissors", "بردن قیچی روی توپ کهنه", target="torn", when=is_("torn", "flat"), set={"torn": "cut"})
s.act("cut-good", DRAG, "scissors", "بردن قیچی روی توپ سالم", target="good", when=is_("good", "light"),
      fb="توپ سالم: من رو پاره کنی، با چی بازی کنیم؟")
s.act("wrap", DRAG, "torn", "کشیدن توپ کهنه روی توپ سالم", target="good", when=is_("torn", "cut"),
      set={"torn": "used", "good": "double", "wind": "tired"})
s.act("wrap-early", DRAG, "torn", "کشیدن توپ کهنه روی توپ سالم", target="good", when=is_("torn", "flat"),
      fb="توپ کهنه: با این سوراخ فسقلی که تو توی من نمی‌ری!")
s.act("stone-ball", DRAG, "stone", "گذاشتن سنگ روی توپ", target="good", fb="بچه‌ها: با سنگ که نمی‌شه شوت زد!")
s.act("kick", TAP, "good", "شوت کردن توپ", when=is_("good", "light"), fb="توپ رفت خونهٔ همسایه... و برگشت.")
s.end(is_("good", "double"),
      ["نقاشی روی دیوار رو ببین. توپِ توی نقاشی چند تا پوسته داره؟",
       "توپ کهنه رو با قیچی باز کن، بعد بکشش روی توپ سالم."],
      "توپ دولایه: توپ پاره رو قاچ می‌کردن و روی توپ سالم می‌کشیدن تا سنگین و محکم بشه.",
      "باد: من دیگه حریف این نمی‌شم!",
      ["cut", "wrap"])

# 14
s = Stage("alley-small-goal", "alley", 2, "spatial", "گل کوچیک", "دو تا دروازه رو هم‌اندازه کن.")
s.obj("steps", 0, R(0.02, 0.84, 0.96, 0.12), {
    "prints": S("رد کفش روی زمین: بین آجرهای دروازهٔ چپ چهار قدم و دروازهٔ راست دو قدم")})
s.obj("keeper", 1, R(0.38, 0.06, 0.24, 0.26), {"waiting": S("دروازه‌بان منتظر است")})
s.obj("post", 0, R(0.55, 0.6, 0.08, 0.14), {"stone": S("سنگ وسط، تیرک مشترک دو دروازه")})
s.obj("wall", 1, R(0.82, 0.4, 0.17, 0.4), {"brick": S("دیوار، چسبیده به آجر دروازهٔ راست")})
s.obj("right", 1, R(0.64, 0.6, 0.16, 0.14), {"fixed": S("آجر دروازهٔ راست؛ دهانه دو قدم")})
s.obj("cat", 2, R(0.02, 0.4, 0.18, 0.18), {"asleep": S("گربه روی آجر دروازهٔ چپ لم داده و خوابیده"), "gone": HIDDEN})
SPOTS = [("four", 0.02, "چهار"), ("three", 0.2, "سه"), ("two", 0.38, "دو")]
for name, x, n in SPOTS:
    s.obj(f"mark-{name}", 0, R(x, 0.6, 0.16, 0.14), {"chalk": S(f"جای پای گچی برای دهانهٔ {n} قدم")})
s.obj("brick", 1, R(0.02, 0.6, 0.16, 0.14), {
    name: S(f"آجر دروازهٔ چپ؛ دهانه {n} قدم", rect=R(x, 0.6, 0.16, 0.14), sprite="brick") for name, x, n in SPOTS},
    initial="four")
s.act("shoo", TAP, "cat", "بلند کردن گربه", set={"cat": "gone"}, fb="گربه: باشه، ولی گل بخورید دلم خنک می‌شه.")
gone = is_("cat", "gone")
for frm, to, verb in [("four", "three", "تنگ‌تر کردن"), ("three", "two", "تنگ‌تر کردن"), ("three", "four", "بازتر کردن")]:
    s.act(f"move-{frm}-{to}", DRAG, "brick", f"یک قدم {verb} دروازهٔ چپ", target=f"mark-{to}",
          when=all_(is_("brick", frm), gone), set={"brick": to})
s.act("under-cat", DRAG, "brick", "یک قدم تنگ‌تر کردن دروازهٔ چپ", target="mark-three",
      when=all_(is_("brick", "four"), not_(gone)), fb="گربه: من رو با آجر جابه‌جا نکن! اول بلندم کن.")
s.act("widen-right", DRAG, "right", "یک قدم بازتر کردن دروازهٔ راست", target="wall",
      fb="دیوار: من از جام تکون نمی‌خورم. اون طرف رو کاری کن.")
s.act("tap-keeper", TAP, "keeper", "زدن روی دروازه‌بان", fb="دروازه‌بان: خودش تنگ شده بود، به من چه!")
s.end(is_("brick", "two"),
      ["رد کفش‌ها رو بشمر. کدوم دروازه می‌تونه عوض بشه؟",
       "دروازهٔ راست به دیوار چسبیده. گربه رو بلند کن و آجر چپ رو دو قدم بیار تو."],
      "دروازهٔ راست جا نداشت بزرگ بشه؛ پس چپی باید از چهار قدم به دو قدم می‌رسید.",
      "دروازه‌بانِ چپ: آخیش، کارم نصف شد!",
      ["shoo", "move-four-three", "move-three-two"])

# 17
s = Stage("alley-bread-queue", "alley", 6, "order", "نوبت کیه؟", "صف نونوایی رو درست کن. پیشخون سمت راسته.")
SLOTS = [("p1", 0.03, "اول از چپ"), ("p2", 0.22, "دوم از چپ"), ("p3", 0.41, "سوم از چپ"), ("p4", 0.6, "چهارم از چپ")]
PEOPLE = {  # id -> (name, speech, start)
    "first": ("خانم زنبیل‌دار", "من اولم", "p2"),
    "glasses": ("آقای عینکی", "من فقط نون می‌خوام", "p4"),
    "after": ("پسر دوچرخه‌ای", "من بعد از عینکی‌ام", "p1"),
    "last": ("پیرمرد عصادار", "پشت من کسی نیست", "p3"),
}
s.obj("counter", 1, R(0.8, 0.18, 0.18, 0.26), {"open": S("پیشخوان نانوایی، سمت راست صف")})
s.obj("fifth", 1, R(0.04, 0.12, 0.2, 0.2), {"waiting": S("نفر پنجم از پنجره سرک می‌کشد")})
for pid, (name, speech, start) in PEOPLE.items():
    states = {p: S(f"{name}، می‌گوید «{speech}»، جای {where}", rect=R(x, 0.48, 0.17, 0.4), sprite="person")
              for p, x, where in SLOTS}
    s.obj(pid, 1, R(0.03, 0.48, 0.17, 0.4), states, initial=start)
for x, y in permutations(PEOPLE, 2):
    for i in range(3):
        for a, b in [(i, i + 1), (i + 1, i)]:
            pa, pb = SLOTS[a][0], SLOTS[b][0]
            s.act(f"swap-{x}-{pa}-{y}-{pb}", DRAG, x, f"عوض کردن جای {PEOPLE[x][0]} و {PEOPLE[y][0]}",
                  target=y, when=all_(is_(x, pa), is_(y, pb)), set={x: pb, y: pa})
s.act("tap-fifth", TAP, "fifth", "زدن روی نفر پنجم", fb="نفر پنجم: من فقط یه دونه می‌خوام!")
s.act("tap-counter", TAP, "counter", "زدن روی پیشخوان", fb="شاطر: تا صف درست نشه، نون نمی‌دم.")
# front of the queue is on the right: first=p4, glasses=p3, after=p2, last=p1
s.end(all_(is_("first", "p4"), is_("glasses", "p3"), is_("after", "p2"), is_("last", "p1")),
      ["اولِ صف کنار پیشخونه. اول و آخر رو پیدا کن.",
       "از پیشخون به عقب: زنبیل‌دار، عینکی، دوچرخه‌ای، پیرمرد."],
      "حرف هر کس جاش رو معلوم می‌کرد؛ عینکی هم بین اول و دوچرخه‌ای جا می‌شد.",
      "شاطر: بالاخره! حالا نون تموم شد.",
      [])
s.tail["solution"] = ["swap-first-p2-last-p3", "swap-after-p1-last-p2", "swap-first-p3-glasses-p4"]

# 18
s = Stage("alley-push-car", "alley", 5, "spatial", "هُل بده", "ماشین تکون نمی‌خوره!")
s.obj("front-zone", 0, R(0.0, 0.3, 0.4, 0.68), {"road": S("جلوی ماشین")})
s.obj("rear-zone", 0, R(0.6, 0.3, 0.4, 0.68), {"road": S("پشت ماشین")})
s.obj("car", 1, R(0.3, 0.02, 0.4, 0.24), {"stuck": S("ماشین وسط کوچه مانده"), "going": S("ماشین راه افتاده")})
s.obj("driver", 2, R(0.31, 0.08, 0.16, 0.14), {"asleep": S("راننده پشت فرمان خوابیده")})
helpers = [  # id, name, home side, y
    ("front-one", "مرد سبیلو", "front", 0.54),
    ("front-two", "مرد کلاه‌دار", "front", 0.76),
    ("rear-one", "جوان عینکی", "rear", 0.54),
    ("rear-two", "پسر توپ‌به‌دست", "rear", 0.76),
]
for oid, name, home, y in helpers:
    xs = {"front": 0.02 if oid.startswith("front") else 0.2, "rear": 0.62 if oid.startswith("front") else 0.8}
    states = {side: S(f"{name}، {'جلوی' if side == 'front' else 'پشت'} ماشین، رو به ماشین هل می‌دهد",
                      rect=R(xs[side], y, 0.18, 0.2), sprite=side) for side in ["front", "rear"]}
    s.obj(oid, 1, R(xs["front"], y, 0.18, 0.2), states, initial=home)


def side(which):
    return all_(*[is_(h[0], which) for h in helpers])


for oid, name, home, _ in helpers:
    for frm, to, where in [("front", "rear", "پشت"), ("rear", "front", "جلوی")]:
        others = all_(*[is_(h[0], to) for h in helpers if h[0] != oid])
        move = f"بردن {name} به {where} ماشین"
        s.act(f"{oid}-{to}-go", DRAG, oid, move, target=f"{to}-zone",
              when=all_(is_(oid, frm), others), set={oid: to, "car": "going"})
        s.act(f"{oid}-{to}", DRAG, oid, move, target=f"{to}-zone",
              when=all_(is_(oid, frm), not_(others)), set={oid: to})
s.act("wake", TAP, "driver", "بیدار کردن راننده", fb="راننده: پنج دقیقهٔ دیگه... (خر و پف)")
s.act("kick-car", TAP, "car", "زدن روی ماشین", fb="ماشین: با قربون‌صدقه هم راه نمی‌افتم، چه برسه با این.")
s.end(is_("car", "going"),
      ["ببین هر کس به کدوم طرف هل می‌ده.",
       "دو نفرِ جلو رو هم ببر پشت ماشین."],
      "دو نفر از جلو و دو نفر از پشت هل می‌دادن و زور هم رو خنثی می‌کردن.",
      "ماشین راه افتاد؛ راننده هنوز خواب بود!",
      ["front-one-rear", "front-two-rear-go"])

# 19
s = Stage("party-tea", "party", 2, "combine", "چای مهمونی", "چای مهمون رو شیرین کن.")
s.obj("bowl", 1, R(0.06, 0.2, 0.3, 0.22), {"empty": S("قندان خالی")})
s.obj("glass", 1, R(0.62, 0.22, 0.24, 0.3), {
    "bitter": S("استکان چای بدون قند"), "sweet": S("استکان چای شیرین‌شده")})
s.obj("saucer", 2, R(0.3, 0.62, 0.34, 0.18), {
    "over": S("نعلبکی وارونه که کمی برآمده مانده؛ کنارش خرده‌قند ریخته"),
    "lifted": S("نعلبکی کنار گذاشته شده", rect=R(0.06, 0.8, 0.34, 0.18))})
s.obj("cube", 1, R(0.36, 0.64, 0.2, 0.14), {
    "under": HIDDEN, "shown": S("یک حبه قند"), "used": HIDDEN})
s.act("lift", TAP, "saucer", "برداشتن نعلبکی", when=is_("saucer", "over"), set={"saucer": "lifted", "cube": "shown"})
s.act("sweeten", DRAG, "cube", "انداختن قند در استکان", target="glass", set={"cube": "used", "glass": "sweet"})
s.act("bowl-glass", DRAG, "bowl", "خالی کردن قندان در استکان", target="glass", fb="قندان: چیزی ندارم که! بچه‌ها زودتر رسیدن.")
s.act("tap-glass", TAP, "glass", "هم زدن چای", when=is_("glass", "bitter"), fb="چای: هرچقدر هم بزنی، تلخم.")
s.act("tap-bowl", TAP, "bowl", "نگاه کردن در قندان", fb="قندان: ته‌ام رو هم ببینی خالیه.")
s.end(is_("glass", "sweet"),
      ["قندها کجا رفتن؟ یه چیزی صاف روی میز ننشسته.",
       "نعلبکی وارونه رو بردار و قندِ زیرش رو بنداز توی استکان."],
      "نعلبکی برآمده بود و خرده‌قند کنارش ریخته بود؛ یکی اونجا قند قایم کرده بود.",
      "قند: قایم شده بودم، بچه‌ها تموم‌مون کردن!",
      ["lift", "sweeten"])

# 20
s = Stage("party-shoes", "party", 3, "search", "کفش جلوی در", "لنگه‌ها رو جفت کن.")
pairs = [("stripe", "دمپایی راه‌راه"), ("dots", "کفش خال‌دار"), ("bow", "کفش پاپیون‌دار"),
         ("lace", "کتانی بنددار"), ("boot", "چکمهٔ ساده")]
cells = [(x, y) for y in (0.3, 0.48, 0.66) for x in (0.03, 0.27, 0.51, 0.75)]
order = [("stripe", "a"), ("dots", "a"), ("boot", "a"), ("bow", "a"),
         ("lace", "a"), ("stripe", "b"), ("odd", "a"), ("dots", "b"),
         ("boot", "b"), ("lace", "b"), ("bow", "b")]
names = dict(pairs, odd="کفش چرمی سگک‌دار")
corner = ["بالا", "میانه", "پایین"]
s.obj("curtain", 1, R(0.68, 0.02, 0.3, 0.24), {"feet": S("پرده‌ای که از زیرش یک پا پیداست")})
for n, (kind, half) in enumerate(order):
    x, y = cells[n]
    states = {"alone": S(f"لنگهٔ {names[kind]}، ردیف {corner[n // 4]}", sprite="shoe")}
    if kind != "odd":
        states["paired"] = S(f"{names[kind]}، جفت شده", sprite="paired")
    s.obj(f"{kind}-{half}", 1, R(x, y, 0.2, 0.14), states)
for kind, name in pairs:
    for a, b in [("a", "b"), ("b", "a")]:
        s.act(f"pair-{kind}-{a}", DRAG, f"{kind}-{a}", f"گذاشتن لنگهٔ {name} کنار لنگهٔ {name} دیگر", target=f"{kind}-{b}",
              when=is_(f"{kind}-{a}", "alone"), set={f"{kind}-a": "paired", f"{kind}-b": "paired"})
for x, y, fb in [("stripe-a", "lace-a", "دمپایی: ما فقط فامیل دوریم."),
                 ("boot-a", "bow-a", "چکمه: پاپیون به من نمیاد."),
                 ("odd-a", "boot-b", "کفش سگک‌دار: من جفتم رو پوشیدن بردن!")]:
    s.act(f"wrong-{x}", DRAG, x, f"گذاشتن لنگهٔ {names[x[:-2]]} کنار لنگهٔ {names[y[:-2]]}", target=y,
          when=all_(is_(x, "alone"), is_(y, "alone")), fb=fb)
s.act("peek", TAP, "curtain", "کنار زدن پرده", fb="مهمان پشت پرده: هنوز نرفتم! یه لنگه‌ام پامه.")
s.end(all_(*[is_(f"{k}-a", "paired") for k, _ in pairs]),
      ["به نقش و شکل هر لنگه نگاه کن. یکی هم جفتش اینجا نیست.",
       "هر پنج جفت هم‌شکل رو روی هم بکش؛ سگک‌دار مال مهمون پشت پرده‌ست."],
      "یازده لنگه یعنی یکی تنها می‌مونه؛ جفتش هنوز پای مهمون پشت پرده بود.",
      "مهمان: خداحافظی ما معمولاً یه ساعت طول می‌کشه!",
      [f"pair-{k}-a" for k, _ in pairs])

# 22
s = Stage("party-photo-frame", "party", 6, "frame", "قاب عکس", "همه رو توی قاب جا بده.")
s.obj("frame", 0, R(0.36, 0.3, 0.42, 0.42), {
    "small": S("قاب عکس کوچک با دستگیره‌هایی در گوشه‌ها"),
    "medium": S("قاب عکس متوسط", rect=R(0.22, 0.24, 0.58, 0.52)),
    "tall": S("قاب عکس بلند و باریک", rect=R(0.2, 0.06, 0.6, 0.84)),
    "wide": S("قاب عکس پهن؛ همه داخلش هستند", rect=R(0.0, 0.22, 1.0, 0.6))})
s.obj("clock", 2, R(0.66, 0.02, 0.2, 0.17), {
    "wall": S("ساعت دیواری، درست بالای قاب"),
    "table": S("ساعت کنار گذاشته شده", rect=R(0.68, 0.84, 0.2, 0.15))})
s.obj("shelf", 1, R(0.64, 0.82, 0.34, 0.18), {"wood": S("میز کوچک خالی")})
for oid, name, rect in [("mum", "مامان", R(0.54, 0.42, 0.2, 0.22)), ("uncle", "عمو", R(0.26, 0.44, 0.17, 0.24)),
                        ("aunt", "خاله، دست‌هایش باز", R(0.0, 0.4, 0.17, 0.3)),
                        ("grandpa", "بابابزرگ", R(0.83, 0.4, 0.17, 0.3))]:
    s.obj(oid, 1, rect, {"here": S(name)})
s.obj("tea", 1, R(0.06, 0.84, 0.24, 0.15), {"away": S("سینی چای روی زمین")})
s.act("grow", SCALE, "frame", "بزرگ کردن قاب", when=is_("frame", "small"), set={"frame": "medium"}, fb="عمو: منم اومدم تو!")
s.act("grow-blocked", SCALE, "frame", "بزرگ کردن قاب", when=all_(is_("frame", "medium"), is_("clock", "wall")),
      fb="ساعت: آخ! من اینجا آویزونم، کجا می‌آی؟")
s.act("grow-more", SCALE, "frame", "بزرگ کردن قاب", when=all_(is_("frame", "medium"), is_("clock", "table")), set={"frame": "tall"},
      fb="قاب: قد کشیدم. ولی خاله و بابابزرگ هنوز بیرونن.")
s.act("move-clock", DRAG, "clock", "گذاشتن ساعت روی میز", target="shelf", when=is_("clock", "wall"), set={"clock": "table"})
s.act("turn", ROTATE, "frame", "چرخاندن قاب", when=is_("frame", "tall"), set={"frame": "wide"})
s.act("turn-early", ROTATE, "frame", "چرخاندن قاب", when=any_(is_("frame", "small"), is_("frame", "medium")),
      fb="مامان: هنوز کوچیکه، بچرخونیش همه سُر می‌خوریم!")
for oid, name in [("aunt", "خاله"), ("grandpa", "بابابزرگ")]:
    s.act(f"push-{oid}", DRAG, oid, f"هل دادن {name} به وسط", target="mum", fb=f"{name}: جا نیست! مامان رو له می‌کنی.")
s.act("tap-tea", TAP, "tea", "برداشتن سینی چای", fb="چای: من آخرین لحظه می‌رسم.")
s.end(is_("frame", "wide"),
      ["آدم‌ها کنار هم ایستادن، نه روی هم. قاب باید به کدوم طرف جا داشته باشه؟",
       "قاب رو بزرگ کن، ساعت رو بردار، باز بزرگش کن و بعد بچرخونش."],
      "بزرگ کردن کافی نبود؛ آدم‌ها در عرض ایستاده بودن، پس قاب باید پهن می‌شد.",
      "همون لحظه یکی با سینی چای رسید: من نیفتادم!",
      ["grow", "move-clock", "grow-more", "turn"])

# 23
s = Stage("party-sofreh", "party", 4, "spatial", "سفره", "همهٔ ظرف‌ها رو روی سفره جا بده.")
s.obj("sofreh", 0, R(0.02, 0.36, 0.96, 0.6), {"spread": S("سفرهٔ پهن با جای خالی ظرف‌ها به شکل‌های مختلف")})
dishes = [  # id, name, needs turning, off x, on x
    ("fish", "دیس بلند ماهی", True, 0.04, 0.05),
    ("bread", "سبد نان مثلثی", True, 0.29, 0.29),
    ("soup", "کاسهٔ گرد آش", False, 0.54, 0.53),
    ("greens", "سبزی خوردن", False, 0.79, 0.77),
]
for oid, name, turns, off, on in dishes:
    states = {}
    if turns:
        states["off"] = S(f"{name}، کنار سفره، جهتش با جای خالی جور نیست", sprite="crooked")
    states["ready"] = S(f"{name}، کنار سفره، جهتش با جای خالی جور است", sprite="straight")
    states["on"] = S(f"{name}، روی سفره", rect=R(on, 0.72, 0.19, 0.2), sprite="straight")
    s.obj(oid, 1, R(off, 0.06, 0.19, 0.2), states)
    if turns:
        s.act(f"turn-{oid}", TAP, oid, f"چرخاندن {name}", when=is_(oid, "off"), set={oid: "ready"})
        s.act(f"unturn-{oid}", TAP, oid, f"چرخاندن {name}", when=is_(oid, "ready"), set={oid: "off"})
        s.act(f"misfit-{oid}", DRAG, oid, f"گذاشتن {name} روی سفره", target="sofreh", when=is_(oid, "off"),
              fb=f"{name}: این‌جوری توی جام نمی‌شینم!")
    else:
        s.act(f"turn-{oid}", TAP, oid, f"چرخاندن {name}", when=is_(oid, "ready"),
              fb=f"{name}: من از همه طرف یه شکلم.")
    s.act(f"place-{oid}", DRAG, oid, f"گذاشتن {name} روی سفره", target="sofreh", when=is_(oid, "ready"), set={oid: "on"})
s.end(all_(*[is_(d[0], "on") for d in dishes]),
      ["شکلِ جای خالی روی سفره رو با ظرف‌ها مقایسه کن.",
       "روی دیس ماهی و سبد نان بزن تا بچرخن، بعد همه رو بذار روی سفره."],
      "دو تا از ظرف‌ها باید می‌چرخیدن تا با جای خودشون جور بشن.",
      "سبزی خوردن: من همیشه یه گوشه جا پیدا می‌کنم!",
      ["turn-fish", "turn-bread", "place-fish", "place-bread", "place-soup", "place-greens"])
