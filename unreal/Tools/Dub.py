"""Create the game-ready 16-bit mono delivery and 50 Hz speech poses.
All reads were recorded locally by our offline tools. No models ship in the game.
Optional replacement WAV and .mouth files override each line independently at runtime.
"""
from DialogueEdit import *
from Screenplay import local_cast,names
from Perform import master
from scipy.linalg import solve_toeplitz
import json,shutil,hashlib
source=ROOT/'Art'/'Audio'
staging=ROOT/'_work'/'dub'
original=ROOT/'_work'/'first_read'
tracks=ROOT/'Content'/'Drive'/'lines.tsv'
# Each sparse edit only changes the indicated take. time codes in the waveform's original time base.
from PeopleSpeak import phrases
street={k+str(i):'avenue/'+k+str(i) for k in phrases() for i in range(12)}
for key in ('counter','puffs','walnuts','roses',*('pastry'+str(i) for i in range(12))):street[key]='bakery/'+key
for key in ('pastry4','pastry8','counter','walnuts'):street[key]='bakery2/'+key
for key in ('great0', 'memory1', 'pool1', 'pool2', 'pool3', 'early3', 'memory7', 'pool7', 'evening7', 'water7', 'upstairs9', 'evening9', 'memory8'):street[key]='avenue2/'+key
robot={}
for key in ('deck4', 'gate10', 'deck11'):street[key]='avenue3/'+key
# Times in seconds in the cut clips, including lead room. Contact is modeled
# separately from the open jaw, so the lip edges can meet before a vowel.
closures={
 'hello':(.026,.155,1.583,1.74),
 'brother':(.408,1.024),
 'follow':(.022,.254,.625,1.708,1.859),
 'radio':(.32,.532,1.645,1.845,2.163,2.609,2.745),
}
def speechpose(samples,actor,key=''):
    # An all-pole vocal tract estimate and spectral flux give a two-control
    # approximation of jaw and rounding at 50 Hz, with natural anticipation.
    sr=11025
    raw=ss.resample_poly(samples,1,2)
    N=int(np.ceil(len(samples)/(SR/50.)))
    x=np.pad(raw,540)
    y=np.r_[x[0],x[1:]-.951*x[:-1]]
    ind=np.rint(np.arange(N)*sr/50.).astype(int)[:,None]+540+int(.017*sr)+np.arange(-215,216)[None,:]
    win=np.hanning(ind.shape[1])
    frames=y[ind]*win
    r=np.fft.irfft(np.abs(np.fft.rfft(frames,1024))**2)[:,:14]
    r[:,0]=r[:,0]*1.0024+1.e-9
    den=np.array([np.r_[1.,solve_toeplitz(ac[:-1],-ac[1:])] for ac in r])
    mag=1./np.maximum(np.abs(np.fft.rfft(den,512)),.018)
    hz=np.fft.rfftfreq(512,1./sr)
    overall=np.abs(np.fft.rfft(x[ind]*win,512))**2
    def energy(low,high):return np.maximum(1.e-9,overall[:,(hz>=low)&(hz<high)].sum(1))
    first,second,hiss=energy(111,1030),energy(1030,3120),energy(3120,5460)
    power=np.sqrt(first+second+hiss)
    weight=np.clip(power/np.maximum(1.e-4,np.percentile(power,84)),0.,1.7)
    gate=np.clip((weight-.043)*4.8,0.,1.)
    # Use the low-frequency envelope peak only in voiced regions.
    high_voice=actor in 'LAEGIKN'
    scale=1.105 if high_voice else .977
    def moment(a,b):
        z=(hz>=a*scale)&(hz<b*scale)
        w=mag[:,z]**3.1
        return np.sum(w*hz[None,z],axis=1)/(w.sum(1)*scale)
    f1,f2=moment(198,907),moment(833,2630)
    high=np.clip((f1-248.)/493.,0.,1.)
    back=np.clip((1511.-f2)/544.,-.81,1.)
    h=np.clip((hiss/(hiss+first+second)-.082)*2.98,0.,1.)
    quiet=np.clip((energy(75,335)/energy(75,2330)-.711)*4.,0.,1.)
    aperture=(.25+.691*high)*(.618+.388*np.sqrt(weight))
    aperture=gate*aperture*(1.-.696*h)*(1.-.719*quiet)
    vowels=back*(1.-.85*high)*(1.-h)*(1.-quiet)+h*.114
    rounded=gaussian_filter1d(vowels*gate,1.12,mode='constant')
    openness=gaussian_filter1d(aperture,.826,mode='constant')
    # Retain short closures and keep the rest pose at the edit points.
    openness*=.59+.41*gaussian_filter1d(gate,.57,mode='constant')
    z=np.stack([np.clip(openness*1.225,0.,.994),np.clip(rounded*1.42,-.80,.98)],axis=1)
    # Voiced nasals sit below the first formant. Preserve a small aperture
    # for n and ng. Only the hand-timed bilabials get total lip contact.
    z[0]*=.17;z[-1]*=.0
    contact=quiet*gate*(1.-h)*np.clip(1.-high*1.73,0.,1.)
    contact=gaussian_filter1d(contact,.775,mode='constant')*.39
    contact*=np.clip((.24-z[:,0])*6.,0.,1.)
    if key in closures:
        contact*=.43
        t=np.arange(N)/50.
        for cue in closures[key]:
            u=t-cue
            w=np.exp(-.5*(u/np.where(u<0.,.026,.021))**2)
            contact=np.maximum(contact,.834*w)
            z*=np.maximum(.0,1.-1.43*w)[:,None]
    contact[-1]=.0
    assert np.isfinite(z).all() and np.isfinite(contact).all()
    return z,contact
def resolve(k,actor):
    if actor in 'LRPX':
        ref='leave' if actor=='X' else k
        raw,f=sf.read(cache/'consistent'/(ref+'.wav'))
        assert f==SR
        # Keep the low range from the continuity pass and restore the original
        # unvoiced consonants from the same read. The time bases agree to one codec hop.
        direct=read(select(ref))
        assert abs(len(raw)-len(direct))<=512,(k,len(raw),len(direct))
        raw=np.pad(raw,(0,max(0,len(direct)-len(raw))))[:len(direct)]
        split=ss.butter(3,3610 if actor=='L' else 2730,fs=SR,btype='highpass',output='sos')
        raw=raw+ss.sosfiltfilt(split,direct-raw)*.802
        return raw,{'final':'consistent/'+ref,'source':select(ref)}
    if actor in local_cast:choice=street.get(k,'street/'+k)
    else:choice=robot.get(k,select(k))
    assert choice,k
    return read(choice),{'source':choice}
def build():
    staging.mkdir(exist_ok=True);original.mkdir(exist_ok=True)
    if not (original/'lines.tsv').exists():
        for p in source.glob('VO_*.wav'):shutil.copyfile(p,original/p.name)
        shutil.copyfile(tracks,original/'lines.tsv')
    rows=[];measure={}
    for k,(actor,fa,en,*_) in takes.items():
        x,origin=resolve(k,actor)
        a=master(x,actor)
        z,pressure=speechpose(x,actor,k)
        sec=len(a)/SR
        assert .48<sec<11. and np.isfinite(a).all() and np.max(np.abs(a))<.97,(k,sec)
        assert np.max(z[:,0])>.15,k
        f=staging/('VO_'+k+'.wav')
        sf.write(f,a,SR,subtype='PCM_16')
        values=np.clip(np.rint((z+[0,1])*[255,127]),0,255).astype(np.uint8)
        p=np.rint(pressure*255).astype(np.uint8).tobytes().hex()
        rows.append(f'{k}\t{actor}\t{sec:.5f}\t{values.tobytes().hex()}\t{p}')
        measure[k]=dict(actor=actor,fa=fa,en=en,read=origin,duration=round(sec,4),jaw=round(float(z[:,0].max()),4),sha256=hashlib.sha256(f.read_bytes()).hexdigest())
    for k in takes:
        fn='VO_'+k+'.wav'
        if not (source/fn).is_file() or (source/fn).read_bytes()!=(staging/fn).read_bytes():shutil.copyfile(staging/fn,source/fn)
    tracks.write_text('\n'.join(rows)+'\n',encoding='utf8')
    (staging/'performance.json').write_text(json.dumps(measure,ensure_ascii=False,indent=2),encoding='utf8')
    print(len(measure),'lines',round(sum(v['duration'] for v in measure.values()),1),'seconds. 22.05 kHz, 50 Hz lip animation.')
if __name__=='__main__':build()
