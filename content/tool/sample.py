"""Sample pack stages 5, 15, 16, 21, 24, 27 (1 and 6 are hand-written JSON)."""
from dsl import *

# 5
s = Stage("home-ice-cream", "home", 2, "search", "بستنی کجاست؟", "بستنی رو پیدا کن.")
for oid, x, tub, leaf in [
    ("tub-herb", 0.05, "ظرف بستنی، از لبه‌اش برگ سبزی بیرون زده", "گول خوردی، سبزی آشم!"),
    ("tub-split", 0.37, "ظرف بستنی، چند دانه لپه روی درش چسبیده", "گول خوردی، لپه‌ام!"),
    ("tub-dill", 0.69, "ظرف بستنی، یک شاخه شوید از لبه‌اش پیداست", "گول خوردی، شوید باقالی‌پلوام!"),
]:
    s.obj(oid, 1, R(x, 0.2, 0.26, 0.24), {
        "closed": S(tub), "open": S("ظرف بستنی باز است و داخلش خوراکی سبز و زرد است")})
    s.act(f"open-{oid}", TAP, oid, "باز کردن " + {"tub-herb": "ظرف سمت چپ", "tub-split": "ظرف وسط", "tub-dill": "ظرف سمت راست"}[oid],
          when=is_(oid, "closed"), set={oid: "open"}, fb=leaf)
    s.act(f"close-{oid}", TAP, oid, "بستن " + {"tub-herb": "ظرف سمت چپ", "tub-split": "ظرف وسط", "tub-dill": "ظرف سمت راست"}[oid],
          when=is_(oid, "open"), set={oid: "closed"}, fb="در ظرف: تق! دوباره بسته شدم.")
s.obj("pack", 1, R(0.3, 0.6, 0.4, 0.24), {
    "closed": S("بستهٔ فریزری با برچسب «سبزی قورمه»، سر یک چوب از گوشه‌اش پیداست"),
    "open": S("بسته باز شده و یک بستنی چوبی داخلش است")})
s.act("open-pack", TAP, "pack", "باز کردن بستهٔ فریزری", set={"pack": "open"})
s.end(is_("pack", "open"),
      ["برچسب‌ها همیشه راست نمی‌گن. کدوم بسته یه چیز اضافه داره؟",
       "سبزی که چوب نداره! بستهٔ «سبزی قورمه» رو باز کن."],
      "چوب بستنی از گوشهٔ بستهٔ سبزی پیدا بود؛ یکی بستنی رو اونجا قایم کرده بود.",
      "مامان: اون رو گذاشته بودم کسی پیداش نکنه!",
      ["open-pack"])

# 15
s = Stage("alley-ring-and-run", "alley", 1, "language", "زنگ بزن در رو", "زنگ بزن، در رو!")
s.obj("door", 1, R(0.06, 0.22, 0.28, 0.46), {"shut": S("در چوبی خانه، بسته")})
s.obj("bell", 2, R(0.36, 0.34, 0.16, 0.13), {
    "quiet": S("زنگ کنار در"), "ringing": S("زنگ کنار در در حال زنگ خوردن")})
s.obj("corner", 1, R(0.74, 0.36, 0.24, 0.44), {
    "friend": S("پیچ کوچه، دوستی سرک کشیده و دست تکان می‌دهد"),
    "both": S("پیچ کوچه، دو بچه پشت دیوار قایم شده‌اند")})
s.obj("arrow", 1, R(0.52, 0.84, 0.3, 0.12), {"chalk": S("فلش گچی روی زمین به طرف پیچ کوچه")})
s.obj("boy", 2, R(0.4, 0.56, 0.2, 0.26), {
    "ready": S("پسر با یک پا عقب، آمادهٔ دویدن"), "gone": HIDDEN})
quiet, rang = is_("bell", "quiet"), is_("bell", "ringing")
s.act("ring", TAP, "bell", "زدن زنگ", when=quiet, set={"bell": "ringing"}, fb="زیــــنگ!")
s.act("ring-again", TAP, "bell", "دوباره زدن زنگ", when=rang, fb="زنگ: یه بار بسه، صدام گرفت!")
s.act("knock", TAP, "door", "کوبیدن روی در", fb="در: منظورش من نبودم!")
s.act("tap-boy", TAP, "boy", "زدن روی پسر", fb="پسر: من آماده‌ام، تو چی؟")
s.act("boy-door", DRAG, "boy", "بردن پسر به در", target="door", fb="پسر: برم تو؟ عمراً!")
s.act("early-run", DRAG, "boy", "بردن پسر به پیچ کوچه", target="corner", when=quiet,
      fb="دوستش: کجا؟ هنوز که زنگ نزدی!")
s.act("run", DRAG, "boy", "بردن پسر به پیچ کوچه", target="corner", when=rang,
      set={"boy": "gone", "corner": "both"})
s.end(all_(rang, is_("boy", "gone")),
      ["«در رو» فقط یعنی درِ خونه؟ پاهای پسره رو ببین.",
       "اول زنگ رو بزن، بعد پسر رو ببر پیش دوستش سر پیچ."],
      "«زنگ بزن در رو» همون بازی قدیمی بود: زنگ بزن و دررو! یعنی فرار کن.",
      "همسایه با سینی شربت اومد بیرون: ا، باز که رفتن!",
      ["ring", "run"])

# 16
s = Stage("alley-kite", "alley", 4, "order", "بادبادک", "نخ بادبادک رو آزاد کن.")
s.obj("kite", 1, R(0.62, 0.02, 0.3, 0.16), {
    "stuck": S("بادبادک، نخش به چهار حلقهٔ درهم گیر کرده"), "flying": S("بادبادک در آسمان")})
loops = [  # id, rect, layer; removal order is by layer, top first
    ("loop-tr", R(0.42, 0.22, 0.46, 0.36), 5, "بالا راست", "از روی همهٔ نخ‌ها رد شده"),
    ("loop-bl", R(0.12, 0.46, 0.46, 0.36), 4, "پایین چپ", "فقط زیر حلقهٔ بالا راست رفته"),
    ("loop-tl", R(0.12, 0.22, 0.46, 0.36), 3, "بالا چپ", "زیر دو حلقه رفته"),
    ("loop-br", R(0.42, 0.46, 0.46, 0.36), 2, "پایین راست", "زیر همهٔ حلقه‌ها رفته"),
]
for i, (oid, rect, layer, where, look) in enumerate(loops):
    s.obj(oid, layer, rect, {"tied": S(f"حلقهٔ {where}، {look}"), "free": HIDDEN})
    done = {oid: "free"}
    if i == len(loops) - 1:
        done["kite"] = "flying"
    prev = is_(loops[i - 1][0], "free") if i else None
    s.act(f"pull-{oid}", TAP, oid, f"باز کردن حلقهٔ {where}", when=prev, set=done)
    if prev:
        s.act(f"early-{oid}", TAP, oid, f"باز کردن حلقهٔ {where}", when=not_(prev),
              fb="حلقه: نوبت من نیست! یکی روی من افتاده.")
s.act("pull-kite", TAP, "kite", "کشیدن بادبادک", when=is_("kite", "stuck"), fb="بادبادک: نکش، نخم پاره می‌شه!")
s.end(is_("kite", "flying"),
      ["به محل رد شدن نخ‌ها نگاه کن: کدوم خط سالمه و کدوم بریده؟",
       "همیشه حلقه‌ای رو باز کن که هیچ نخی روش نیست؛ از بالا راست شروع کن."],
      "حلقهٔ زیری تا وقتی نخ دیگه‌ای روشه باز نمی‌شه؛ باید از رویی‌ترین شروع کرد.",
      "بادبادک پرید، با زیرپیراهنیِ روی بند!",
      ["pull-loop-tr", "pull-loop-bl", "pull-loop-tl", "pull-loop-br"])

# 21
s = Stage("party-taarof", "party", 1, "order", "تعارف", "مهمان: «نه مرسی، میل ندارم.» یه کاری کن میوه برداره.")
s.obj("guest", 1, R(0.04, 0.2, 0.36, 0.5), {
    "n0": S("مهمان دست‌به‌سینه نشسته و زیرچشمی سیب را نگاه می‌کند"),
    "n1": S("مهمان عرق کرده، دستش کمی جلو آمده"),
    "n2": S("دست مهمان نزدیک ظرف است، چشمش روی سیب مانده"),
    "n3": S("مهمان با هر دو دست میوه برداشته")})
s.obj("bowl", 1, R(0.56, 0.52, 0.38, 0.24), {
    "full": S("ظرف میوه با سیب سرخ"), "empty": S("ظرف میوه، خالی")})
s.obj("knife", 1, R(0.56, 0.82, 0.3, 0.12), {"rest": S("چاقوی میوه‌خوری در پیش‌دستی")})
lines = ["مهمان: نه، دستتون درد نکنه.", "مهمان: آخه تازه شام خوردم...", None]
for i, line in enumerate(lines):
    now = is_("guest", f"n{i}")
    change = {"guest": f"n{i + 1}"}
    if i == 2:
        change["bowl"] = "empty"
    s.act(f"offer-{i + 1}", TAP, "bowl", "تعارف کردن ظرف میوه", when=now, set=change, fb=line)
    s.act(f"serve-{i + 1}", DRAG, "bowl", "بردن ظرف میوه جلوی مهمان", target="guest", when=now, set=change, fb=line)
s.act("poke-guest", TAP, "guest", "زدن روی مهمان", fb="مهمان: من؟ من که چیزی نگفتم!")
s.act("knife-guest", DRAG, "knife", "دادن چاقو به مهمان", target="guest", fb="مهمان: زحمت نکشید، میل ندارم.")
s.end(is_("guest", "n3"),
      ["دستش رو ببین. «نه» گفت، ولی واقعاً نمی‌خواد؟",
       "سه بار پشت سر هم ظرف میوه رو تعارف کن."],
      "رسم تعارف: دفعهٔ اول و دوم «نه»، دفعهٔ سوم دیگه دلش نمیاد دستت رو رد کنه.",
      "مهمان: حالا که اصرار می‌کنید... و ظرف خالی شد!",
      ["offer-1", "offer-2", "offer-3"])

# 24
s = Stage("party-birthday-candle", "party", 5, "spatial", "شمع تولد", "تولد ۸ سالگیه! شمعش رو درست و روشن کن.")
s.obj("cake", 1, R(0.2, 0.5, 0.6, 0.26), {"plain": S("کیک تولد، رد گرد پایهٔ شمع رویش مانده")})
s.obj("candle", 2, R(0.41, 0.24, 0.18, 0.32), {
    "seven": S("شمع عدد ۷ با فتیله‌ای بالای آن"), "eight": S("شمع سر و ته شده؛ عدد ۸، فتیله‌اش زیر مانده"),
    "wicked": S("شمع عدد ۸ با یک نخ تازه بالای آن"), "lit": S("شمع عدد ۸، روشن")})
s.obj("shop", 1, R(0.66, 0.06, 0.3, 0.18), {"closed": S("جعبهٔ قنادی، خالی")})
s.obj("thread", 2, R(0.08, 0.8, 0.24, 0.14), {"spool": S("قرقرهٔ نخ"), "used": HIDDEN})
s.obj("match", 2, R(0.66, 0.8, 0.26, 0.14), {"box": S("قوطی کبریت")})
s.act("flip", ROTATE, "candle", "سر و ته کردن شمع", when=is_("candle", "seven"), set={"candle": "eight"})
s.act("flip-back", ROTATE, "candle", "سر و ته کردن شمع", when=is_("candle", "eight"), set={"candle": "seven"},
      fb="شمع: دوباره جوون شدم!")
s.act("wick", DRAG, "thread", "بردن نخ روی شمع", target="candle", when=is_("candle", "eight"),
      set={"candle": "wicked", "thread": "used"})
s.act("wick-early", DRAG, "thread", "بردن نخ روی شمع", target="candle", when=is_("candle", "seven"),
      fb="شمع: من خودم فتیله دارم، عددم اشتباهه.")
s.act("light-seven", DRAG, "match", "بردن کبریت روی شمع", target="candle", when=is_("candle", "seven"),
      fb="بچه: من که پارسال ۷ ساله بودم! فوت!")
s.act("light-no-wick", DRAG, "match", "بردن کبریت روی شمع", target="candle", when=is_("candle", "eight"),
      fb="کبریت: چی رو روشن کنم؟ فتیله‌اش اون زیره.")
s.act("light", DRAG, "match", "بردن کبریت روی شمع", target="candle", when=is_("candle", "wicked"), set={"candle": "lit"})
s.act("poke-cake", TAP, "cake", "انگشت زدن به کیک", fb="مامان: دست نزن تا شمع درست بشه!")
s.act("open-shop", TAP, "shop", "گشتن جعبهٔ قنادی", fb="قناد: شمع دیگه‌ای نداریم، همینه که هست.")
s.end(is_("candle", "lit"),
      ["همین شمع رو از یه طرف دیگه نگاه کن. بعدش چی کم داره؟",
       "شمع رو سر و ته کن، از قرقره براش فتیله بذار و با کبریت روشنش کن."],
      "عدد ۷ سر و ته می‌شه ۸، ولی فتیله می‌ره زیر؛ پس یه فتیلهٔ تازه لازم بود.",
      "شمع: یه‌دفعه یه سال پیر شدم!",
      ["flip", "wick", "light"])

# 27
s = Stage("travel-sun-in-eyes", "travel", 4, "frame", "آفتاب تو چشم", "آفتاب چشم راننده رو می‌زنه. کمکش کن.")
s.obj("sun", 1, R(0.66, 0.06, 0.24, 0.2), {
    "glaring": S("خورشید تند در آسمان"), "covered": HIDDEN})
s.obj("card", 3, R(0.12, 0.03, 0.46, 0.14), {
    "hanging": S("کارت سؤال با دو بند آویزان است و سایه‌اش روی جاده افتاده", sprite="card"),
    "on-sun": S("کارت سؤال جلوی خورشید را گرفته", rect=R(0.54, 0.07, 0.46, 0.18), sprite="card")},
    role="prompt")
# The app draws the prompt card itself, so what holds it is separate art.
for side, x in [("left", 0.08), ("right", 0.47)]:
    s.obj(f"peg-{side}", 4, R(x, 0.0, 0.15, 0.12), {
        "on": S(f"گیرهٔ {'چپ' if side == 'left' else 'راست'} که کارت سؤال را به بند نگه داشته", sprite="peg"), "off": HIDDEN})
s.obj("shade", 0, R(0.12, 0.84, 0.46, 0.1), {"cast": S("سایهٔ کارت سؤال روی جاده"), "gone": HIDDEN})
s.obj("driver", 1, R(0.3, 0.42, 0.34, 0.3), {
    "squint": S("راننده چشم‌هایش را تنگ کرده"), "happy": S("راننده با لبخند رانندگی می‌کند")})
s.obj("visor", 2, R(0.66, 0.42, 0.28, 0.13), {"broken": S("آفتابگیر ماشین، کنده و آویزان")})
s.obj("glasses", 2, R(0.66, 0.62, 0.26, 0.13), {"broken": S("عینک آفتابی با یک شیشهٔ افتاده")})
off = all_(is_("peg-left", "off"), is_("peg-right", "off"))
for side, name in [("left", "چپ"), ("right", "راست")]:
    s.act(f"unpeg-{side}", TAP, f"peg-{side}", f"باز کردن گیرهٔ {name}", set={f"peg-{side}": "off"}, fb="گیره: تق!")
s.act("card-sun", DRAG, "card", "بردن کارت سؤال جلوی خورشید", target="sun", when=off,
      set={"card": "on-sun", "sun": "covered", "driver": "happy", "shade": "gone"})
s.act("card-held", DRAG, "card", "بردن کارت سؤال جلوی خورشید", target="sun", when=not_(off),
      fb="کارت: دارم میام... آخ، گیره‌ها نمی‌ذارن!")
s.act("card-driver", DRAG, "card", "بردن کارت سؤال جلوی راننده", target="driver", fb="راننده: من باید جاده رو ببینم!")
s.act("visor-sun", DRAG, "visor", "بردن آفتابگیر جلوی خورشید", target="sun", fb="آفتابگیر: من از جام کنده بشم، دیگه برنمی‌گردم!")
s.act("visor-driver", DRAG, "visor", "بردن آفتابگیر جلوی راننده", target="driver", fb="آفتابگیر: تق! باز افتادم.")
s.act("glasses-driver", DRAG, "glasses", "دادن عینک به راننده", target="driver", fb="راننده: یه چشمم خنک شد، اون یکی سوخت!")
s.act("tap-sun", TAP, "sun", "زدن روی خورشید", fb="خورشید: من سر کارم، مزاحم نشو.")
s.end(is_("sun", "covered"),
      ["چیزهای توی ماشین خرابن. توی صحنه دیگه چی آویزونه و سایه داره؟",
       "هر دو گیرهٔ کارت سؤال رو باز کن، بعد خود کارت رو بکش جلوی خورشید."],
      "کارت سؤال هم با بند آویزون بود و سایه داشت؛ پس می‌شد باهاش سایه ساخت.",
      "خورشید: این که مالِ بازی بود!",
      ["unpeg-left", "unpeg-right", "card-sun"])
