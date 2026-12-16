"""Synthesize clean second takes with a fully synthetic, cast-specific leading line."""
from IndependentVoice import *
@torch.inference_mode()
def trial():
    torch.set_num_threads(5)
    out=cache/'room'
    out.mkdir(exist_ok=True)
    # Match the initial audition batch exactly to preserve the take.
    lab=Speaker(810,3)
    lab.warmup()
    f='داداشم تو اون تاکسیه. می‌شه برین دنبالش؟'
    if not (out/'family0.npy').exists():lab.audition(f,2239,out,'family',.645,limit=165+len(f)*9)
    for style in ('next','cut'):
        for i,(key,line) in enumerate([
          ('cab','ببخشین، اون تاکسی زرده رو می‌بینین؟'),
          ('name','من لاله‌م. اینم شماره‌م، گمم نکنین‌ها.'),
          ('brother','داداشم رهام هشت دقیقه پیش سوارش شد.'),
          ('sun','وای، تو هم دوتا خورشید می‌بینی؟')]):
            if not (out/(style+key+'2.wav')).exists():
                lab.audition(line,1405+113*i,out,style+key,.649,rep=1.08,limit=482,context=(f,'family0',style))
if __name__=='__main__':trial()
