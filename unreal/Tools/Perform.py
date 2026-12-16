"""Produce locally voiced lines and real, synchronized jaw + rounding tracks from ONNX alignments.
Dialogue and facial curves are baked together. The game never runs inference or needs a network."""
from Screenplay import *
from ReadThrough import *
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
import hashlib,re,sys
vo=ROOT/'Art'/'Audio'
vo.mkdir(exist_ok=True,parents=True)
SR=22050
cast=dict(L=(2,.924),R=(3,1.),D=(1,.914),T=(0,.98),P=(4,.977),X=(4,.977),
    A=(1,.97),B=(5,1.04),C=(4,1.02),E=(2,.977),F=(6,1.055),G=(0,1.),H=(3,.9),I=(1,.929),J=(5,1.1),K=(2,1.),M=(4,.97),N=(0,.89))
alter={
'hello': [('zˈardeː','zardˈe')],
'follow':[('kerˈɑjat','kerˈɑjat')],
'radio':[('lˈɑlam','lˈɑlɑm'),('ʃomˈɑram','ʃomˈɑram'),('hˈɑ','jˈɑ')],
'future':[('hˈaʃt vˈa','hˈaʃto'),('bist vˈa','bˈisto'),('hˈefdah ˈaːst','hefdˈast')],
'hi':[('miʃˈah','miʃˈe')],
'pull':[('dʒˌelovjˈee','dʒelˈoje')],
'rooz':[('xˌadamˈɑte','xˌadamˈɑte')],
'bird1':[('ˈaːvalˌi','avvalˈi'),('moʔˈalem','moʔallˈem')],
'bird3':[('vˈa','va')],
'refund':[('hˈam rˈu','hamˈe ro')],
'tail':[('fˈɑselˌat rˈu','fɑselˈato')],
'wrong':[('nˈote','nˈote')],
'puzzle':[('pˌaravˈandeː','parvˈande')],
'crack':[('hezˈɑr vˈa dˈovjest','hezˈɑro divˈist')],
'halt':[('tˌaq1alˈobi','taq1allobˈi')],
'melon':[('nˈah','nˈa')],
'swifts':[('tˈadʒriʃ','tadʒrˈiʃ'),('mˈijɑn','mijˈɑn')],
'reunion':[('nˌabinˈamet','nabˈinamet')],
'suns':[('tˌavalˈodet','tavallˈodet')],
'readyA':[('taˈaʔjid','taʔjˈid')],
'readyB':[('pelˈɑkhɑjˈee','pelɑkhˈɑje')],
'stopped':[('hˈamehjˈe','hamˈeje'),('pelˈɑkhɑjˈee','pelɑkhˈɑje')],
'both':[('pˌaravˈandeː','parvˈande')],
'message':[('hˈaʃt vˈa','hˈaʃto'),('bist vˈa','bˈisto')],
'sky':[('sˈi mˈorq1eh','simˈorq1e')],
'birthday':[('fˈuːteʃ','fˈuteʃ')],
'local1':[('bastˈani z','bastanˈije z')],
'glow1':[('bastˈanimˈuː','bastanˈimo')],
'local3':[('bˈuːj n','bˈuje n')],
'glow3':[('nonˈavˈɑiː','nunvˈɑji')],
'local4':[('dˈonbɑl','donbˈɑle')],
'local5':[('hˈavɑjˌe','havˈɑje'),('tʃˈiz dˈiɡeːˈast','tʃˈize diɡˈast')],
'glow5':[('vˈaq1t ˈaːks','vˈaq1te ˈaks')],
'local7':[('ʃˈɑxeː jˈɑs bˈabr','ʃˈɑxe jˈɑs bebˈar'),('mˈehmun m','mehmˈune m')],
'glow9':[('dʒˈozv barn','dʒˈozve barn')],
'glow10':[('q1ˈad j','q1ˈade j')],
'glow11':[('miɡˈah','miɡˈe')]}
def ipa(v,key,reading):
    for phonemes in v.phonemize(reading):
        out=''.join(phonemes)
        for a,b in alter.get(key,[]):out=out.replace(a,b)
        for a,b in [('rˈu ','ro '),('ˈaːz ','az '),(' bˈeh ',' be '),(' hˈam ',' ham '),(' dˈo ',' do '),('jˈeh ','je '),('sˈeh ','se '),('eːh','eh')]:
            out=out.replace(a,b)
        out=re.sub(r'eh(?= |[?!.,]|$)','e',out)
        yield out
def shape(key):
    if key in 'mbp':return .015,0
    if key in 'ɑaɒæʌ':return .94,.02
    if key in 'oɔø':return .61,.82
    if key in 'uʊ':return .32,.98
    if key in 'eiɪ':return .42,-.44
    if key in 'vf':return .13,-.27
    if key in 'szʃʒ':return .14,.33
    if key in 'rdltnɾ':return .245,-.15
    if key in 'χqɡkx':return .475,.02
    if key in '.,!?^$ ':return 0.,0
    return .29,.0
def performance(v,k,text,actor,tempo):
    (i,pace)=cast[actor]
    cfg=SynthesisConfig(speaker_id=i,noise_scale=.52,length_scale=pace*tempo,noise_w_scale=.57)
    audio=[];motion=[]
    for ph in ipa(v,k,text):
        ids=v.phonemes_to_ids(list(ph))
        wav,lens=v.phoneme_ids_to_audio(ids,cfg,True)
        # Stress and length controls are coarticulated with the relevant vowel.
        shapes=[];pos=0
        for n,sy in enumerate('^'+ph+'$'):
            ns=len(v.config.phoneme_id_map.get(sy,[]))
            if ns==0:continue
            if sy!='$':ns+=1
            at=int(lens[pos:pos+ns].sum());pos+=ns
            if sy in 'ˈˌ' and n<=len(ph)-1:sy=ph[n]
            elif sy in 'ː1' and n>=2:sy=ph[n-2]
            shapes.extend([shape(sy)]*at)
        assert pos==len(ids)
        m=np.zeros((len(wav),2));m[:min(len(shapes),len(m))]=np.array(shapes[:len(m)])
        wav/=max(.1,np.max(np.abs(wav)))
        voiced=np.where(np.abs(wav)>.021)[0]
        a=max(0,voiced[0]-1250);b=min(len(wav),voiced[-1]+1550)
        wav=wav[a:b];m=m[a:b]
        if audio:
            audio.append(np.zeros(int(SR*.121)));motion.append(np.zeros((int(SR*.121),2)))
        audio.append(wav);motion.append(m)
    y=np.concatenate(audio)
    z=np.concatenate(motion)
    env=np.sqrt(np.maximum(.0,ss.fftconvolve(y*y,np.hanning(1102)/551.,'same')))
    screen=np.clip(maximum_filter1d(env,700)*38,0,1)
    z[:,0]*=screen
    z=gaussian_filter1d(z[::20],24.,axis=0,mode='constant')
    # 50 Hz, 24ms anticipation for lips and 25ms smoothing.
    f=np.minimum(len(z)-1,((np.arange(0,len(y),SR/50)+540)/20).astype(int))
    return y,z[f]
def eq(y,low,hi):
    return ss.sosfilt(ss.butter(2,[low,hi],btype='bandpass',fs=SR,output='sos'),y)
def tap(y,ms):
    n=round(SR*ms*.001)
    return np.pad(y,(n,0))[:len(y)]
def master(y,actor):
    y=eq(y,105 if actor in 'LADGTI' else 75,9150)
    y+=eq(y,2150,6120)*.156
    if actor in ('D','X','T'):
        y=eq(y,230 if actor=='D' else 312,6300 if actor=='D' else 4090)
        t=np.arange(len(y))/SR
        if actor=='D':
            # A benign, little brass resonator. Keep consonants legible.
            a=np.interp(t+.00133*np.sin(2*np.pi*4.93*t),t,y)
            y=y*(.92+.198*np.sin(2*np.pi*49*t))+a*.39+tap(y,23)*.18
        elif actor=='X':y=y+.18*tap(y,86)+.083*tap(y,135)
    mod=np.sqrt(np.maximum(.00001,ss.fftconvolve(y*y,np.hanning(3001)/1500.,'same')))
    y*=np.clip((.072/(mod+.012))**.63,.53,1.67)
    y=np.tanh(y*.138/np.sqrt(np.mean(y*y)))
    n=int(.011*SR)
    y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n)
    return np.clip(y,-.904,.904)
def speak():
    memo=ROOT/'_work'/'voice';memo.mkdir(exist_ok=True)
    origin=hashlib.sha256(Path(__file__).read_bytes()).digest()
    v=None;report=[]
    for k,(actor,fa,en,r,t) in takes.items():
        name='VO_'+k
        code=hashlib.sha256(origin+str((k,actor,r,t)).encode()).hexdigest()
        cached=memo/(k+'.tag')
        anim=memo/(k+'.npz')
        wav=vo/(name+'.wav')
        if not cached.exists() or not wav.exists() or cached.read_text()!=code or k in sys.argv[1:]:
            if v is None:v=PiperVoice.load(local/'model.onnx',include_alignments=True)
            if k=='leave':
                a=np.load(str(memo/'mirror.npz'));y=a['wav'];z=a['pose']
            else:y,z=performance(v,k,r,actor,t)
            np.savez_compressed(anim,wav=y,pose=z)
            snd=master(y,actor)
            sf.write(str(wav),snd,SR,subtype='PCM_16')
            cached.write_text(code)
            print(name,round(len(y)/SR,3),flush=True)
        else:z=np.load(str(anim))['pose']
        seconds=sf.info(str(wav)).duration
        values=np.clip(np.rint((z+[0,1])*[255,127]),0,255).astype(np.uint8)
        report.append(f'{k}\t{actor}\t{seconds:.5f}\t{values.tobytes().hex()}')
    (ROOT/'Content'/'Drive'/'lines.tsv').write_text('\n'.join(report)+'\n',encoding='utf8')
    print(len(takes),'lines')
if __name__=='__main__':speak()
