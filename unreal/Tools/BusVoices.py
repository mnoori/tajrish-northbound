"""Independently composed prerecorded Persian stop announcements for the shuttle."""
from IndependentVoice import *
import hashlib
takes=[
 'ایستگاهِ بعدی، کاظمی.',
 'ایستگاهِ بعدی، باغِ فردوس.',
 'ایستگاهِ بعدی، پِسیان.',
 'ایستگاهِ بعدی، هُمایونی.',
 'ایستگاهِ بعدی، پایانه‌ی تجریش.',
 'به خطِ هفت خوش اومدین.',
 'داریم می‌رسیم باغِ فردوس، روبروی موزه‌ی سینما.',
 'آخرین ایستگاه، پایانه‌ی تجریش. روزِ خوبی داشته باشین.',
]
@torch.inference_mode()
def run():
    args=argparse.ArgumentParser()
    args.add_argument('--test',action='store_true')
    args.add_argument('--guide',default='1')
    args.add_argument('--list',default='01234567')
    args.add_argument('--prefix',default='pa')
    args.add_argument('--voice',default='')
    a=args.parse_args()
    torch.set_num_threads(4)
    out=cache/'terminal'
    out.mkdir(exist_ok=True)
    model=Speaker(840,3)
    model.warmup()
    if a.test:
        for k,t in [('lead',1305),('alto',62237)]:
            model.audition(takes[1],t,out,k,.735,limit=335)
        return
    guide=(takes[1],a.guide,'next')
    for digit in a.list:
        tag=a.prefix+digit
        line=a.voice or takes[int(digit)]
        if a.prefix=='pb':
            line={'2':'ایستگاه بعد، پسیان.','3':'ایستگاه بعد، همایونی.'}.get(digit,line)
        if a.prefix=='pc':
            line={'2':'داریم می‌رسیم به ایستگاهِ پِسیان.','3':'داریم می‌رسیم به ایستگاهِ همایونی.'}.get(digit,line)
        seed=int.from_bytes(hashlib.sha256(tag.encode()).digest()[:3],'big')
        print(tag,line,flush=True)
        model.audition(line,seed,out,tag,.628,rep=1.113,limit=min(482,160+len(line)*7),context=guide)
        (out/(tag+'.txt')).write_text(line,encoding='utf8')
if __name__=='__main__':run()
