"""Second Sun. Spoken Persian, idiomatic English subtitles and optional line readings.
Fictional cast. Keep each performance independently addressable by its story beat.
"""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
# Names are short labels on subtitles. P is the driver's offscreen VO. 
names={'L':('لاله','LALEH'),'R':('رهام','ROHAM'),'P':('راننده','YOU'),'D':('روز','ROOZ'),
       'T':('تاکسی‌متر','METER'),'X':('صدای ضبط‌شده','RECORDING'),
       'A':('نرگس','NARGES'),'B':('مسعود','MASOUD'),'C':('آرمان','ARMAN'),'E':('آوا','AVA'),
       'F':('فرهاد','FARHAD'),'G':('نوشین','NOUSHIN'),'H':('کاوه','KAVEH'),'I':('سارا','SARA'),
       'J':('صادق','SADEGH'),'K':('مینا','MINA'),'M':('وحید','VAHID'),'N':('لیلی','LEYLI')}
takes={}
def line(key,actor,fa,en,reading='',rate=1.):
    assert key not in takes and actor in names and len(key)<=16
    takes[key]=(actor,fa,en,reading or fa,rate)

# Prologue. Tajrish. 20:17
line('hello','L','ببخشین، اون تاکسی زرده رو می‌بینین؟','Excuse me. See that yellow taxi?')
line('brother','L','داداشم هشت دقیقه پیش سوارش شد.','My brother got in eight minutes ago.','داداشَم رُهام، هَشت دَقیقه پیش سَوارِش شُد.')
line('follow','L','می‌شه برین دنبالش؟ کرایه‌ش با من.','Can you follow it? I’ll pay.','می‌تونی بِری دُنبالِش؟ کِرایه هَم با مَن.')
line('wait','P','همین‌جا منتظرم باشین.','Wait here for me.','هَمین جا مُنتَظِرَم باش.')
line('radio','L','اسمم لاله‌ست. اینم شماره‌م. گمم نکنین‌ها!','I’m Laleh. Here’s my number. Don’t lose me too!','اِسمَم لاله‌ست. اینَم شُمارَم. گُمَم نَکُنی‌ها!')
line('ticket','T','پایان سفر. مسافر، رهام.','Trip complete. Passenger, Roham.','پایانِ سَفَر. مُسافِر، رُهام.')
line('future','P','هشت و بیست و پنج؟ هنوز که هشت و هفده‌ست!','Eight twenty-five? It’s only eight seventeen!','هَشت و بیست و پَنج؟ هَنوز که هَشت و هِفدَه اَست!')
line('meter','P','من که مسافر ندارم!','But I don’t have a passenger!','آخِه مَن که مُسافِر نَدارَم!')
line('sun','L','وای، تو هم دوتا خورشید می‌بینی؟','Whoa! Can you see two suns too?','وای! تو هَم داری دو تا خورشید می‌بینی؟')
line('incoming','D','برای شما یک پیام دارم. از طرف خودتون.','One message for you. From yourself.','بَرایِ شُما یِک پَیام دارَم. اَز طَرَفِ خودِتون.')
line('mirror','X','این دفعه تاکسی رو دنبال نکن. تو آینه نگاه کن.','This time, don’t follow the taxi. Look in the mirror.','این دَفعه، تاکسی رو دُنبال نَکُن. توی آینه نِگاه کُن!')
line('hi','R','سلام! می‌شه به لاله بگی من خوبم؟','Hi! Could you tell Laleh I’m fine?','سَلام! می‌شه بِه لالِه بِگی مَن خوبَم؟')
line('what','P','تو از کجا پیدات شد؟','Where did you come from?','تو اَز کُجا پِیدات شُد؟')
line('back','R','یه لحظه چشمامو بستم، دیدم اینجام!','I closed my eyes for a second and here I was!','پِلک زَدَم، اَز اون تاکسی رِسیدَم اینجا!')
line('fake','R','واسه یه سفر، دو بار ازم پول گرفتن.','They charged me twice for one ride.','واسِه یِه سَفَر، دو بار اَزَم پول گِرِفتَن.')
line('clone','R','یه باند، پلاک راننده‌ها رو کپی می‌کنه. مال تو رو هم دیدم.','A crew is copying drivers’ plates. I saw yours too.','یِه باند، پِلاکِ رانَنده‌ها رو کُپی می‌کُنِه. مالِ تو رو هَم دیدَم.')
line('choice','R','مدرک جمع کنیم یا بریم دنبال تاکسی؟','Do we get proof here or follow the taxi?','یا هَمین جا مَدرَک جَمع کُنیم. یا بِبینیم تاکسی کُجا می‌رِه.')

# Branch 1 • a witness and three birds
line('pull','R','جلوی کتاب‌فروشی نگه دار. روز اونجاست.','Pull over by the bookshop. Rooz is there.','جِلُویِ اون مَغازِه نِگَه دار. روز اونجاست.')
line('rooz','D','من روزم، ربات خدمات شهری. عاشق پرنده‌هام.','I’m Rooz. Municipal service bot. Bird enthusiast.','مَن روزَم. رُباتِ خَدَماتِ شَهری. عاشِقِ پَرَنده‌ها.')
line('birds','D','هر کدوم از اون پرنده‌ها، یه رسید اصلی داره.','Each of those birds carries an original receipt.','هَر کُدوم اَز اون پَرَنده‌ها، یِه رِسیدِ اَصلی دارِه.')
line('focus','R','با دوربین بگیرشون. سه تا رسید کافیه.','Get them on camera. Three receipts should do it.','با دوربین بِگیرِشون. سِه تا رِسید کافیه.')
line('bird1','D','اولی، مال یه معلم.','The first one belongs to a teacher.','اَوَلی، مالِ یِه مُعَلِم.')
line('bird2','D','دومی، مال گلفروش میدون.','The second is the florist’s, by the square.','دُوُمی، مالِ گُل فُروشِ مِیدون.')
line('bird3','D','و آخری، مال خود رهام!','And the last one is Roham’s!','و آخَری، مالِ خودِ رُهام!')
line('ledger','R','دیدی؟ هر سه نفر دوبار پول دادن.','See? All three paid twice.','دیدی؟ هَر سِه نَفَر دو بار پول دادَن.')
line('refund','D','کنار فواره باشم، می‌تونم پول همه رو برگردونم.','I can refund everyone from the fountain.','اَز کِنارِ فَوّاره، می‌تونَم پولِ هَمه رو بَرگَردونَم.')

# Branch 2 • meter chimes leave an audible trace.
line('tail','R','فاصله‌تو حفظ کن. سه تا چراغ جلوتر می‌پیچه.','Keep your distance. It turns after three lights.','فاصِلَت رو حِفظ کُن. سِه تا چِراغ جِلوتَر می‌پیچِه.')
line('repeat','R','گوش کن! این همون آهنگ تاکسی‌متر توئه.','Listen! That’s the tune your meter plays.','گوش کُن! این هَمون آهَنگِ تاکسی مِترِ توئه.')
line('wrong','R','فقط نُت آخرش فرق داره.','Only the last note is different.','فَقَط نُتِ آخَرِش فَرق دارِه.')
line('found','R','نگه دار، رسیدیم. اینجا پلاک‌ها رو کپی می‌کنن.','Stop here. This is where they copy the plates.','نِگَه دار، رِسیدیم. اینجا پِلاک‌ها رو کُپی می‌کُنَن.')
line('kiosk','D','سلام، روز هستم. سرپرست این ایستگاه.','Hello, I’m Rooz. I look after this stop.','سَلام، روز هَستَم. سَرپَرَستِ این ایستگاه.')
line('puzzle','D','چهار تا نت رو به ترتیب بزن تا پرونده باز بشه.','Play the four notes in order to open the file.','چَهار تا نُت رو به تَرتیب بِزَن تا پَرَوَنده باز بِشِه.')
line('again','D','بیا یه بار دیگه گوش کنیم.','Let’s hear that again.','بیا یِه بارِ دیگِه گوش کُنیم.')
line('crack','D','پیداش کردم! هزار و دویست پلاک تکراری.','Found it! Twelve hundred duplicate plates.','پِیداش کَردَم! هِزار و دُویست پِلاکِ تِکراری.')
line('halt','R','بریم میدون، از اونجا می‌شه جلوشونو گرفت.','From the square we can stop the fake rides.','اَز مِیدون می‌تونیم جِلویِ سَفَرایِ تَقَلُبی رو بِگیریم.')

# Return. A deliberate kind of joy.
line('call','L','رهام؟ صدات میاد. خودتی؟','Roham? I can hear you. Is that you?','رُهام؟ صِدات میاد. خودِتی؟')
line('melon','R','نه، آب‌طالبی با بستنی. تو چی می‌خوری؟','No, it’s a cantaloupe float. What are you having?','نَه، آبِ طالِبی با بَستَنی. تو چی می‌خوری؟')
line('two','L','همون همیشگی. دوتا بگیر.','The usual. Get two.','هَمون هَمیشِگی. دو تا بِگیر.')
line('three','R','سه تا لاله، سه تا!','Three, Laleh. Three!','سِه تا لالِه، سِه تا!')
line('swifts','L','این گنجشکا رو ببین، همه دارن می‌رن سمت تجریش!','Look at those sparrows! They’re all heading for Tajrish!','بِه این گُنجِشکا نِگاه کُن. هَمِه دارَن میان سَمتِ تَجریش!')
line('waiting','L','من کنار فواره‌م، دارم دست تکون می‌دم.','I’m by the fountain. I’m waving.','مَن کِنارِ فَوّارَم. دَست تِکون می‌دَم.')
line('reunion','L','هشت دقیقه نبینمت، دوتا خورشید سبز می‌شه؟','I lose you for eight minutes and we get two suns?','هَشت دَقیقِه نَبینَمِت. دو تا خورشید سَبز می‌شِه؟')
line('suns','R','یکیش مال تو. تولدت مبارک!','One’s for you. Happy birthday!','یِکیش مالِ تو. تَوَلُدِت مُبارَک!')
line('readyA','D','رسیدها آماده‌ن. تأیید می‌کنی؟','Receipts ready. Issue the refunds?','رِسیدها آمادَن. تَأیید می‌کُنی؟')
line('readyB','D','پلاک‌های تکراری پیدا شدن. حذفشون کنم؟','Duplicate plates found. Delete them?','پِلاک‌هایِ تِکراری پِیدا شُدَن. حَذفِشون کُنَم؟')
line('money','D','پول به حساب مسافرها برگشت.','The riders have their money back.','پول بِه حِسابِ مُسافِرها بَرگَشت.')
line('stopped','D','همهٔ پلاک‌های جعلی از کار افتادن.','All counterfeit plates are offline.','هَمِه‌یِ پِلاک‌هایِ جَعلی اَز کار اُفتادَن.')
line('both','D','هر دو پرونده بسته شد. دیگه کسی دوبار پول نمی‌ده.','Both files complete. Nobody pays twice again.','هَر دو پَرَوَنده کامِل شُد. دیگِه کَسی دو بار پول نِمی‌دِه.')
line('message','D','هشت و بیست و پنج شد. واسه هشت دقیقه پیش پیامی داری؟','It’s eight twenty-five. A message for eight minutes ago?','ساعَت هَشت و بیست و پَنجِه. بَرایِ هَشت دَقیقِه پیش پَیامی داری؟')
line('leave','P','این دفعه تاکسی رو دنبال نکن. تو آینه نگاه کن.','This time, don’t follow the taxi. Look in the mirror.','این دَفعه، تاکسی رو دُنبال نَکُن. توی آینه نِگاه کُن!')
line('sky','L','سرتو بگیر بالا! سیمرغه!','Look up! It’s the Simorgh!','سَرِت رو بِگیر بالا! سی مُرغِه!')
line('birthday','L','فوتش کنم؟','Should I blow it out?','فوتِش کُنَم؟')
line('wish','R','اول یه آرزو کن!','Make a wish first!','اَوَل آرِزو کُن!')
line('return','L','من تو رو قبلاً ندیدم؟','Have we met before?','تو رو قَبلَن نَدیدَم؟')
line('knowA','P','این دفعه می‌دونم کِی باید بپیچم.','This time I know when to turn.','این دَفعه می‌دونَم کِی بایَد بِپیچَم.')
line('knowB','P','می‌دونم دنبال کدوم پرنده‌ها بگردم.','I know which birds to look for.','می‌دونَم دُنبالِ کُدوم پَرَنده‌ها بِگَردَم.')

# Street conversations. Each neighbor has an alternate reaction after the event.
local_cast='BAC EF GHI JKMN'.replace(' ','')
for index,(ordinary,english,after,second) in enumerate([
 ('بازار هنوز بازه. از اون طرف برو.','The bazaar’s still open. That way.','دو تا آفتاب، یه دونه عینک!','Two suns, one pair of shades!'),
 ('بستنی زعفرونی اینجا حرف نداره.','Try the saffron ice cream here.','بستنی‌مو باید دو برابر تند بخورم!','I have to eat my ice cream twice as fast!'),
 ('تهرونو از این بالا دیدی؟','Ever seen Tehran from up here?','سایه‌هامو ببین، دوتا شدن.','Look, I’ve got two shadows.'),
 ('بوی نون میاد، نه؟','Smells like fresh bread, doesn’t it?','نونوایی رو بگو. تنور رو خاموش کرد!','The baker just turned off the oven!'),
 ('عصر به خیر، دنبال جایی می‌گردی؟','Evening. Looking for somewhere?','پرنده‌های طلایی رو دیدی؟','Have you seen those golden birds?'),
 ('هوای شمیرون یه چیز دیگه‌ست.','Nothing like the air in Shemiran.','الان وقت عکس گرفتنه.','Now’s the time to take a picture.'),
 ('تا میدون قدم می‌زنم.','I’m walking to the square.','روی آب رو نگاه کن، دو تا خورشید.','Look at the water. Two suns.'),
 ('یه شاخه یاس ببر، مهمون من.','Have a sprig of jasmine. On me.','یاس‌ها دوباره باز شدن!','The jasmine’s blooming again!'),
 ('اون چنار رو می‌بینی؟ از من بزرگتره.','That plane tree’s older than I am.','چنار به این بزرگی، دو تا سایه!','One big plane tree, two shadows!'),
 ('امشب میدون برنامه داره.','There’s a show on the square tonight.','اینم جزو برنامه بود؟','Was this part of the show?'),
 ('عجله نکن، خیابون قشنگه.','Take your time. It’s a beautiful street.','بالای میدون یه پرنده‌ست قد یه خونه!','A bird the size of a house over the square!'),
 ('چه خوب که بارون بند اومد.','Glad the rain stopped.','مامانم می‌گه یه آرزو بکن.','Mum says to make a wish.')]):
    line(f'local{index}',local_cast[index],ordinary,english)
    line(f'glow{index}',local_cast[index],after,second)

from PeopleSpeak import register
register(line,local_cast)

# The counter overlooking the taxi rank.
line('counter','B','سلام، خوش اومدین. چی میل دارین؟','Welcome in. What can I get you?', 'سَلام. خُوش اومَدین! چی مِیل دارین؟')
line('puffs','B','نون خامه‌ای؟ الان پُرشون کردم. بفرمایین، کنار پنجره.','Cream puffs? Just filled them. Have a seat by the window.','نون خامِه‌ای؟ اَلان پُرِشون کَردَم. بفرمایین، کِنارِ پَنجِرِه.')
line('walnuts','B','پسته‌ش مال رفسنجونه. چایی هم رو میزه.','We get the pistachios from Rafsanjan. Tea’s on the table.','پِستِه‌ش مالِ رَفسَنجونِه. چایی هَم رو میزِه.')
line('roses','B','وسطش مربای آلبالوئه. با چایی بخورین، می‌چسبه.','Sour cherry jam in the middle. They’re lovely with tea.','وَسَطِش مُرَبّایِ آلبالوئِه. با چایی بُخورین، می‌چَسبِه.')
