"""Create the 90 second broadcast edit and human-readable cue sheet.
Usage: python Tools/ChenarProof.py <output-folder>
Music and voice stems are never rewritten here.
"""
from ChenarStudio import *
import argparse,shutil,re

def window(path,t,length):
    with sf.SoundFile(path) as fp:
        assert fp.samplerate==sr
        fp.seek(secs(t))
        return fp.read(secs(length),dtype='float32',always_2d=True)
def match(x,target):
    return x*(db(target)/max(energy(x),.0001))

def sampler(output):
    n=secs(90)
    bed=np.zeros((n,2),dtype=F)
    host=np.zeros_like(bed)
    fx=np.zeros_like(bed)
    cuts=[]
    def splice(song,at,start,length,level=0.,a=.018,r=.108,pre=.0):
        path=audio/('FM%02d.wav'%song)
        before=min(pre,start)
        x=window(path,start-before,length+before)
        panadd(bed,fade(x,a,r),at-before,db(level))
        cuts.append((song,at,start))
        return at+length
    def voice(song,at,gain):
        x=read(audio/('DJ%02d.wav'%song))
        panadd(host,x,at,db(gain))
        panadd(host,filt(x,312,4620),at+.157,db(gain-23.),.37)
    def field(k,at,start,length,level,a=.3,r=1.3):
        y=sample(k,False)[secs(start):secs(start+length)]
        x=match(filt(y,68,13200),level)
        panadd(fx,fade(x,a,r),at,1.)
        sample.cache_clear()
    def retune(at,amp=1.):
        # Brief RF hiss and switch, aligned with the downbeat of the next cut.
        t=timebase(.317);rng=np.random.default_rng(round(at*sr))
        q=np.sin(tau*(t*483+t*t*1210.))*np.exp(-t*9.3)
        x=norm(filt(rng.standard_normal(len(t),dtype=F),572,9837),.097)
        x*=.55+.45*np.cos(tau*t*10.)
        panadd(fx,fade(x+q*.044,.138,.099),at-.278,amp,.106)
        panadd(fx,beat('stick',1),at-.143,.255*amp,-.34)
    def up(at,amp=.32):
        y=beat('splash',2)[:secs(1.043)][::-1].copy()
        panadd(fx,fade(y,.371,.015),at-len(y)/sr,amp,-.278)
        panadd(fx,beat('crash',1),at,amp*.65,.21)
    field('tehran',0,75.18,4.52,-25.4,.142,3.03)
    field('rain',0,6.4,5.4,-34.,.29,3.4)
    retune(.911,.846)
    t=splice(1,.669,0,1.16+2*120/91.,5.57,r=.21)
    voice(1,.599,3.37)
    up(t,.225)
    t=splice(1,t,1.16+24*120/91,12*120/91.,.17,pre=.047)
    field('tehran',t-1.36,53.42,5.,-32.,.56,2.17)
    retune(t,1.22)
    voice(3,t-.871,3.12)
    t=splice(3,t,.22+8*240/108.,8*240/108.,.394,r=.19,pre=.046)
    up(t,.367)
    t=splice(8,t,.271+16*240/136,8*240/136.,.36,pre=.054)
    retune(t,.824)
    t=splice(7,t,.312+24*120/108,8*120/108.,-.386,r=.192,pre=.069)
    up(t,.322)
    t=splice(5,t,.174+23*210/110.68,8*210/110.68,.23,r=.282,pre=.081)
    field('tehran',t-1.411,77.2,7.42,-26.2,.601,3.24)
    field('rain',t-.384,42.8,90.-t+.384,-32.47,1.117,1.98)
    up(t,.154)
    t=splice(10,t,127.03,90.-t,1.756,a=.393,r=1.323)
    voice(6,83.829,1.83)
    print('Edits',[(j,round(d,3),round(s,3)) for j,d,s in cuts],flush=True)
    # Leave the original instrumental dynamics intact beneath the station IDs.
    e=maximum_filter1d(envelope(host),102)
    gain=gaussian_filter1d(np.clip(1.047-1.81*e,.587,1.),24.7)
    weight(bed,np.minimum(gain,1.),220)
    bus=bed+host+fx
    del bed,host,fx
    bus=filt(bus,26,18500)
    bus=match(bus,-17.92)
    limit(bus,.773)
    fade(bus,.045,.73)
    tmp=cache/'Showreel.wav'
    write(tmp,bus)
    label=output/'Radio-Chenar.mp3'
    args=['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-i',str(tmp),
          '-codec:a','libmp3lame','-b:a','320k','-id3v2_version','3',
          '-metadata','title=Radio Chenar · رادیو چنار',
          '-metadata','album=Tajrish · Second Sun',
          '-metadata','artist=Radio Chenar',
          '-metadata','comment=Broadcast sampler. Source recordings, artists and licenses in Credits.md.']
    subprocess.run(args+[str(cache/label.name)],check=True)
    shutil.copyfile(cache/label.name,label)
    return label

def credits(output):
    source=art/'Credits.md'
    shutil.copyfile(source,output/'Credits.md')
    paper=source.read_text(encoding='utf8')
    plain=[]
    for row in paper.splitlines():
        if row.startswith('| ---'):continue
        row=re.sub(r'^#+ ','',row)
        row=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',r'\1 (\2)',row)
        if row.startswith('|'):row=row.strip('| ')
        plain.append(row)
    (art/'Credits.txt').write_text('\n'.join(plain)+'\n',encoding='utf8')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    args.output.mkdir(exist_ok=True,parents=True)
    print(sampler(args.output))
    credits(args.output)
if __name__=='__main__':main()
