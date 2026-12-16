"""Audition fictional station IDs offline. No source or reference speakers."""
import argparse
import hashlib
import json
from IndependentVoice import Speaker, cache, torch

sheet = {
    'tanin': 'اینجا تِهرانه. رادیو چِنار.',
    'jingle': 'شما دارین به رادیو چِنار گوش می‌دین.',
    'here': 'از میدونِ تَجریش تا باغِ فِردوس، رادیو چِنار.',
    'drive': 'توی راهی؟ اینَم برای تو.',
    'slow': 'عجله نکن، هنوز وقت داریم.',
    'where': 'کجایِ شَهری؟ ما که هنوز تو تِرافیکیم.',
    'window': 'شیشه رو بده پایین، صدا رو ببر بالا.',
    'leaf': 'رادیو چِنار، از دِلِ تِهران.',
    'friends': 'سَلام به همه‌ی اونایی که توی راهَن.',
    'radio': 'رادیو چِنار.',
    'dar': 'اینجا رادیو چِناره.',
    'groove': 'با آهنگِ بَعدی بریم یه دوری بزنیم.',
    'repeat': 'بزن بریم، یه دورِ دیگه!',
    'city': 'تِهران، صِدامو می‌شنَوی؟',
    'here2a': 'اینجا تهرانه، رادیو چنار.',
    'leaf2a': 'رادیو چنار، از دل تهران.',
    'drive2a': 'دیرت نشه، حواست به راه باشه.',
    'friends2a': 'سلام به همه‌ی اونایی که توی راهن.',
    'where2a': 'کجای شهری؟ ما که هنوز تو ترافیکیم.',
    'spot2a': 'از میدون تجریش تا باغ فردوس، رادیو چنار.',
    'radio2a': 'شما دارین به رادیو چنار گوش می‌دین.',
    'city2a': 'تهران، صدامو می‌شنوی؟',
    'go2a': 'این آهنگو تقدیم می‌کنم به تو.',
    'short2a': 'اینجا، رادیو چنار.',
    'groove2a': 'یه دور دیگه تو خیابون ولیعصر.',
    'repeat2a': 'بزن بریم، یه دور دیگه!',
    'turn2a': 'تا میدون تجریش، یه آهنگ دیگه مونده.',
    'road2a': 'توی راهی؟ اینم برای تو.',
    'name2a': 'رادیو چنار، رادیو چنار.',
}

@torch.inference_mode()
def run():
    args = argparse.ArgumentParser()
    args.add_argument('--voice', help='condition on one of the generated takes, e.g. tanin2')
    args.add_argument('--keys', nargs='+')
    args.add_argument('--batch', type=int, default=4)
    a=args.parse_args()
    torch.set_num_threads(3)
    out=cache/'chenar'
    out.mkdir(exist_ok=True)
    (out/'sheet.json').write_text(json.dumps(sheet,ensure_ascii=False,indent=2),encoding='utf8')
    guide=(sheet[a.voice.rstrip('0123456789')],a.voice,'next') if a.voice else None
    model=Speaker(850,a.batch)
    model.warmup()
    for key in a.keys or sheet:
        label=(a.voice+'_' if a.voice else '')+key
        if (out/(label+str(a.batch-1)+'.wav')).exists():
            continue
        seed=int.from_bytes(hashlib.sha256(('Chenar1405/'+label).encode()).digest()[:3],'big')
        model.audition(sheet[key],seed,out,label,.661,rep=1.102,limit=min(423,148+len(sheet[key])*7),context=guide)
if __name__=='__main__':
    run()
