"""Localized type for the HUD, menus, cue cards and case log. Each row is English | Persian.
Only keyboard legends, decorative lettering and the two fixed wordmarks use dedicated unlocalized glyphs.
"""
from Screenplay import names,takes
from Letters import *
class Words:
    def __init__(self):
        self.items={}
    def add(self,key,text,size=48,face='lat',weight=700,track=0):
        assert key not in self.items,key
        self.items[key]=(text,face,size,weight,track)
    def pair(self,key,en,fa,sz=46,bold=720,face='lat',track=0):
        self.add(key+'.e',en,sz,face,bold,track)
        self.add(key+'.f',fa,round(sz*1.16), 'fa', min(bold,900))
    def table(self,prefix,rows,*args):
        for row in rows.strip().splitlines():
            k,a,b=row.split('|')
            self.pair(prefix+k,a,b,*args)
def captions():
    w=Words()
    w.add('title','TAJRISH',292,'cond',920)
    w.add('subtitle','SECOND SUN',61,'lat',765,11)
    w.add('tajrish','تجریش',238,'fa',900)
    w.add('second','آفتاب دوم',87,'fa',815)
    w.add('setting','T E H R A N     /     1 4 0 5',32,'lat',780)
    w.add('persian','تهران  ۱۴۰۵',45,'fa',745)
    w.add('fa','فارسی',44,'fa',780);w.add('en','ENGLISH',34,'lat',750,1)
    w.table('m.',"""
continue|Continue|ادامهٔ بازی
story|Start story|شروع داستان
market|Walk the bazaar|گشت در بازار
garden|Ferdows photo walk|عکاسی در باغ فردوس
explore|Free drive|گشت آزاد
trial|Time trial|رکورد زمانی
guide|Controls|راهنمای بازی
options|Settings|تنظیمات
quit|Quit|خروج
exit|Quit to desktop|خروج از بازی
resume|Resume|ادامه
menu|Main menu|صفحهٔ اصلی
back|Back|بازگشت
checkpoint|Last checkpoint|آخرین ذخیره
retry|Race again|دور بعدی
another|Play the other path|مسیر دیگر
language|Language|زبان
captions|Subtitles|زیرنویس
music|Music|موسیقی
voices|Dialogue|گفت‌وگو
effects|Street and effects|صدای شهر و جلوه‌ها
sensitivity|Look sensitivity|حساسیت دوربین
assist|Steering assist|کمک فرمان
motion|Camera movement|حرکت دوربین
mirror|Live rearview mirror|آینهٔ زنده
detail|Graphics|کیفیت تصویر
""",55,760)
    w.table('v.',"""
on|On|روشن
off|Off|خاموش
dual|Both languages|دوزبانه
full|Full|کامل
reduced|Reduced|کمتر
native|Native|وضوح کامل
high|High|بالا
balanced|Balanced|متوسط
fast|Performance|سبک
auto|Assisted|هوشمند
manual|Manual|دستی
""",46,700)
    w.table('p.',"""
paused|PAUSED|توقف
settings|SETTINGS|تنظیمات
controls|CONTROLS|راهنما
quit|LEAVE TAJRISH?|از تجریش خارج می‌شوی؟
race|FINISH|پایان دور
complete|SECOND SUN|آفتاب دوم
clear|CASE CLOSED|پرونده بسته شد
start|THE FARE|کرایه
mirror|THE MESSAGE|پیام
bird|THE WITNESS|شاهد
kiosk|THE COPY|نسخهٔ دوم
home|THE RETURN|بازگشت
end|THE WISH|آرزو
""",89,885,'cond')
    w.table('print.',"""
0|Under the Plane Tree    ·    1351|زیر پوست چنار    ·    ۱۳۵۱
1|Lift Off    ·    1354|تا پرواز    ·    ۱۳۵۴
2|One Ticket for Two    ·    1356|یک بلیت برای دو نفر    ·    ۱۳۵۶
3|The Red Kite    ·    1368|بادبادک قرمز    ·    ۱۳۶۸
4|One Eye Open    ·    1373|یک چشم باز    ·    ۱۳۷۳
5|Dance of Light    ·    1380|رقص نور    ·    ۱۳۸۰
""",53,747)
    w.table('text.',"""
garden|BAGH-E FERDOWS|باغ فردوس
six|Six posters collected|هر شش پوستر ثبت شد
copy|Already in your album|توی آلبومت هست
writeFail|Couldn’t save photo|عکس ذخیره نشد
screening|THE SEVENTH FRAME|قاب هفتم
souvenir|The Seventh Frame|قاب هفتم
opening|ONE EVENING IN TAJRISH|یک عصر در تجریش
loc|TAJRISH SQUARE|میدان تجریش
bazaar|TAJRISH BAZAAR|بازار تجریش
teki|TAJRISH TEKYEH|تکیه تجریش
val|VALIASR STREET|خیابان ولیعصر
bend|THE GARDEN TURN|دوربرگردان باغ
city|TEHRAN  ۱۴۰۵|تهران  ۱۴۰۵
clock|20:17|۲۰:۱۷
later|20:25|۲۰:۲۵
choose|Which lead will you take?|کدام سرنخ را دنبال می‌کنی؟
pull|Pull over with Roham|کنار بزن و به رهام گوش کن
tail|Follow the yellow taxi|تاکسی زرد را دنبال کن
trust|Find the original receipts|رسیدهای اصلی را پیدا کن
source|Trace the duplicate plates|منشأ پلاک‌های جعلی را پیدا کن
solved|SOLVED|حل شد
lost|First ride|سفر اول
fact1|You remember the birds have receipts.|یادت هست رسیدها دست پرنده‌هاست.
fact2|You remember the last note is different.|یادت هست نت آخر فرق می‌کند.
fact3|You remember both halves of the case.|هر دو بخش پرونده را به خاطر داری.
fateA|The riders have their money back.|پول مسافرها به حسابشان برگشت.
fateB|The copied plates are offline.|پلاک‌های جعلی از کار افتادند.
fateC|You returned every fare and stopped the copies.|کرایه‌ها برگشت و کار پلاک‌های جعلی تمام شد.
nextA|The source of the copies is still out there.|هنوز معلوم نیست کپی‌ها از کجا می‌آیند.
nextB|The riders are still waiting for their refunds.|مسافرها هنوز پولشان را پس نگرفته‌اند.
nextC|Laleh wished for another sunset.|لاله یک غروب دیگر آرزو کرد.
case|THE TWO RIDES|دو سفر
caseA|RECEIPTS|رسیدها
caseB|PLATES|پلاک‌ها
play|PLAY|بازی
sprint|TIME TRIAL|رکورد زمانی
best|BEST LAP|بهترین زمان
new|PERSONAL BEST|رکورد تازه
time|YOUR TIME|زمان شما
go|GO|حرکت
checkpoint|CHECKPOINT|ایستگاه
photo|PHOTO MODE|عکاسی
record|MESSAGE TO 20:17|پیام برای ساعت ۲۰:۱۷
app|STREET CAMERA|دوربین خیابان
meter|TRIP RECEIPT|رسید سفر
driver|DRIVER|راننده
you|You|خودت
person|PASSENGER|مسافر
fare|ARRIVAL|پایان سفر
route|Tajrish  /  Tajrish|تجریش  /  تجریش
roham|Roham|رهام
mystery|DUPLICATE|تکراری
km|KM/H|کیلومتر بر ساعت
m|m|متر
dist|TO GO|تا مقصد
lap|LAP|دور
cruise|CRUISE|خودکار
hand|MANUAL|دستی
walk|ON FOOT|پیاده
shutter|SAVED IN PHOTOS|عکس ذخیره شد
target|RECEIPTS|رسیدها
match|Match the four notes|چهار نت را تکرار کن
listen|Listen and watch|بشنو و نگاه کن
yourturn|Your turn|نوبت توست
retry|Try again|دوباره تلاش کن
keys|METER ARCHIVE|بایگانی تاکسی‌متر
tick|ORIGINAL|اصلی
tock|COPY|تقلبی
unlock|ACCOUNT FOUND|حساب پیدا شد
success|RECEIPT SAVED|رسید ذخیره شد
miss|Center the bird in the lens|پرنده را وسط کادر بگیر
clue|CLUE|سرنخ
world|FREE DRIVE|گشت آزاد
intro|A TAJRISH STORY|داستانی از تجریش
done|RIDE COMPLETE|پایان سفر
evidence|EVIDENCE|مدرک
alt|OTHER PATH|مسیر دیگر
replay|Drive the case again|تکرار داستان
gallery|CITY ALBUM|آلبوم شهر
warning|Your latest checkpoint will be kept.|آخرین ذخیرهٔ بازی حفظ می‌شود.
""",46,750)
    w.table('g.',"""
prints|Photograph the six film posters|از شش پوستر فیلم عکس بگیر
terrace|Go up to the museum terrace|برو روی ایوان موزه
project|Look out over the garden|از ایوان به باغ نگاه کن
follow|Follow the yellow taxi|تاکسی زرد را دنبال کن
light|Look above the avenue|بالای خیابان را نگاه کن
rooz|Listen to the service robot|به ربات گوش کن
mirror|Look in the mirror|توی آینه نگاه کن
pull|Pull over by the shop|جلوی مغازه کنار بزن
tail|Trace the taxi’s route|مسیر تاکسی را پیدا کن
meetRooz|Meet Rooz on the sidewalk|روز را در پیاده‌رو پیدا کن
talking|Listen to Rooz|به روز گوش کن
scan|Photograph three birds|از سه پرنده عکس بگیر
chime|Open the meter archive|بایگانی را باز کن
car|Return to your car|به ماشین برگرد
home|Drive back to Tajrish|به تجریش برگرد
fountain|Meet Laleh by the fountain|کنار فواره پیش لاله برو
confirmA|Refund the riders|کرایه‌ها را برگردان
confirmB|Disable the copied plates|پلاک‌های جعلی را از کار بینداز
leave|Leave yourself a message|برای خودت پیام بگذار
sprint|Complete one lap|یک دور کامل بزن
""",64,790)
    w.table('a.',"""
compose|Frame the poster|پوستر رو توی کادر بگیر
project|Watch The Seventh Frame|«قاب هفتم» رو ببین
rear|Turn around|برگرد و نگاه کن
braking|Slowing to a stop|در حال توقف
recall|Return to car|بازگشت به ماشین
out|Step out|پیاده شو
talkLaleh|Talk to Laleh|با لاله صحبت کن
talkRooz|Talk to Rooz|با روز صحبت کن
talk|Say hello|سلام کن
fresh|Take a photo for the dashboard|یه عکس برای داشبورد بگیر
post|Pin the latest photo to the dashboard|آخرین عکس رو بذار روی داشبورد
unpin|Take the photo off the dashboard|عکس رو از روی داشبورد بردار
sit|Sit for tea|بشین و چای بخور
stand|Stand up|بلند شو
pay|Return the money|پول را برگردان
stop|Disable copies|کپی‌ها را از کار بینداز
record|Record the message|پیام را ضبط کن
frame|Aim at a golden bird|پرندهٔ طلایی را نشانه بگیر
capture|Take the shot|عکس بگیر
confirm|Confirm|تأیید
replay|Replay notes|تکرار نت‌ها
skip|Skip|رد کردن
back|Back|برگشت
select|Select|انتخاب
steer|Steer|فرمان
walk|Move|حرکت
run|Run|دویدن
zoom|Zoom|بزرگ‌نمایی
go|Drive|حرکت
cruise|Cruise|حرکت خودکار
view|Camera|دوربین
time|Light|نور
photo|Photo mode|عکاسی
shoot|Save photo|ذخیرهٔ عکس
ui|Hide controls|مخفی کردن راهنما
lift|Height|ارتفاع
exit|Exit|خروج
roll|Roll|چرخش
exposure|Light|نور
""",42,720)
    w.table('h.',"""
road|Driving|رانندگی
foot|On foot|پیاده
system|General|عمومی
gas|Accelerate / brake and reverse|گاز و ترمز یا دنده‌عقب
steer|Steer / look around|فرمان و نگاه
brake|Handbrake|ترمز دستی
rear|Look behind you|نگاه به عقب
view|Switch camera|تغییر دوربین
guide|Steering assist|کمک فرمان
cruise|Cruise control|حرکت خودکار
exit|Get in or out|سوار یا پیاده شو
walk|Move / look around|حرکت و نگاه
run|Run|دویدن
talk|Interact or talk|گفت‌وگو یا تعامل
frame|Zoom / photo clue|بزرگ‌نمایی و ثبت سرنخ
car|Return to car / recover|بازگشت به ماشین یا بازنشانی
pause|Pause / back|توقف یا بازگشت
lang|Change language|تغییر زبان
photo|Photo mode|حالت عکاسی
time|Switch sky in free drive|تغییر آسمان در گشت آزاد
skip|Skip scene|رد کردن صحنه
pad|Controller|دستهٔ بازی
keyboard|Keyboard and mouse|ماوس و صفحه‌کلید
""",42,680)
    for a,(fa,en) in names.items():w.pair('name.'+a,en,fa,39,800,'lat',2)
    for k,(_,fa,en,*rest) in takes.items():w.pair('vo.'+k,en,fa,42,663)
    w.table('',"""
m.map|City map|نقشهٔ شهر
h.rain|Rain in free drive|باران در گشت آزاد
m.shower|Start the rain|شروع باران
m.clear|Clear the sky|قطع باران
rain.on|Passing shower|رگبار گذرا
rain.off|Rain clearing|باران بند آمد
a.map|Map|نقشه
h.map|Map in free drive|نقشه در گشت آزاد
map.top|NORTH TEHRAN|شمال تهران
map.here|You|شما
map.park|Your car|ماشین شما
map.stand|Your scooter|موتور شما
map.car|Car|ماشین
map.bike|Electric scooter|موتور برقی
map.ridebike|Ride Yalda|با یلدا برو
a.offbike|Dismount|پیاده شو
a.recallbike|Return to scooter|برگشت به موتور
map.foot|Footpath|مسیر پیاده
map.road|Drive|مسیر خودرو
hour.0|Afternoon|بعدازظهر
hour.1|Second sun|آفتاب دوم
hour.2|Blue hour|گرگ‌ومیش
hour.3|Early light|صبح زود
map.n|N|شمال
map.key|Destination|مقصد
map.go|Travel here|رفتن به اینجا
map.ride|Start driving|شروع رانندگی
street.ask|ASK A LOCAL|از اهالی بپرس
pastry.ask|WITH YOUR TEA|کنار چای
pastry.0|Cream puffs|نون خامه‌ای
pastry.1|Pistachio baklava|باقلوای پسته‌ای
pastry.2|Jam cookies|شیرینی مربایی
street.memory|What’s your Tehran like?|تهران برای شما چه شکلیه؟
street.rejoin|Return to the path|به مسیر برگرد
street.here|You’re here|رسیدی
ask.0|Where’s the fountain?|فوارهٔ میدون کجاست؟
ask.1|How do I get to the river?|از کجا برم لب رودخونه؟
ask.2|Where can I see the square?|از کجا میدونو ببینم؟
ask.4|Which way to the Tekiyeh?|تکیهٔ بازار کدوم طرفه؟
ask.7|Which way to the gate?|درِ باغ کدوم طرفه؟
ask.8|Best view of the garden?|بهترین جای باغ برای عکس کجاست؟
ask.9|Where can I get sweets?|از کجا شیرینی بگیرم؟
a.leave|Say goodbye|خداحافظی
a.clear|End route|لغو مسیر
map.one|50 m|۵۰ متر
map.two|200 m|۲۰۰ متر
map.wide|Valiasr|ولیعصر
map.district|Tajrish|تجریش
map.garden|Ferdows|فردوس
map.film|Film posters|پوسترهای فیلم
map.brt|BRT|تندرو
map.south|SOUTHBOUND|به سمت جنوب
map.far|NORTHBOUND|به سمت شمال
map.talk|ON FOOT|پیاده
map.full|Full drive   /   3.53 km|کل مسیر رانندگی   /   ۳٫۵۳ کیلومتر
map.local|Tajrish Square|میدان تجریش
map.cinema|Cinema Museum|موزهٔ سینما
map.palace|Ferdows Garden|باغ فردوس
map.boulevard|Valiasr St.|خیابان ولیعصر
map.bridge|Shahrdari St.|خیابان شهرداری
map.saleh|Imamzadeh Saleh|امامزاده صالح
map.river|Darband River|رودخانهٔ دربند
map.museum|Ferdows Garden|باغ فردوس
map.stop0|Tajrish Square|میدان تجریش
map.stop1|Darband riverside|کنار رود دربند
map.stop2|Shahrdari footbridge|پل عابر شهرداری
map.stop3|Tajrish Bazaar|بازار تجریش
map.stop4|Tekiyeh Bozorg|تکیهٔ بزرگ
map.stop5|Valiasr southbound|ولیعصر به سمت جنوب
map.stop6|Return to Tajrish|مسیر برگشت به تجریش
map.stop7|Ferdows Garden|باغ فردوس
map.stop8|Museum balcony|ایوان موزهٔ سینما
map.stop9|Nastaran Pastry|قنادی نسترن
map.stop10|Tajrish bus terminal|پایانهٔ اتوبوس تجریش
map.stop11|Tajrish post office|پست تجریش
map.stop12|Barg book café|کافه کتاب برگ
a.book|Open the pop-up book|کتاب سه‌بعدی رو باز کن
a.pageon|Next page|صفحهٔ بعد
a.pageback|Previous page|صفحهٔ قبل
a.visit|Go there|برو اونجا
a.closebook|Close book|کتاب رو ببند
a.weigh|Weigh a kilo of fruit|یه کیلو میوه بکش
a.pluck|Choose|انتخاب میوه
a.movefruit|Put on scale|بذار روی ترازو
a.pullfruit|Take off scale|از ترازو بردار
a.morefruit|Next order|سفارش بعدی
a.moregame|Play again|دوباره بازی کن
a.passfruit|Leave stall|برگرد به بازار
a.pickone|Weigh directly|انتخاب مستقیم
a.heldfruit|Queue next|انتخاب بعدی
weigh.title|A kilo of summer|یه کیلو تابستون
weigh.order|Order|سفارش
weigh.pan|On the scale|روی ترازو
weigh.g|g|گرم
weigh.more|Add|اضافه کن
weigh.less|Remove|کم کن
weigh.solved|Exactly right!|دقیقاً همینه!
weigh.win|All three orders filled|هر سه سفارش آماده‌ست
weigh.item0|Peach|هلو
weigh.item1|Plum|آلو سیاه
weigh.item2|Golab apple|سیب گلاب
weigh.item3|Nectarine|شلیل
weigh.select|Pick fruit to match the order|میوه‌ها رو به وزن سفارش برسون
post.pin|On your dashboard|عکس روی داشبورده
post.off|Photo taken down|عکس از روی داشبورد برداشته شد
post.fail|Couldn’t save the print|عکس ذخیره نشد
post.date|TEHRAN   /   1405|تهران  ۱۴۰۵
a.shuttle|Take the Line 7 shuttle|سوار اتوبوس خط ۷ شو
a.request|Request stop|ایستگاه بعد پیاده شو
a.disembark|Get off here|پیاده شو
a.cancelride|Cancel request|لغو درخواست
a.seat|Change view|تغییر نما
a.tocar|Return to car|برگشت به ماشین
line.title|LINE 7    /    AFTAB|خط ۷   /   آفتاب
line.0|Kazemi|کاظمی
line.1|Bagh-e Ferdows|باغ فردوس
line.2|Pesyan|پسیان
line.3|Homayouni|همایونی
line.4|Tajrish Terminal|پایانهٔ تجریش
line.next|NEXT STOP|ایستگاه بعد
line.here|AT THE STOP|ایستگاه فعلی
line.exit|STOP REQUESTED|درخواست توقف
line.north|To Tajrish|به سمت تجریش
line.south|To Homayouni|به سمت همایونی
line.wait|Boarding|سوار شدن
line.shuttle|LINE 7 SHUTTLE|اتوبوس خط ۷
""",48,733)
    w.add('map.source','© OpenStreetMap contributors  ·  ODbL    /    Copernicus DEM',32,'lat',590)
    for key in ('A','B','C','D','E','F','G','H','L','M','P','Q','R','S','T','V','W','X','Y','Z','1','2','3','4',
        'WASD','A D','W S','W / S','A D   MOUSE','A D   /   MOUSE','WASD   MOUSE','WASD   /   MOUSE','SHIFT','SPACE','ENTER','ESC','CLICK','RMB','LMB','RMB   LMB','RMB   /   LMB','Q E','Z X','SCROLL','L R','UP DOWN','LMB / F','CTRL',
        'LB','RB','LT','RT','LS','RS','LT   RT','LT / RT','RT / LT','LB RB','LS   RS','LS / RS','MENU','VIEW','D-PAD','LEFT','RIGHT','UP','DOWN','1 – 8','1  2  3  4'):
        w.add('key.'+key,key,37,'lat',790,1)
    for n,k in enumerate('0123456789:.%/-+'):
        w.add('digit.'+k+'.e',k,144,'cond',755);w.add('digit.'+k+'.f','۰۱۲۳۴۵۶۷۸۹:.٪/-+'[n],139,'fa',809)
    # The extra strip belongs to the car. Its status is also readable with
    # muted sound or a Persian UI and without a network connection.
    w.table('dash.',"""
name|RADIO CHENAR|رادیو چنار
dial|FM   99.4|اف‌ام   ۹۹٫۴
off|Radio off|رادیو خاموش است
turn|U-turn ahead|دوربرگردان
left|Slow down and turn left|آروم بپیچ به چپ
drive|Free drive|رانندگی آزاد
shortcut|Practice a U-turn|تمرین دور زدن
practice|U-turn practice|تمرین دور زدن
begin|Hold left without the pedals|فقط چپ رو نگه دار
hold|Keep holding left|چپ رو نگه دار
facing|Facing Tajrish|رو به تجریش
release|Release left, then accelerate|چپ رو رها کن، بعد گاز بده
parkway|Parkway Bridge|پل پارک‌وی
vanak|Vanak Square|میدان ونک
tajrish|Tajrish Square|میدان تجریش
survey|ROUTE STUDY   /   F3   F4   F5   F6|پیش‌نمایش مسیر   /   F3   F4   F5   F6
repair|Repair and recover|تعمیر و بازنشانی ماشین
pull|Steering pulls|فرمان می‌کشه
hit|Body damage|آسیب بدنه
power|Power reduced|قدرت موتور کم شده
fixed|Back on the road|ماشین آماده‌ست
direction|Valiasr   /   Tajrish|ولیعصر   /   تجریش
t0|Chenar|چنار
t1|Shomal|شمال
t2|Neon Taxi|تاکسی نئونی
t3|Aab o Aayeneh|آب و آینه
t4|Peyk|پیک
t5|Blue Hour|ساعت آبی
t6|Gilas|گیلاس
t7|Valiasr|ولیعصر
t8|Haft|هفت
t9|Last Light|آخرین نور
""",47,730)
    w.add('dial.keys','N    ON / OFF      ,    PREV      .    NEXT',38,'lat',750)
    w.add('dial.prev','<',40,'lat',800)
    w.add('dial.next','>',40,'lat',800)
    w.add('dial.repair','R',44,'lat',800)
    w.add('dial.f2','F2',44,'lat',800)
    w.add('dial.fm','99.4  FM',42,'lat',790)
    return w
