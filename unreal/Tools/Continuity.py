"""Optional offline tone-colour pass on the new fictional performances.
Requires ContinuitySource with verified MIT code and tensor data.
Never accepts a user's voice or an arbitrary source recording.
"""
from DialogueEdit import *
import torch,json
repo=cache/'continuity'
sys.path.insert(0,str(repo/'python'))
from openvoice.models import SynthesizerTrn
@torch.inference_mode()
def setup():
    torch.set_num_threads(3)
    torch.manual_seed(1405)
    config=json.loads((repo/'converter'/'config.json').read_text())
    assert config['data']['sampling_rate']==SR
    mdl=SynthesizerTrn(0,513,n_speakers=0,**config['model'])
    d=torch.load(repo/'converter'/'checkpoint.pth',map_location='cpu',weights_only=True)
    a,b=mdl.load_state_dict(d['model'],strict=False)
    print('Matching',len(a),len(b),flush=True)
    if len(a)>0:print(str(a[:5]),flush=True)
    return mdl.eval()
def stft(x):
    v=torch.tensor(x,dtype=torch.float).reshape(1,1,-1)
    v=torch.nn.functional.pad(v,(384,384),mode='reflect').squeeze(1)
    return torch.stft(v,1024,256,1024,torch.hann_window(1024),center=False,return_complex=True).abs().clamp_min(1e-5)
@torch.inference_mode()
def matching(mdl,source,target,tau=.25):
    spec=stft(source)
    order=torch.tensor([spec.size(2)])
    s=mdl.ref_enc(spec.transpose(1,2)).unsqueeze(-1)
    y=mdl.voice_conversion(spec,order,sid_src=s,sid_tgt=target,tau=tau)[0].ravel().cpu().numpy()
    return vocal(y)
def target(mdl,role):
    refs={'L':['family0','nextcab1','a_reunion1'],'R':['family2','a_choice2','a_suns2'],'P':['driver1','a_leave1','a_meter0'],'D':['driver1']}
    return mdl.ref_enc(stft(np.concatenate([read(s) for s in refs[role]])).transpose(1,2)).unsqueeze(-1)
@torch.inference_mode()
def produce():
    mdl=setup()
    folder=cache/'consistent'
    folder.mkdir(exist_ok=True)
    for role in 'LRP':
        jobs=[k for k in (sys.argv[1:] or list(takes)) if takes[k][0]==role and select(k)]
        if not jobs:continue
        look=target(mdl,role)
        for k in jobs:
            x=read(select(k))
            y=matching(mdl,x,look)
            sf.write(folder/(k+'.wav'),y,SR,subtype='PCM_16')
            print(k,round(len(y)/SR,2),flush=True)
if __name__=='__main__':produce()
