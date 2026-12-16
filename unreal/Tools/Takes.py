"""Persian voice direction. Spoken forms are independent from the bilingual script.
These are local recording instructions only. There is no voice model inside the game."""
from Screenplay import *
import csv,hashlib,sys
# Target colloquial Tehran pronunciation. Short vowels are selective.
diction={
'hello':'ببخشید، اون تاکسیِ زردو می‌بینین؟',
'brother':'داداشم رُهام، هشت دقیقه پیش سوارش شد.',
'follow':'می‌شه برین دنبالش؟ کرایه‌ش با من.',
'radio':'مَن لاله‌م، اینم شُمارَم. گُمَم نکنینا!',
'ticket':'پایانِ سفر. مسافر، رُهام.',
'future':'هشت و بیست و پنج؟ هنوز که هشت و هِفدَه‌ست!',
'mirror':'این دفعه تاکسی رو دنبال نکن. تو آینه نگاه کن.',
'back':'یه لحظه چِشامو بستم، دیدم اینجام!',
'clone':'یه باند، پلاکِ راننده‌ها رو کُپی می‌کنه. مال تو رو هم دیدم.',
'pull':'جلویِ کتابفروشی نگه دار. روز اونجاست.',
'rooz':'من روزَم، رُباتِ خدماتِ شهری. عاشقِ پرنده‌هام.',
'birds':'هر کدوم از اون پرنده‌ها، یه رسیدِ اصلی داره.',
'bird2':'دومی، مالِ گُلفروشِ میدون.',
'bird3':'و آخری، مالِ خودِ رُهام!',
'tail':'فاصله‌تو حفظ کن. سه تا چراغ جلوتر می‌پیچه.',
'repeat':'گوش کن! این همون آهنگِ تاکسی‌مترِ توئه.',
'wrong':'فقط نُتِ آخرش فرق داره.',
'puzzle':'چهار تا نُت رو به ترتیب بزن، تا پرونده باز بشه.',
'call':'رُهام؟ صدات میاد. خودِتی؟',
'melon':'نَه، آبِ طالبی با بَستنی! تو چی می‌خوری؟',
'reunion':'هشت دقیقه نبینمت، دوتا خورشید سبز می‌شه؟',
'suns':'یکیش مالِ تو. تولدت مبارک!',
'readyA':'رسیدا آماده‌ن. تأیید می‌کنی؟',
'readyB':'پلاک‌های تکراری پیدا شدن. حَذفشون کنم؟',
'stopped':'همه‌ی پلاک‌های جعلی از کار افتادن.',
'sky':'سرتو بگیر بالا! سیمرغِه!',
'birthday':'فوتِش کنم؟',
'knowA':'این دفعه می‌دونم کِی باید بپیچم.',
'local1':'بستنیِ زعفرونی اینجا حرف نداره.',
'local3':'بویِ نون میاد، نه؟',
'local5':'هوایِ شمیرون یه چیزِ دیگه‌ست.',
'local7':'یه شاخه یاس ببر، مهمونِ من.',
'glow9':'اینم جزوِ برنامه بود؟',
}
def job(k,salt=0,role=None):
    actor,fa,_,_,_=takes[k]
    emote={'P':.54,'R':.58,'L':.61,'T':.39,'D':.55,'X':.54}.get(actor,.565)
    if k in ('birthday','three','call','what','sky','suns','reunion','radio','melon','sun','bird3','fake','future','meter'):emote=.665
    seed=int(hashlib.sha256((k+'-'+str(salt)).encode()).hexdigest()[:7],16)
    return (k,role or actor,diction.get(k,fa),emote,round(.581+.027*(seed%5)*.5,3),seed)
def export(name,rows):
    path=ROOT/'_work'/(name+'.tsv')
    with open(path,'w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(['ID','Role','Farsi','Emote','Temperature','Seed'])
        w.writerows(rows)
    print(path,len(rows))
if __name__=='__main__':
    phase=sys.argv[1] if len(sys.argv)>1 else 'core'
    missing={'hello','follow','brother','hi','leave','sun'}
    if phase=='core':
        rows=[job(k) for role in 'RPTXDL' for k,(who,*_) in takes.items() if who==role and k not in missing]
    elif phase=='street':rows=[job(k) for role in local_cast for k,(who,*_) in takes.items() if who==role]
    elif phase=='all':rows=[job(k) for k in takes if k!='leave']
    else:rows=[job(k,1) for k in sys.argv[2:]]
    export(phase,rows)
