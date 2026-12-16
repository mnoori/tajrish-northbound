"""Alternate local Persian dialogue booth. Run in the separate 'voices' environment.
Dependencies and weights are studio-only. No user microphone or actor samples. Source takes are synthetic.
"""
import os
os.environ.update(HF_HUB_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',TRANSFORMERS_OFFLINE='1',TQDM_DISABLE='1')
from DialogueSource import cache
from Screenplay import takes,ROOT
import torch,random,time
import numpy as np
import soundfile as sf
import scipy.signal as ss
import chatterbox.mtl_tts as cb
from safetensors.torch import load_file
from pathlib import Path
import argparse
from contextlib import redirect_stderr
SR=24000
audition=cache/'reviews';audition.mkdir(exist_ok=True)
demo=[
('A','L','ببخشید، اون تاکسی زرده رو می‌بینی؟',.51,.60,180),
('B','L','آقا ببخشید! اون تاکسی زرده رو می‌بینی؟',.61,.63,1405),
('C','L','ببخشید، اون تاکسیِ زردو می‌بینین؟',.55,.57,771),
('D','L','ببخشین، اون تاکسی زرده رو می‌بینین؟',.60,.59,418),
('E','L','ببخشید، اون تاکسی زرده که داره می‌ره رو می‌بینین؟',.66,.612,811),
('F','L','صبر کن! اون تاکسی زرده رو می‌بینی؟',.53,.613,2017),
('G','L','داداشم رُهام، هشت دقیقه پیش سوارش شد.',.54,.60,918),
('H','L','می‌شه برین دنبالش؟ کرایه‌ش با من.',.562,.571,445),
('I','R','سلام. می‌شه به لاله بگی من خوبم؟',.53,.583,215),
('J','P','این دفعه تاکسی رو دنبال نکن. تو آینه رو نگاه کن.',.56,.613,528),
('K','L','وای! تو هم داری دو تا خورشید می‌بینی؟',.681,.59,1408)]
def original(actor):
    return np.load(ROOT/'_work'/'voice'/(actor+'.npz'))['wav']
def synthetic(keys,f,speed=1.):
    # Use studio guide tracks generated for this game. Never use an unlicensed human performance.
    x=np.concatenate([np.r_[original(k),np.zeros(3500)] for k in keys.split()])
    x=ss.resample_poly(x,320,441)
    if abs(speed-1.)>.01:x=ss.resample(x,int(len(x)/speed))
    x=np.tanh(x*.127/np.sqrt(np.mean(x*x)))
    sf.write(f,x,16000)
def reference(actor):
    bank=dict(L='radio brother follow',R='back fake clone',P='what meter future',D='rooz incoming',T='ticket local5',A='local1 glow1',B='local0 glow0',C='local2 glow2',E='local3 glow3',F='local4 glow4',G='local5 glow5',H='local6 glow6',I='local7 glow7',J='local8 glow8',K='local9 glow9',M='local10 glow10',N='local11 glow11')
    if actor=='X':actor='P'
    path=cache/('source_'+actor+'.wav')
    if not path.exists():synthetic(bank[actor],path,dict(L=1.018,R=1.036,E=.945,I=1.024,J=.944,K=1.044).get(actor,1.))
    return path
def engine():
    torch.set_num_threads(5)
    device='cuda' if torch.cuda.is_available() else 'cpu'
    print('Using',device,flush=True)
    if device=='cuda':
        torch.set_float32_matmul_precision('high')
        torch.backends.cudnn.allow_tf32=True
    base=cb.VoiceEncoder()
    t=cb.T3(cb.T3Config.multilingual())
    g=cb.S3Gen()
    for module,fn in [(base,'ve'),(g,'s3gen'),(t,'t3_fa_expressive')]:
        print('Checking',fn,flush=True)
        data=load_file(str(cache/(fn+'.safetensors')))
        dif=module.load_state_dict(data,strict=False)
        print(str(dif)[:430],flush=True)
        assert all(k.endswith(('num_batches_tracked','position_ids','tokenizer.window')) for k in dif.missing_keys)
        module.eval().to(device);del data
    tokenizer=cb.MTLTokenizer(str(cache/'grapheme_mtl_merged_expanded_v1.json'))
    punc=cb.punc_norm
    cb.punc_norm=lambda s: s.strip() if s.strip().endswith('؟') else punc(s)
    return cb.ChatterboxMultilingualTTS(t,g,base,tokenizer,device)
def read(model,line,seed,exaggeration=.55,temp=.59,cfg=.49):
    torch.manual_seed(seed);random.seed(seed);np.random.seed(seed)
    x=model.generate(line,None,exaggeration=exaggeration,cfg_weight=cfg,temperature=temp,repetition_penalty=1.6)
    return x.detach().cpu().numpy().squeeze()
def produce(schedule,dest):
    model=engine()
    voice=None
    for key,who,line,emote,temp,seed in schedule:
        path=dest/(key+'.wav')
        if path.is_file():continue
        start=time.monotonic()
        if voice!=who:
            model.prepare_conditionals(str(reference(who)),exaggeration=emote)
            voice=who
        y=read(model,line,seed,emote,temp)
        sf.write(str(path),y,SR,subtype='PCM_16')
        print(key,who,line,round(len(y)/SR,2),'sec, generated in',round(time.monotonic()-start,1),flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--take',default='ABCDEFGHIJK')
    parser.add_argument('--wait',action='store_true')
    parser.add_argument('--sheet')
    parser.add_argument('--folder',default='reviews')
    args=parser.parse_args()
    if args.wait:
        until=time.time()+2400
        while time.time()<until and not (cache/'origin.json').exists():time.sleep(8)
    if args.sheet:
        import csv
        with open(args.sheet,encoding='utf-8-sig') as f:jobs=[(r['ID'],r['Role'],r['Farsi'],float(r['Emote']),float(r['Temperature']),int(r['Seed'])) for r in csv.DictReader(f,delimiter='\t')]
    else:jobs=[k for k in demo if k[0] in args.take]
    directory=cache/args.folder
    directory.mkdir(exist_ok=True)
    produce(jobs,directory)
