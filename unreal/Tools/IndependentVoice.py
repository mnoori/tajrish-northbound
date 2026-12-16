"""Original GPU audition loop for the Persian Aava 3B weights. No voice reference.
Weights are read locally after VoiceLabSource verifies them. Only the speech segment of
the vocabulary is projected. Reproducible seeds belong with the selected performance.
"""
import os,time,json,argparse,math,sys
from DialogueSource import cache
from pathlib import Path
import numpy as np
import torch
from torch.nn.functional import scaled_dot_product_attention as attend, linear,rms_norm,silu
from tokenizers import Tokenizer
from safetensors import safe_open
import soundfile as sf
from snac import SNAC
data=cache/'aava'
codec=cache/'snac'
gpu='cuda'
n=3072;head=128;attn=24;kv=8;layers=28;start=128256;audio=128266
def norm(x,w):return rms_norm(x,(n,),w,eps=1e-5)
def phase(length):
    f=500000.**(-torch.arange(0,128,2).float()/128.)
    wave=2*math.pi/f
    a=torch.clamp((8192./wave-1.)/3.,0.,1.)
    f=f*(a+(1-a)/32.)
    ang=torch.outer(torch.arange(length),f).to(gpu)
    return torch.cos(ang).bfloat16().contiguous(),torch.sin(ang).bfloat16().contiguous()
def rot(x,c,s):
    a,b=x.chunk(2,dim=-1)
    return torch.cat((a*c-b*s,b*c+a*s),dim=-1)
class Speaker:
    def __init__(self,maxlen=810,batch=4):
        self.maxlen=maxlen
        self.batch=batch
        assert (data/'origin.json').is_file() and (codec/'origin.json').is_file()
        voc=SNAC.from_config(codec/'config.json')
        voc.load_state_dict(torch.load(codec/'pytorch_model.bin',map_location='cpu',weights_only=True))
        self.decoder=voc.eval()
        self.lex=Tokenizer.from_file(str(data/'tokenizer.json'))
        files=json.loads((data/'model.safetensors.index.json').read_text())['weight_map']
        self.state=[[],[]]
        self.trunk=[]
        self.c,self.s=phase(maxlen)
        self.seq=torch.arange(maxlen,device=gpu)
        # Read a single, bounded tensor at a time. Repeated multi-GB Windows
        # file mappings can exhaust the system commit limit on a busy workstation.
        headers={}
        for name in sorted(set(files.values())):
            with (data/name).open('rb') as f:
                length=int.from_bytes(f.read(8),'little')
                if length>16000000:raise ValueError(name)
                headers[name]=length+8,json.loads(f.read(length))
        def matrix(layer):
            key=layer+'.weight';name=files[key]
            skip,meta=headers[name]
            rec=meta[key]
            start0,end0=rec['data_offsets']
            typ={'BF16':torch.bfloat16,'F16':torch.float16,'F32':torch.float32}[rec['dtype']]
            assert 0<=start0<end0<=(data/name).stat().st_size-skip
            assert end0-start0==math.prod(rec['shape'])*(4 if typ==torch.float32 else 2)
            raw=bytearray(end0-start0)
            with (data/name).open('rb') as f:
                f.seek(skip+start0)
                if f.readinto(raw)!=len(raw):raise ValueError(key)
            return torch.frombuffer(raw,dtype=typ).reshape(rec['shape'])
        self.emb=matrix('model.embed_tokens')
        self.proj=matrix('lm_head')[start:].contiguous().to(gpu)
        self.small=self.emb[start:].contiguous().to(gpu)
        self.norm=matrix('model.norm').to(gpu)
        for i in range(layers):
            def loaded(part):return matrix(f'model.layers.{i}.'+part)
            def fused(parts):return torch.cat([loaded(q) for q in parts],0).to(gpu)
            qkv=fused(['self_attn.'+p+'_proj' for p in 'qkv'])
            w=loaded('self_attn.o_proj').to(gpu)
            proj=fused(['mlp.gate_proj','mlp.up_proj'])
            down=loaded('mlp.down_proj').to(gpu)
            a,b=[loaded(j+'_layernorm').to(gpu) for j in ['input','post_attention']]
            self.trunk.append([a,qkv,w,b,proj,down])
            for side in self.state:side.append(torch.zeros((batch,kv,maxlen,head),dtype=self.emb.dtype,device=gpu))
        self.graph=None
        self.index=torch.tensor([0],device=gpu)
        self.words=torch.zeros(batch,dtype=torch.long,device=gpu)
        print('Speech model',self.emb.dtype,batch,round(torch.cuda.memory_allocated()/2**30,3),'GiB',flush=True)
    def forward(self,x,positions,prefill):
        b,t,_=x.shape
        c=self.c[positions];s=self.s[positions]
        mask=None if prefill else self.seq[None,None,None,:]<=positions
        for i,(a,qkv,w,z,gu,d) in enumerate(self.trunk):
            y=linear(norm(x,a),qkv)
            q,k,v=[e.transpose(1,2) for e in y.view(b,t,attn+2*kv,head).split((attn,kv,kv),dim=2)]
            q,k=rot(q,c,s),rot(k,c,s)
            if prefill:
                self.state[0][i][:,:,:t].copy_(k)
                self.state[1][i][:,:,:t].copy_(v)
            else:
                self.state[0][i].index_copy_(2,positions,k)
                self.state[1][i].index_copy_(2,positions,v)
                k,v=self.state[0][i],self.state[1][i]
            u=attend(q,k,v,attn_mask=mask,is_causal=prefill,enable_gqa=True)
            x=x+linear(u.transpose(1,2).reshape(b,t,n),w)
            gate,up=linear(norm(x,z),gu).chunk(2,dim=-1)
            x=x+linear(silu(gate)*up,d)
        return linear(norm(x[:,-1],self.norm),self.proj).float()
    def warmup(self):
        def fn():
            return self.forward(self.small[self.words[:,None]],self.index,False)
        s=torch.cuda.Stream()
        s.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(s):
            for _ in range(3):fn()
        torch.cuda.current_stream().wait_stream(s)
        self.graph=torch.cuda.CUDAGraph()
        with torch.cuda.graph(self.graph):
            self.scores=fn()
    def audition(self,line,seed,out,label,temp=.705,rep=1.11,limit=530,context=None):
        # Orpheus Persian prompt and interleaved SNAC codec tokens.
        before=time.monotonic()
        prompt=[128259,*self.lex.encode('aava: '+line,add_special_tokens=False).ids,128260,128261,128257]
        if context:
            # A continuation can condition a read on a preceding synthetic line.
            # Only use takes generated by this script, never speech from real people.
            text,key,style=context
            ids=np.load(out/(key+'.npy')).tolist()
            if style=='next':
                prompt=[128259,*self.lex.encode('aava: '+text,add_special_tokens=False).ids,128260,128261,128257,*ids,128258,128262]+prompt
            elif style=='cut':
                prompt=[128259,*self.lex.encode('aava: '+text+' '+line,add_special_tokens=False).ids,128260,128261,128257,*ids[:-14]]
            else:raise ValueError(style)
        torch.manual_seed(seed)
        inputs=self.emb[prompt].to(gpu)[None,:,:].expand(self.batch,-1,-1)
        T=len(prompt)
        logits=self.forward(inputs,self.seq[:T],True)
        done=torch.zeros(self.batch,dtype=torch.bool,device=gpu)
        old=torch.zeros_like(logits,dtype=torch.bool)
        history=[]
        for i in range(min(limit,self.maxlen-T-2)):
            new=torch.where(old,torch.where(logits>0.,logits/rep,logits*rep),logits)/temp
            vals,inds=torch.topk(new,50)
            weights=vals.softmax(-1)
            weights=weights.masked_fill(weights.cumsum(-1)-weights>.95,0.)
            # Gumbel sampling without a device synchronization per token.
            ix=(weights/torch.empty_like(weights).exponential_()).argmax(-1,keepdim=True)
            token=inds.gather(1,ix)
            old.scatter_(1,token,True)
            token=token.flatten()
            done.logical_or_((token==2)|(token==6))
            history.append(token)
            if i%14==0 and done.all().item():break
            self.index.fill_(T+i);self.words.copy_(token)
            self.graph.replay()
            logits=self.scores
        seq=torch.stack(history,dim=1).cpu().numpy()+start
        print('Read',line,'in',round(time.monotonic()-before,2),'s',flush=True)
        for j,ids in enumerate(seq):
            tail=np.where((ids==128258)|(ids==128262))[0]
            if len(tail):ids=ids[:tail[0]]
            np.save(out/(label+str(j)+'.npy'),ids)
            q=(ids[ids>=audio]-audio)
            if len(q)<42:
                print('short',label,j,ids[:16],flush=True);continue
            q=q[:len(q)//7*7].reshape(-1,7)%4096
            paths=[torch.from_numpy(q[:,g].reshape(1,-1).copy()).long() for g in [[0],[1,4],[2,3,5,6]]]
            y=self.decoder.decode(paths).flatten().cpu().numpy()
            sf.write(out/(label+str(j)+'.wav'),y,24000,subtype='PCM_16')
            print(label,j,round(len(y)/24000.,2),round(float(np.std(y)),3),flush=True)
@torch.inference_mode()
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--wait',action='store_true')
    parser.add_argument('--sheet')
    parser.add_argument('--folder',default='aavaTry')
    parser.add_argument('--batch',type=int,default=4)
    args=parser.parse_args()
    if args.wait:
        begin=time.monotonic()
        while time.monotonic()-begin<3600:
            if (data/'origin.json').is_file() and torch.cuda.mem_get_info()[0]>6.28*2**30:break
            time.sleep(7)
    torch.set_num_threads(4)
    print('Free GiB',torch.cuda.mem_get_info()[0]/2**30,flush=True)
    out=cache/args.folder;out.mkdir(exist_ok=True)
    lab=Speaker(batch=args.batch)
    lab.warmup()
    if args.sheet:
        import csv
        with open(args.sheet,encoding='utf-8-sig') as f:jobs=[(r['Farsi'],int(r['Seed']),r['ID'],float(r['Temperature'])) for r in csv.DictReader(f,delimiter='\t')]
    else:
        jobs=[
            ('ببخشین، اون تاکسی زرده رو می‌بینین؟',1405,'question',.701),
            ('آقا! آقا یه لحظه! می‌شه برین دنبال اون تاکسی زرده؟',817,'moment',.759),
            ('داداشم تو اون تاکسیه. می‌شه برین دنبالش؟',2239,'family',.645),
            ('وای، صبر کن ببینم. تو هم داری دوتا خورشید می‌بینی؟',1750,'sky',.709)]
    for line,seed,k,temp in jobs:
        if (out/(k+str(args.batch-1)+'.wav')).exists():continue
        lab.audition(line,seed,out,k,temp,limit=int(min(725,165+len(line)*9)))
if __name__=='__main__':main()
