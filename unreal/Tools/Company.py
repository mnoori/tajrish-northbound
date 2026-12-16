"""Condition a small ensemble on independent, purely synthetic Aava reads.
Inspect every take by ear before editorial selection. No runtime inference.
"""
from IndependentVoice import *
from Screenplay import takes
import hashlib
source='داداشم تو اون تاکسیه. می‌شه برین دنبالش؟'
taxi='ببخشین، اون تاکسی زرده رو می‌بینین؟'
direction={
    'brother':'داداشم رُهام هشت دقیقه پیش سوارش شد.',
    'follow':'میشه برین دنبالش؟ کرایه‌ش با من.',
    'radio':'اسمم لاله‌ست، اینم شماره‌م، گمم نکنین‌ها.',
    'hello':taxi,
    'call':'رُهام، صدات میاد، خودتی؟',
    'sun':'وای، تو هم داری دوتا خورشید می‌بینی؟',
    'swifts':'این گنجشکا رو ببین، همه دارن می‌رن سمت تجریش.',
    'two':'همون همیشگی، دوتا بگیر.',
    'waiting':'من کنار فواره‌م، دارم دست تکون میدم.',
    'reunion':'هشت دقیقه نبینمت، دوتا خورشید سبز می‌شه؟',
    'sky':'سرتو بگیر بالا، سیمرغه!',
    'return':'من تو رو قبلاً ندیدم؟',
    'clone':'یه باند پلاک راننده‌ها رو کپی می‌کنه، مال تو رو هم دیدم.',
    'choice':'مدرک جمع کنیم یا بریم دنبال تاکسی؟',
    'ticket':'پایان سفر، مسافر آقای رُهام.',
    'back':'یه لحظه چشمامو بستم دیدم اینجام!',
    'hi':'سلام، میشه به لاله بگی من خوبم؟',
    'suns':'یکیش مال تو، تولدت مبارک.',
    'pull':'جلوی کتابفروشی نگه دار، روز اونجاست.',
    'repeat':'گوش کن، این همون آهنگ تاکسی متر توئه.',
    'wrong':'فقط نُت آخرش فرق داره.',
    'found':'نگه دار، رسیدیم، اینجا پلاکا رو کپی می‌کنن.',
    'tail':'فاصله‌ت رو حفظ کن، سه تا چراغ جلوتر می‌پیچه.',
    'what':'تو از کجا پیدات شد؟',
    'meter':'من که مسافر ندارم!',
    'future':'هشت و بیست و پنج؟ هنوز که هشت و هفده‌ست!',
    'leave':'این دفعه تاکسی رو دنبال نکن، تو آینه نگاه کن.',
    'wait':'شما همینجا منتظرم باشین.',
    'three':'سه تا لاله، سه تا!',
    'wish':'اول آرزو کن.',
}
@torch.inference_mode()
def company():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cast',default='LRP')
    parser.add_argument('--list',default='')
    parser.add_argument('--set',default='a')
    args=parser.parse_args()
    torch.set_num_threads(4)
    out=cache/'room'
    lab=Speaker(810,3)
    lab.warmup()
    if not (out/'family0.npy').exists():lab.audition(source,2239,out,'family',.645,limit=165+len(source)*9)
    if 'P' in args.cast and not (out/'driver1.npy').exists():lab.audition(taxi,1405,out,'driver',.701,limit=165+len(taxi)*9)
    for role in args.cast:
        for key,(speaker,line,_,__,___) in takes.items():
            if role!=speaker or (args.list and key not in args.list.split(',')):continue
            k=args.set+'_'+key
            if (out/(k+'.ok')).exists():continue
            prompt=direction.get(key,line)
            if args.set=='b':
                prompt={
                 'call':'الو، صداتو می‌شنوم رُهام، خودتی؟',
                 'follow':'میشه برین دنبالش، کرایه ش با من.',
                 'brother':'داداشم هشت دقیقه پیش سوارش شد.',
                 'future':'هشت و بیست و پنج؟ هنوز که هشت و هفده‌س.',
                 'hi':'سلام میشه به لاله بگی من خوبم؟',
                 'sky':'سرتو بگیر بالا، ببین، سیمرغه!',
                 'wish':'اول یه آرزو کن!',
                 'melon':'نه، آب طالبی با بستنی، تو چی می‌خوری؟',
                 'wait':'همین جا منتظرم باشین.'
                }.get(key,prompt)
            b=(taxi,'driver1','next') if role=='P' else (source,'family2' if speaker=='R' else 'family0','next')
            sid=int.from_bytes(hashlib.sha256(k.encode()).digest()[:3],'big')
            print('Prompt',k,prompt,'seed',sid,flush=True)
            lab.audition(prompt,sid,out,k,.667,rep=1.095,limit=min(439,193+len(prompt)*7),context=b)
            (out/(k+'.ok')).write_text(prompt,encoding='utf8')
if __name__=='__main__':company()
