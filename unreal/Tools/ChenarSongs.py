"""Original scores and performances for the local Radio Chenar playlist.
Run with the project's audio Python (uses numpy, scipy and soundfile).
All offsets inside a bar are eighth notes. Absolute offsets are in seconds.
"""
from ChenarStudio import *
from dataclasses import dataclass
import argparse,time

titles=['Chenar','Shomal','Neon Taxi','Aab o Aayeneh','Peyk','Blue Hour','Gilas','Valiasr','Haft','Last Light']
persian=['چنار','شمال','تاکسی نئون','آب و آینه','پیک','ساعت آبی','گیلاس','ولیعصر','هفت','آخرین نور']
dj=[
 ('slow1_leaf2a1','رادیو چنار، از دل تهران.'),
 ('slow1_friends2a1','سلام به همه‌ی اونایی که توی راهن.'),
 ('window2','شیشه رو بده پایین، صدا رو ببر بالا.'),
 ('slow1','عجله نکن، هنوز وقت داریم.'),
 ('groove2','با آهنگ بعدی بریم یه دوری بزنیم.'),
 ('slow1_here2a1','اینجا تهرانه، رادیو چنار.'),
 ('slow1_where2a2','کجای شهری؟ ما که هنوز تو ترافیکیم.'),
 ('slow1_radio2a1','شما دارین به رادیو چنار گوش می‌دین.'),
 ('slow1_short2a1','اینجا رادیو چنار.'),
 ('radio2','رادیو چنار.')]
def station_ids():
    """Keep independently timed announcer stems so the player's Voice slider works."""
    import shutil
    src=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work'/'localdub'/'chenar'
    raw=art/'Station'
    raw.mkdir(parents=True,exist_ok=True)
    duration=[]
    for i,(name,line) in enumerate(dj):
        dst=raw/(name+'.wav')
        if not dst.exists():shutil.copyfile(src/dst.name,dst)
        x=read(dst);x=filt(x,107,10300)
        # Band-limited, close mic, small FM compression. Avoid rushing syllables.
        rms=envelope(x);e=gaussian_filter1d(rms,4.)
        v=np.clip((.109/np.maximum(.026,e))**.52,.47,2.35)*(.09+.91*sbend((e-.004)/.022))
        weight(x,v,220)
        x=norm(x,.37)
        x=np.tanh(x*1.42)
        x+=.176*filt(x,3200,5680)
        y=np.zeros(len(x)+secs(.58),dtype=F)
        panadd(y,x,.292,1.)
        panadd(y,filt(x,410,4200),.380,.071)
        panadd(y,filt(x,310,3450),.463,.034)
        y*=db(-18.7)/energy(y)
        limit(y);fade(y,.12,.19)
        duration.append(len(y)/sr)
        write(audio/('DJ%02d.wav'%(i+1)),y)
    (raw/'program.json').write_text(json.dumps([{'number':i+1,'short':titles[i],'title':persian[i],'voice':dj[i][0],
                           'line':dj[i][1],'duration':duration[i]} for i in range(len(dj))],ensure_ascii=False,indent=2)+'\n',encoding='utf8')

# root, chord tones. Use closed or drop-two voicings around the vocal register.
spelling={'C':0,'Cs':1,'Db':1,'D':2,'Eb':3,'E':4,'F':5,'Fs':6,'Gb':6,'G':7,'Gs':8,'Ab':8,'A':9,'Bb':10,'B':11}
harmony={'':[0,4,7],'m':[0,3,7],'6':[0,4,7,9],'m6':[0,3,7,9],'sus':[0,5,7,10],'2':[0,2,7],
 '7':[0,4,7,10],'M7':[0,4,7,11],'m7':[0,3,7,10],'m9':[0,3,7,10,14],'9':[0,4,7,10,14],
 'M9':[0,4,7,11,14],'a9':[0,4,7,14],'ma9':[0,3,7,14],'h':[0,3,6,10],'o':[0,3,6,9],
 '13':[0,4,10,14,21],'d':[0,7,12],'aug':[0,4,8,10],'b9':[0,4,10,13]}
@lru_cache(None)
def chord(name):
    root=name[:2] if name[:2] in spelling else name[0]
    r=spelling[root]
    bass=r+36 if r<=3 else r+24
    tones=harmony[name[len(root):]]
    return bass,[v+r for v in tones]
def fold(note,low):
    return low+(note-low)%12
def voice(notes,low=54):
    return sorted(set(fold(n,low) for n in notes))
def lane(s):return [list(map(float,e.split())) for e in s.split('|')]
def chart(s):
    fields=s.split()
    assert len(fields)==8,fields
    return [chord(n) for n in fields]
def drumline(src):
    return [[float(x) for x in token.split(':')] for token in src.split()]
def line(s):
    """One line of eighth-note start, MIDI pitch, optional length and gain."""
    result=[]
    for i,bar in enumerate(s.split('|')):
        notes=[tuple(map(float,x.split(':'))) for x in bar.split()]
        result.append(notes)
    assert len(result)==8,s
    return result
def human(shift=.0):return shift
class Program:
    def __init__(self,num,bpm,beats,count,unit=2,swing=0.,tail=3.41,pre=.26,preview=0):
        self.num=num;self.name=titles[num-1]
        self.u=60./bpm/unit
        self.bpm=bpm;self.beats=beats;self.bars=count*8
        self.pre=pre;self.swing=swing
        self.len=self.bars*beats*self.u+tail+pre
        self.rng=np.random.default_rng(1405101+num)
        self.n=0;self.ps=0.
        self.preview=preview
        seconds=self.len if not preview else min(self.len,preview)
        self.frames=secs(seconds)
        self.music=np.zeros((self.frames,2),dtype=F)
        self.kit=np.zeros_like(self.music)
        self.front=np.zeros_like(self.music)
        self.events=0;self.used=set()
        print(f'{self.num:02d} {self.name} {bpm} bpm · {self.bars} bars · {self.len:.2f} s',flush=True)
    def bar(self,n):
        self.n=n;self.ps=self.pre+n*self.beats*self.u
        return self.ps<self.frames/sr
    def when(self,at):
        swing=self.swing*(1.-math.cos(tau*at))*.5
        return self.ps+(at+swing)*self.u
    def put(self,kind,at,key,length,amp,pan=.0,lead=False,jitter=.008,bend=.0):
        if amp<=.0005:return
        t=self.when(at)+self.rng.uniform(-jitter,jitter)
        if t>=self.frames/sr:return
        x=play(kind,key,max(.022,length*self.u),self.events,bend)
        self.events+=1;self.used.add(kind)
        if kind in ('violin','cello'):t-=.037
        if kind in ('horn','brass','flute','mute'):t-=.013
        panadd(self.front if lead else self.music,x,t,amp*self.rng.uniform(.936,1.064),pan)
    def drum(self,kind,at,amp,p=.0,jitter=.004):
        if amp<.001:return
        t=self.when(at)+self.rng.uniform(-jitter,jitter)
        if t>=self.frames/sr:return
        self.used.add(kind);self.events+=1
        v=beat(kind,int(self.rng.integers(0,3)))
        panadd(self.kit,v,t,amp*self.rng.uniform(.927,1.073),p)
    def playbar(self,kind,notes,amp,pan=.0,offset=.0,octave=0,accent=True,grace=.0,vel=.94):
        for j,row in enumerate(notes):
            at,k=row[:2];k+=octave
            stop=self.beats if j==len(notes)-1 else notes[j+1][0]
            dur=row[2] if len(row)>2 else max(.09,(stop-at)*vel)
            level=amp*(row[3] if len(row)>3 else 1. if j==0 else .91)
            hold=kind in ('tar','setar')
            bend=.0
            if kind in ('flute','lead','mute') and j==0:bend=.406
            if accent and grace and self.rng.uniform()<grace and dur>.48:
                self.put(kind,at+offset-.194,k-(.675 if hold else 1.),.109,level*.451,pan-.046,accent)
            self.put(kind,at+offset,k,dur,level,pan,accent,.009,bend)
            if hold and dur>1.42:
                # Measured riz on long notes, with alternating picks.
                for q in range(1,min(11,int(dur*self.u/.091))):
                    self.put(kind,at+offset+q*.09/self.u,k+.04*(-1)**q,.12,level*(.56 if q%2 else .393)*(.93**q),pan+.116,accent,.005)
    def strings(self,notes,amp,low=58,start=-.178,length=None):
        for j,k in enumerate(voice(notes,low)):
            self.put('violin' if k>=60 else 'cello',start+.069*j,k,length or self.beats,amp*(.78 if j==1 else 1.),-.51+.298*j)
    def chord(self,kind,notes,at,amp,length,pan=-.36,low=54,rake=.028):
        voicing=voice(notes,low)
        for j,k in enumerate(voicing):
            self.put(kind,at+j*rake,k,length,amp*(1. if j==len(voicing)-1 else .825),pan-.09+.063*j)
    def horn(self,notes,at,amp,duration=.397):
        v=voice(notes,61)
        self.put('brass',at,v[-1],duration,amp,.26)
        self.put('brass',at+.047,v[-2],duration,.662*amp,-.381)
        self.put('horn',at+.027,fold(notes[0],45),duration,amp*.924,-.077)
    def tape(self,k,start,seconds,bar,amp,offset=0.,ramp=.09,tail=.205,semi=.0,pan=.0,behind=False):
        t=self.pre+(bar*self.beats+offset)*self.u
        if t>=self.frames/sr:return
        y=sample(k,False)[secs(start):secs(start+seconds)]
        if abs(semi)>.001:y=shifted(y,semi)
        y=fade(norm(filt(y,94,14600),.31),ramp,tail)
        panadd(self.music if behind else self.front,y,t,amp,pan)
        self.used.add('recording '+k)
    def ident(self,kind='chime',at=.0,gain=.34,high=0,spacing=.435):
        for j,k in enumerate([69,73,76,71]):
            y=play(kind,k+high,.43+(j==3)*.97,j)
            t=at+spacing*j
            panadd(self.front,y,t,gain*[1.,.794,1.02,.923][j],-.33+.206*j)
            panadd(self.front,y,t+spacing*1.5,gain*.13,.36-.27*j)
    def lift(self,end,level=.2,length=1.8):
        t=self.pre+self.u*self.beats*end
        if t>self.frames/sr+length:return
        x=beat('splash',0)[:secs(length)][::-1].copy()
        panadd(self.music,fade(x,.218,.023),t-len(x)/sr,level,.462)
        panadd(self.kit,beat('crash',1),t,.74*level,-.28)
    def finish(self,room_time=1.33,spatial=.238,echoes=.19,master_level=-17.1,clip=None):
        clean()
        # Pump the higher strings gently around the bass drum and keep the lead in front.
        envelope0=gaussian_filter1d(envelope(self.kit),4.)
        weight(self.music,np.clip(1.-envelope0*.472,.714,1.),220)
        room(self.music,1.246,.146)
        if echoes:echo(self.front,self.u*1.5,echoes,5340.,lo=328.,offset=.019)
        room(self.front,room_time,spatial)
        # Preserve a small amount of stereo in all three perspectives.
        for i in range(0,self.frames,sr*3):
            s=slice(i,i+sr*3)
            x=self.kit[s];x[:]=np.tanh(.928*x)*1.11
            self.music[s]+=self.front[s]
            self.music[s]+=x
        del self.front,self.kit
        self.music=master(self.music,master_level)
        key='FM%02d'%self.num
        target=cache/(key+'_preview.wav') if self.preview else audio/(key+'.wav')
        write(target,self.music)
        info={'song':self.name,'title_fa':persian[self.num-1],'asset':key,'duration':round(len(self.music)/sr,4),
               'events':self.events,'bpm':self.bpm,'bars':self.bars,'eighths':self.beats,'instruments':sorted(self.used)}
        if not self.preview:
            (art/'Station'/(key+'.json')).write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
        print('Master',target.name,info['duration'],self.events,'events, RMS',round(float(20*np.log10(energy(self.music))),2),'dBFS',flush=True)
        del self.music
def pulse(p,kind,data,amp,pan=.0):
    for row in drumline(data):p.drum(kind,row[0],amp*(row[1] if len(row)>1 else 1.),pan)
def endnote(p,root,bass,notes,melody,kind='tar'):
    p.bar(p.bars)
    if p.ps>p.frames/sr:return
    p.chord('piano',notes,0,.218,6.3,-.18,54,.09)
    p.put('finger',0,bass,5.,.53,.0)
    p.put(kind,.091,melody,5.,.493,.071,True)
    p.put('chime',.211,root+12,4.,.123,.558)
    p.drum('splash',0,.178,.416)
    p.drum('deep',0,.345)

def chenar(preview=0):
    # 6/8. An F/E turn on the dominant leads back to the four-note station ID.
    p=Program(1,91,6,12,unit=3,swing=.017,pre=1.16,preview=preview)
    p.ident(at=.128,gain=.287,spacing=.285)
    changes=[
        chart('Dm Dm C C Bb Gm Asus A7'),
        chart('Dm C Bb A Gm Dm Eh A7'),
        chart('Dm Bb C Am Gm Bb Asus A'),
        chart('BbM7 F C Dm Gm Dm A7 Dm')]
    tunes=[
        line('0:69 1.7:72 2.37:71 3:69 4.04:65 5:67|0:69:3.77 4.27:67 5.23:65|0:64 1.5:67 3:72 4.4:70 5:69|0:67:3.64 4.4:64 5.1:65|0:65 1:69 2:70 3.07:74 4.62:72 5.28:70|0:67 2:65 3:62 4.56:63.46 5.39:62|0:64 1.56:67 2.24:69 3:74 4.6:72|0:73 2.17:69 3:64:1.72 5:61'),
        line('0:62 1:64 1.88:65 3:69 4.64:65 5.24:64|0:64 2:62 3:60:1.6 5:62|0:65 1.02:67 2:69 3:70 4.04:69 5.02:67|0:64 1.63:65 2.32:64 3:61:2.53|0:62 1.65:65 2.49:67 3:70 4.62:69 5.12:67|0:65:2.77 3:64:1.22 4.4:62|0:65 1.32:64 2.01:62 3.05:64 4.34:65 5.24:67|0:69:3.18 4.01:67 4.54:65 5.06:64 5.56:61'),
        line('0:69 1.04:69 2:72 2.51:73 3:74:2.33 5.38:72|0:70:2.6 3:65 4.67:69 5.24:70|0:72 1:72 1.88:70 3:67 4.5:64 5.18:67|0:69:3.7 4.25:65 5.17:64|0:62 1.46:65 2.29:67 3:70 4.3:69 5.1:67|0:65 1.06:67 2.06:69 3:70 4:72 5.05:74|0:76:2.41 2.89:74 4.29:73 5.16:74|0:73:1.45 1.75:69 2.41:67 3:64 4.41:61 5.52:62'),
        line('0:65:2.61 3:62 4.5:58|0:60:3.81 4.51:62 5.24:64|0:67 1.53:69 2.16:70 3:72:2.11 5.25:67|0:69:4.5|0:70:2.56 3:69 4.56:67 5.2:65|0:64 1:65 2:64 3:62:2.56|0:64 1.54:67 2.31:69 3:73:1.51 5.01:69|0:74:4.53')]
    parts=[
        (0,'tar',.41,.62),(1,'setar',.77,.51),(1,'flute',.846,.61),(2,'tar',1.,.98),
        (2,'violin',.971,.95),(0,'santur',.349,.46),(1,'mute',.69,.54),(1,'tar',.887,.719),
        (3,'violin',.57,.63),(2,'tar',1.,.99),(2,'flute',1.,1.),(3,'tar',.633,.692)]
    for n in range(p.bars):
        if not p.bar(n):break
        s,i=divmod(n,8);chart_id,lead,dr,body=parts[s]
        b,c=changes[chart_id][i];next_b=changes[chart_id][(i+1)%8][0]
        if n<2:dr=0.;body=.274
        if n>=93:dr*=.59;body*=.78
        if s in (3,4,9,10) or s==8 or i>=5:
            p.strings(c,.111*body,56+(i%2))
        p.chord('keys',c,.05,.196*body,4.28,-.237,53)
        ar=voice(c,53)
        for j,(at,m) in enumerate([(0,0),(1,1),(2,2),(3,1),(4.5,2),(5.,1)]):
            if s in (2,8) and j in (2,3,5):continue
            p.put('gtr' if s not in (5,11) else 'piano',at,ar[m]+(12 if j==4 else 0),.94,.233*body*(1.18 if j==0 else .81),-.53+j*.038)
        if s in (1,3,4,7,9,10):
            for at in (1.95,4.8):p.chord('spic' if s in (4,10) else 'gtr',c,at,.137*body,.351,.46,60,.018)
        if not n:continue
        if n>=2:
            for at,q,k,length in [(0,b,.798,1.68),(2.35,b+12,.31,.413),(3.03,b+7,.643,1.23),(4.89,b+12,.469,.62)]:
                if at>0 and (s==8 and i<4 or s==0 and i<4):continue
                p.put('finger',at,q,length,k*(.6+.36*dr))
            if i in (1,5,7):p.put('finger',5.514,next_b+1,.376,.44*dr)
        if not (i==7 and s in (2,8)):
            pulse(p,'kick','0 3:.86',dr*.843)
            if i in (1,3,6):p.drum('kick',4.83,dr*.398)
            pulse(p,'tom','0:.91 2 3:.88 5' if i%2==0 else '0 1.67:.61 3:.88 5.1:.52',.302*dr,-.32)
            pulse(p,'bak','1:.59 4 4.5:.49',.21*dr,.427)
            p.drum('frame',3,.386*dr,.33)
            p.drum('back',3.014,.462*dr)
            if dr>.8:p.drum('clap',3.066,.463,.36)
        for j in range(6):
            p.drum('rings' if j%3==0 else 'tings',j+.038,dr*(.167 if j%3==0 else .094),.594)
            if dr>.51:p.drum('sand',j+.46,dr*.108,-.598)
        if i in (3,7):
            for j in range(5):p.drum('roll' if j<4 else 'bak',4.24+j*.334,(.213+.046*j)*dr,-.25+.147*j)
        if s in (3,4,9,10) and i in (0,2,4,5):p.horn(c,3.06,.207,.514)
        if n>=2:
            amp={'tar':.553,'violin':.422,'flute':.395,'setar':.571,'santur':.496,'mute':.371}[lead]
            if s==11:amp*=.96
            melody=tunes[chart_id][i]
            p.playbar(lead,melody,amp,.115,grace=.39)
            if s in (3,9,10):
                p.playbar('santur' if s!=10 else 'tar',melody,.184,-.235,.036,12 if s!=10 else 0,False,vel=.75)
            if s in (4,9,10,11) and i in (1,3,7):
                for j,k in enumerate(ar[::-1]):p.put('tar' if s!=9 else 'santur',3.76+.55*j,k+12,.38,.287,.486)
        if s in (0,2,7,8) and i==7:p.lift(n+1,.267)
    endnote(p,62,38,[2,5,9,14],62)
    p.finish(1.45,.237,.172)

def neon(preview=0):
    # Clav and wah answer the gaps in an A-Dorian bass line. At bar 41 the
    # rhythm section drops out behind the trumpeter, then returns in double time.
    p=Program(3,108,8,8,swing=.077,pre=.22,preview=preview)
    chords=[chart('Am9 Am9 D13 D9 Am7 Am9 Bm7 E7'),chart('Am7 C9 D9 D9 F9 E9 Am9 E7'),
            chart('FM7 Fm6 Em7 Am9 D9 C9 B7 E7')]
    head=line('0:69:.51 1.46:72:.87 2.96:76 4:75:.47 4.55:74 6.44:72 7.38:69|1:67:.34 1.56:69:1.47 4.4:72:.41 5.23:71 6.53:69:1.1|0:66:.68 1.47:69 2.35:72:.56 3:76 4.58:74:1.49 6.59:72|0:69 1.38:66:.57 2.5:64 3.8:62:1.57 6.57:64 7.5:67|0:69:.59 1.39:72:.91 2.96:76 4.03:75:.48 4.58:74 6.42:72 7.44:69|0:76 1.46:79 2.36:81:2.67 5.5:79 6:76 7:72|0:71:1.36 2.51:74:.47 3:78 5.04:76 6.5:74:.79 7.5:72|0:68:1.34 1.54:71:.54 2.43:74 4:76:2.46 6.74:71 7.55:68')
    chase=line('0:81:.52 .95:81:1.18 2.55:79 3:76:1.48 4.98:72 6.38:69:1.39|0:70 1:72 2.03:76:1.37 4.47:74 5.96:72 7.44:70|0:69:2.56 3:72:.45 3.5:74:1.13 5:76 6.57:78|0:76 1.47:74:.43 2.36:72 3:69 4.43:66:1.55 6.37:69|0:72:1.47 1.57:75 2.94:79:2.23 5.51:75 6:72 7:69|0:71:1.21 1.5:74 2.98:78 4.44:76:1.61 6.01:74 7.52:71|0:69:.501 .95:69:.613 2.49:72 4:76 5.47:79 6:81:.8|0:80 1.53:76 2.43:74 3.49:71 4.6:68:1.1 6.57:64 7.47:67')
    bridge=line('1:65 2.58:69 4:72:2.96|0:70 1.02:68 2.47:65 3:62:2.8|.56:64 1.51:67 2.97:71:2.53 6:74 7.42:71|0:72:2.52 3:69 5.19:64 6.56:67|0:66 1.48:69 2.57:74 3.48:76:2.21 6.56:74|0:70:2.9 3.4:67 4.45:64 6.0:60:1.32|0:63 1.43:66 2.4:69 3.51:71:1.97 5.83:74 6.96:78|0:76:2.73 3.2:74 4.48:71 5.94:68:.87')
    turns=[(0,'keys',.78),(0,'tar',1.),(1,'lead',1.),(0,'gtr',.93),(1,'brass',1.),(2,'mute',.69),(0,'tar',1.),(1,'lead',1.02)]
    for n in range(64):
        if not p.bar(n):break
        s,i=divmod(n,8);cidx,k,g=turns[s];b,c=chords[cidx][i]
        quiet=n<2 or n in (40,41,42,43)
        if quiet:g*=.46
        stop=i==7 and s in (0,2,5,7)
        # Thumb, octave pops, a short chromatic pickup and two muted ghost notes.
        pattern=[
          [(0,0,1.23,1.),(1.44,12,.28,.72),(2.54,0,.43,.84),(3.45,7,.664,.8),(4.5,12,.366,.72),(5.5,0,.312,.50),(6.5,10,.45,.89),(7.02,12,.726,.8)],
          [(0,0,.67,.8),(.96,3,.303,.71),(1.52,4,.776,.925),(2.92,7,.516,.92),(4,0,1.265,1.),(5.5,12,.354,.77),(6.6,0,.76,.9)],
          [(0,0,1.55,1.),(2.,12,.356,.68),(2.94,7,.615,.79),(4.,0,.86,1.),(5.01,10,.422,.81),(5.55,12,.423,.9),(6.44,7,1.1,.83)]][i%3]
        if n in (1,33):pattern=pattern[:4]+[(4.5,0,1.3,.745),(6.,7,.35,.645),(6.5,10,.38,.804),(7.46,11,.38,.79)]
        if n in (40,41,42,43):pattern=[(0,0,5.21,.72),(6,7,1.36,.64)]
        for at,offset,length,gain in pattern:
            if stop and at>4:continue
            if offset==4 and (c[1]-c[0])==3:offset=3
            if offset==10 and (c[-1]-c[0])==11:offset=11
            p.put('pick' if offset>=10 else 'finger',at,b+offset,length,.795*gain,0,jitter=.006,bend=.151*gain)
        if not stop:
            p.put('finger',7.59,chords[cidx][(i+1)%8][0]-1,.244,.443)
        for at in ([.917,1.478,3.01,4.461,5.97,7.03] if i%2==0 else [.543,1.97,3.51,4.951,6.483,7.05]):
            if stop and at>4 or quiet and at>3.1:continue
            p.chord('gtr',c,at,g*(.134 if at%1<.2 else .183),.173,-.528,59,.013)
        for at in ([.014,2.942,5.51] if i%3==0 else [1.41,4.08,6.35]):
            if stop and at>4:continue
            p.chord('keys',c,at,.208*g,.78 if i%2 else 1.71,.37,51,.016)
        if n%2==0 and s in (1,4,6,7):
            p.chord('organ',c,.047,.075,6.46,.673,56,.032)
        if s in (1,3,4,6,7):
            for at in ([0,3.468,6.52] if i in (0,4) else [1.466,1.98] if i in (3,7) else [5.5]):
                p.horn(c,at,.305 if s!=4 else .184,.38 if i%2 else .76)
        if n>0:
            for at in (0,1.523,3.,4.502,6.98) if not i%2 else (0,2.984,4,5.472):
                if stop and at>4:continue
                p.drum('kick',at,.973*g if at in (0,4) else .69*g)
            for at in (2.018,6.02):
                if stop and at>4:continue
                p.drum('back',at,.714*g)
                p.drum('snare',at+.022,.449*g,-.194)
                if s in (2,4,6,7):p.drum('clap',at+.081,.391,.344)
                p.drum('stick',at-.5,.146*g,.312)
            for j in range(16):
                if stop and j>8:continue
                hat='open' if (j==14 or j==6 and i%2) else 'hat'
                p.drum(hat,j/2,.122*g*(1.43 if j%4==2 else .723 if j%2 else 1.),.427)
                if j%4==2:p.drum('tings',j/2+.084,.096*g,-.624)
            if i in (3,7):
                for j in range(5):p.drum('bak' if j<2 else 'quinto',5.284+j*.473,.213+.036*j,.37-.124*j)
            if i==7:p.lift(n+1,.22,1.43)
            if s in (0,1,3,6):pulse(p,'tom','0 2.453:.55 3 5 6.56:.59',.216*g,-.523)
        if n>1:
            phrase=[head,chase,bridge][cidx][i]
            volume={'gtr':.458,'lead':.446,'keys':.516,'brass':.376,'mute':.406,'tar':.501}[k]
            if k=='brass':
                p.playbar(k,phrase,volume,.134,vel=.61)
                p.playbar('horn',phrase,.264,-.253,.031,-12,False,vel=.7)
            elif s==6:
                p.playbar(k if i%2==0 else 'mute',phrase,volume,.096,grace=.111)
                p.playbar('mallet',phrase,.171,-.19,.04,0,False,vel=.48)
            else:p.playbar(k,phrase,volume,.12,grace=.223 if k=='tar' else 0.,vel=.79)
        if stop:
            p.horn(c,4.,.41,2.)
            if s!=7:p.drum('snap',7.101,.247,.568)
    endnote(p,69,33,[9,12,16,19],69,'keys')
    p.finish(.853,.159,.117)

def shomal(preview=0):
    # A restless coastal trip. Two-bar responses, a 3+3 hand against a 2+2+2
    # guitar, then an eight-bar break with bass and hand percussion alone.
    p=Program(2,117,6,16,unit=3,swing=.043,pre=.26,preview=preview)
    charts=[chart('G G F C Dm C F G'),chart('C F G G C Dm F G7'),chart('Em Dm C G F G F G')]
    verses=[
      line('0:67 1:69 2:71 3:74 4:76 5:74|0:71 1.74:69 2.53:67 3:62:2.3|0:65 1.78:69 2.45:72 3:77 4.78:76 5.38:74|0:72:1.74 2.36:67 3:64:1.52 5.17:65|0:69 1:65 1.75:64 2.54:65 3:62 4.43:65 5.22:69|0:67 1.87:64 3:60:2.17|0:65 1:69 2:72 3:69 4.62:65 5.32:64|0:62 2:65 3:67:2.56'),
      line('0:72:1.7 2:72 3:76 4:74 5:72|0:69:.56 .73:67 1.63:65 3:69:2.13|0:71 1:72 2:74 3:71 4.46:69 5:67|0:74:2.24 2.69:72 3.4:71 4.32:67|0:72 1:72 2:76 3:79:2.6|0:77 1.46:76 2.15:74 3:69:2.29|0:72 1:69 1.83:65 3:69 4.38:72 5.24:76|0:74:2.57 3:71 4.78:69 5.39:67'),
      line('0:64:2.2 2.76:67 4:71 5.12:74|0:72 1.5:69 3:65 4.72:64 5.46:65|0:67 1.5:64 2.4:62 3:60:2.49|0:62 1.54:65 3:67:2.3|0:65 1:67 2:69 3:72 4.22:69 5:67|0:67 1:69 2:71 3:74:2.35|0:69 1:71 2:72 3:77 4.5:76 5.3:72|0:74 1.5:71 2.56:69 3:67:2.25')]
    # Contrast a reed call with a muted brass or string answer on each verse.
    parts=[(0,'flute','tar',.55),(0,'flute','brass',.71),(1,'brass','tar',.95),(1,'tar','flute',1.),
           (0,'mute','tar',.68),(0,'flute','keys',.91),(2,'violin','gtr',.84),(1,'brass','flute',1.),
           (0,'','',.613),(0,'tar','flute',.72),(2,'gtr','mute',.786),(1,'tar','brass',1.),
           (2,'flute','spic',.64),(1,'brass','tar',1.),(1,'violin','flute',1.),(0,'tar','flute',.79)]
    for n in range(p.bars):
        if not p.bar(n):break
        s,i=divmod(n,8);ch,call,answer,g=parts[s];b,c=charts[ch][i]
        if n<3:g=.22
        if n>123:g=.48
        turn=i in (1,3,5,7)
        if n<3:p.chord('organ',c,.06,.095,4.5,.32,56)
        if n==2:p.lift(3,.22,.75)
        if n==0:continue
        if s!=8 and n>1:
            for at in ((.92,2.94,4.94) if turn else (1.47,3.01,4.86)):
                p.chord('gtr',c,at,.175*g,.49,-.488,53,.03)
            p.chord('piano' if s%3 else 'keys',c,.04,.169*g,3.82,.283,52)
            if ch==1 and s>=3:p.strings(c,.081*g,63)
            if s in (2,6,10,11,13):
                ar=voice(c,55)
                for j,at in enumerate((0.,2.,4.)):p.put('spic',at,ar[(i+j)%len(ar)],.561,.17*g,.644)
        bass_pattern=[(0,0,1.26,.8),(1.92,7,.736,.55),(3.,12,.68,.67),(4.65,7,.67,.532)]
        if turn:bass_pattern=[(0,0,.97,.84),(1.55,0,.67,.43),(2.25,7,.48,.46),(3.06,0,1.01,.81),(5,12,.623,.67)]
        if i in (3,7):bass_pattern=bass_pattern[:3]+[(4.,5,.441,.37),(4.48,7,.453,.58),(5.,10,.34,.67),(5.52,12,.38,.69)]
        for at,k,d,v in bass_pattern:
            if n<3 and at>0:continue
            p.put('finger',at,b+k,d,v*(.82+.22*g))
        if i!=7 or s%2:
            pulse(p,'heel','0 3:.82 4.9:.53' if turn else '0 2:.42 3',.432*g)
            pulse(p,'deep','0 3',.686*g)
        pulse(p,'daf','0 3:.66',.437*g,-.09)
        pulse(p,'tap','2:.85 4.87',.265*g,.45)
        pulse(p,'quinto','1.73:.63 3.56:.85 4.47:.645 5.33' if turn else '1:.66 2.42 4.16',.25*g,-.41)
        pulse(p,'back','3.017',.425*g)
        pulse(p,'clap','3.054',.422*g,.27)
        if s in (2,3,7,8,9,11,13,14):pulse(p,'bell','0 2:.61 4:.82',.109,-.648)
        for j in range(6):
            p.drum('tings' if j%3 else 'rings',j+.025,g*(.13 if j%3 else .193),.543)
            if j%3 or s==8:p.drum('sand',j+.538,.11*g,-.572)
        if i in (3,7):
            for j in range(6):p.drum('roll' if j%2 else 'bak',4.+j/3.,g*(.165+j*.04),.33-.136*j)
        if s!=8 and n>2:
            lead=answer if turn else call
            p.playbar(lead,verses[ch][i],.536 if lead=='tar' else .373,.077,grace=.53 if lead in ('tar','flute') else .0,vel=.711 if lead in ('brass','spic') else .915)
            if ch==1 and s in (3,11,14):p.playbar('horn' if s==11 else 'santur',verses[ch][i],.183,-.288,.044,-12 if s==11 else 0,False)
            if ch==1 and i in (1,4,7):p.horn(c,3.,.211,.756)
        if s==8:
            for at in (0.,2.09,3.,4.5):p.drum('tom',at,.425,-.39)
            p.drum('snap',5,.228,.614)
        if (s in (1,5,7,8,12) and i==7):p.lift(n+1,.241)
    endnote(p,67,31,[7,11,14],67,'flute')
    p.finish(.871,.184,.129)

def mirror(preview=0):
    """Water and Mirror. A setar rubato grows into three pairs of eighths."""
    p=Program(4,62,6,9,unit=3,tail=4.9,pre=.408,preview=preview)
    # Farrokhzadi's rising phrase is in free time. Leave it room to breathe.
    p.tape('setar',105.79,31.05,1,.914,ramp=.09,tail=.55,semi=.133,pan=-.147)
    for b,k,v in [(0,45,.34),(0,52,.26),(2,57,.149),(4,40,.222),(8,45,.195),(11,45,.11),(14,40,.142)]:
        p.bar(b)
        p.put('piano',0,k,9,v,.22)
        p.put('pad',.21,k+12,10,.172,-.41)
        if b in [0,8,14]:p.put('chime',1.516,k+31,5,.102,.564,True)
    verse=chart('Ama9 C6 Dm9 E7 Ama9 F6 Dh E7')
    arch=chart('FM7 C Dm7 Am FM7 G6 E7 Am')
    coda=chart('Am G6 F E7 Dm Dh E7 A2')
    small=line('0:69:2.6 3.02:71:.47 3.54:72:1.57 5.34:71|0:69:3.7 4:67 5:64|0:65 1.15:67.5 1.76:69:2.4 4.52:72 5.08:74|0:71:2.3 2.58:69 3.1:68:1.6 5:64|0:69 1:71 1.55:72:3.7|.02:76:1.69 2:74 3:72:1.53 5:69|0:68.52 1:69 2:71:1.8 4:69 5:65|0:64:3.8')
    wide=line('0:76:1.6 2:77:.49 2.56:76 3:72:2.08|-.27:71:.27 0:72:1.28 1.5:76:3.6|0:74 1.56:72 2:71 3:69:2.29|0:72 1:71 2:69 3:64:1.85|.07:65 1.08:69 2:72 3:76 4:74 5:72|0:71:3.35 4:69 5:67|0:68 1:71 1.5:72 2:71 3:68:1.47 5:64|0:69:4')
    for n in range(16,p.bars):
        if not p.bar(n):break
        s,j=divmod(n,8)
        airy=s in (2,7,8)
        bass,notes=(verse if s in (2,3,5,7) else coda if s==8 else arch)[j]
        upper=voice(notes,52+(j&1))
        p.put('piano',.01,bass+12,5.68,.35 if airy else .265,-.22)
        for i,at in enumerate([.03,1.033,2,3.,4.141,5.075]):
            if (i+j)%5==4 and airy or (s==8 and j>5 and i%3):continue
            k=upper[[1,0,1,2,1,-1][i]]+(12 if i==5 and s in (3,6) else 0)
            p.put('piano',at,k,3.46,.21*[.71,.57,.77,1,.61,.59][i],.21,False,.022)
        if s not in (2,7) or j>3:
            p.put('cello',-.11,bass+12,5.7,.184,-.34)
            p.strings(notes,.096 if not airy else .057,low=56)
        if not airy and not (s in (3,5) and j==7):
            p.drum('tom',0,.319,-.145)
            pulse(p,'bak','2:.5 3 5:.68' if n%2==0 else '1.5:.56 2 3:.48 4.5:.71',.199,.23)
            pulse(p,'sand','0:.6 1:.5 2 3:.63 4:.61 5',.096,.51)
            if j in (3,7):p.drum('roll',4.24,.164,-.297)
            if s in (4,6):
                p.drum('frame',3,.287,-.349)
                p.put('finger',.025,bass,4.78,.413)
        phrase=wide if s in (4,6) else small
        if s==8:
            if j<4:p.playbar('setar',small[j],.488,.0,grace=.23)
            else:
                p.put('flute',.18,[65,62,64,69][j-4],4.72,.322,.13,True,bend=.236)
                p.put('santur',3.,[69,65,71,76][j-4],3.76,.22,-.456,True)
        else:
            p.playbar({2:'flute',3:'setar',4:'santur',5:'kaman',6:'flute',7:'piano'}[s],phrase[j],.45 if s!=7 else .372,-.074,grace=.32)
            if s in (4,6):p.playbar('tar' if s==4 else 'santur',phrase[j],.228,.315,offset=.058,octave=-12 if s==4 else 0)
            if s==5 or (s==2 and j%2==1):
                for i,k in enumerate(reversed(upper)):
                    p.put('santur',3.55+.58*i,k+12,2.64,.206,.422,True)
    p.lift(32,.146);p.lift(48,.164)
    p.bar(p.bars)
    p.chord('piano',[9,4,11],.0,.283,10.3,-.29,54,.29)
    p.put('piano',.0,45,10.,.372)
    p.put('setar',.733,69,4.,.413,.13,True)
    p.put('chime',1.916,76,6.,.17,.576,True)
    p.finish(2.26,.274,.106,-18.32)

def peyk(preview=0):
    """Seven pulses through a long tunnel. The answer quotes a microtonal tar scale."""
    p=Program(5,110.68,7,9,tail=4.01,pre=.174,preview=preview)
    call=line('0:65:.34 1.5:68.29 2:69.86:.317 3:72:1.31 4.5:69.81:.43 5:68.26 6.5:64.92|0:61.33:.58 1.5:64.93 2:68.31:1.39 4:65 5.5:60:.41 6:61.34|-.19:65:.24 0:68.26 1:68.26:.45 2:72 2.57:73.34 3:72:1.49 5:68.3|0:69.8:.44 .5:68.3:.36 1.5:65:1.5 4:65:.45 6:60:.26|0:65 1.5:68.3 2:69.85 3:72 4.5:73.3:.33 5:74:1.21 6.5:72|0:69.8:.72 1:68.3:.38 2:65:1.54 4:60 5.5:61.34 6:65|0:68.3:1.13 1.5:69.85 2:68.3:.2 2.5:65:.24 3:61.3 4:60 5:56.29|0:53:3.13 5:60:.33 5.5:61.3:.37 6:64.87:.38')
    high=line('0:77:2.2 2.5:75.11 3:73.34:1.57 5:72|1:68.3 2.5:69.8 3:72:2.76|0:68.3 1.25:65 1.54:68.3 2:69.77:2.4 5:72|0:68.3:4.9|0:64.94 1:68.28 2:69.8 3:72 4:73.3 5:77|0:75.1 2:73.34 3:72 4.5:69.85 5:68.3|0:69.85:.32 .5:68.3:.27 1.5:65 3:61.3 4:60 5:61.3|.1:65:4')
    # Erfan's live bridge runs across the bar line. Percussion matches his sixteenths.
    p.tape('segah',.39,20.2,23,.7,offset=-.1,ramp=.017,tail=.66,pan=.02)
    for n in range(p.bars):
        if not p.bar(n):break
        s,j=divmod(n,8);take=23<=n<=32
        half=s in (0,4,6,8)
        root=29 if take else ([29,29,32.3,34,29,36,34,29] if s!=5 else [41,37.3,36,32.3,29,36,37.3,29])[j]
        thin=(n<4 or n in (15,22,23,24,31,32,48,49,55) or n>67)
        if not thin or n%2==0:
            p.put('sub',.08,root,4.26 if half else 1.21,.77)
            if not half:p.put('sub',1.57,root+12,.53,.353)
            p.put('sub',5.05 if j%2==0 else 4.52,root,1.13,.661)
            if j%2:p.put('sub',6.506,root+12,.294,.397)
        if s in (0,4,5,6,8):
            # An airier sound on long bends above the same flat seventh.
            for v,k in enumerate([root+24,60.,68.3]):
                p.put('pad',-.197+.119*v,k,6.83,.091,-.51+.47*v)
        if not thin:
            pulse(p,'deep','0 3.5:.68 5' if j%2==0 else '0 2:.63 4.5 6.5:.52',.755)
            pulse(p,'back','3 6:.274' if half else ('1.5:.401 3 6:.73' if j<6 else '2 3:.42 4.5:.77 6'),.592)
            p.drum('stick',3.044,.257,.37)
            pulse(p,'hat','0:.7 .5:.47 1 1.5:.72 2:.42 2.5:.67 3:.56 3.5 4 4.5:.4 5:.8 5.5:.56 6 6.5:.526',.137,-.34)
            pulse(p,'bak','1:.68 2 4 5.5 6:.86',.182,.46)
            if s in (2,5,7):
                pulse(p,'daf','0 3 5',.243,.23)
                p.drum('open',5.11,.177,-.542)
            if j in (3,7):
                for i in range(6):p.drum('hat',6+i/6,.086+.017*i,.4-.16*i)
            if j==7:p.drum('roll',5.34,.291,-.328)
        elif s!=8:
            p.drum('tom',.022,.41)
            p.drum('snap',3,.297,-.36)
            p.drum('rings',5,.12,.59)
        if take:
            if j%2==0:p.put('santur',5,77,3.,.116,-.41)
            continue
        if s==6:
            p.playbar('kaman',high[j],.482,-.117,grace=.19)
            p.playbar('santur',high[j],.221,.41,offset=.055,octave=-12)
        elif s in (0,1,7):
            p.playbar('tar',call[j],.576,.03,grace=.23)
            if s and (s==7 or j%2==1):
                p.playbar('pluck',call[j],.243,-.311,offset=.046,octave=-12)
            if s==7:p.playbar('spark',high[j],.165,.411,offset=-.043)
        elif s in (2,5):
            p.playbar('lead',high[j],.386,-.072,grace=.21)
            p.playbar('tar',high[j],.298,.233,offset=.036,octave=-12)
            if j%2==0:p.chord('keys',[5,0,8.3],4.5,.177,.53,-.36)
        else:
            p.playbar('mallet' if n<68 else 'setar',call[j],.42,.04,grace=.172)
        if n%4==1:p.drum('clap',6,.24,.242)
    for n in [8,16,33,40,56]:p.lift(n,.219)
    p.bar(p.bars)
    p.put('sub',0,29,6.4,.722)
    p.drum('deep',0,.832)
    for j,k in enumerate([53,60,65,68.3,65]):
        p.put('tar',.0+j*.249,k,4.,.42,.31-.14*j,True)
    p.finish(1.753,.173,.235,-16.96)

def blue(preview=0):
    """A restrained mute, warm electric piano and a sit-in from the setar."""
    p=Program(6,83,8,6,swing=.154,tail=5.78,pre=.316,preview=preview)
    verse=chart('Cm9 F13 BbM9 EbM7 Ah D7 Gm9 G7')
    minor=chart('Am7 D9 Gm9 C13 Fm9 Bb13 EbM9 Gaug')
    last=chart('Cm9 F13 BbM9 EbM7 Ah D7 Gm9 Gm6')
    mute=line('1.514:67:.47 2.54:70:.73 3.5:72:2.29 6.5:70 7:67|.06:69:3.8 5:65:1.37 7:63:.69|0:62 1.51:65 2.54:69:2.14 5:67 6:65:1.39|.546:63:1.36 2:62 3.52:63:1.02 5:67:2.38|.019:72:1.55 2:75:.51 3.5:72:2.36 6.55:67|.042:66:3.77 4.571:69:.51 5.574:72 6.51:69:.43 7:66:.71|0:67:2.7 3.5:62 4.53:65 5.52:62:.39 6:58:1.44|.009:59:3.15 4.507:62 5:65 7:67:.68')
    solo=line('.5:76:.42 1:72 2:71 2.58:72 3:69 4.5:67:1.44 6:64 7.5:62|0:60 1:66 2.5:69 3:72 3.5:76 4:74:2.7|0:69 1.5:70 2:74 3:77 4.5:74 5:70 6:69 6.5:67 7:65|.557:64 1:62 2.5:64 3:67 4.5:70:1.71 6.5:67|0:68 1:65 2:63:1.6 4:67:.44 5:68 6:72|0:74:1.56 2:72 3:68 4:65 5.5:62 6:65:.456 7:68:.48|0:67 1.5:63 2:65 3:67 3.5:68 4:70:2.46 7:74|0:75:1.75 2:71:.5 3:67 4:65:1.94 6:62 7.5:59')
    walk=lane('36 39 43 42|41 45 43 37|34 41 45 40|39 38 36 34|33 39 43 37|38 42 41 36|31 38 43 41|43 41 38 35')
    stroll=lane('33 40 43 37|38 42 45 42|43 41 38 35|36 40 43 40|41 39 36 35|34 41 38 37|39 46 41 38|31 35 38 35')
    for n in range(p.bars):
        if not p.bar(n):break
        s,j=divmod(n,8)
        bridge=s in (2,3)
        bass,ch=(minor if bridge else last if s==5 else verse)[j]
        soft=n<4 or n>=44
        # A brush stroke uses an unpitched reverse and a gentle snare head.
        brush=beat('sand',n%3)
        for z in (2,6):
            panadd(p.kit,brush[::-1],p.when(z)-len(brush)/sr,.072 if not soft else .046,.29)
            p.drum('snrsoft',z+.052,.197 if not soft else .098,.168)
        if not soft:
            pulse(p,'ride','0 2:.786 3.31:.5 4 6:.872 7.29:.67',.147,.47)
            pulse(p,'heel','0 3.52:.4 4:.653' if j%2 else '0 2.5:.38 5:.579',.384)
            pulse(p,'hat','2 6',.111,-.46)
            if j in (3,7):pulse(p,'snrsoft','6.59:.484 7:.63 7.54:.42',.192,.137)
        trail=(stroll if bridge else walk)[j]
        if s==5 and j==7:trail=[31,38,31,34]
        for q,k in enumerate(trail):
            if soft and q%2:continue
            p.put('finger',q*2+.0,k,1.61 if not soft else 3.51,.58 if q%2==0 else .492,.032,False,.014)
            if j%2 and q==2 and not soft:p.put('finger',5.52,k-2,.276,.278,-.08)
        hits1=[(0,3.1),(5.5,.56)] if soft else [[(.04,.641),(1.54,.614),(4.46,1.7)],[(.52,2.41),(3.53,.562),(6.58,.647)],[(.08,3.36),(5.62,1.28)]][n%3]
        for at,hold in hits1:
            p.chord('keys',ch[1:],at,.173,hold,-.364,54+j%2,.026)
        if s in (1,3,4):
            p.chord('gtr',ch[1:],3.,.142,.473,.441,57,.034)
            p.chord('gtr',ch[1:],7.,.121,.218,.415,56,.028)
        if s in (0,1,4):
            p.playbar('mute' if s!=1 else 'setar',mute[j],.424,.077,grace=.19)
            if s==4:
                p.playbar('keys',mute[j],.134,-.23,octave=-12)
                p.strings(ch[:4],.06,low=52)
        elif bridge:
            p.playbar('piano' if s==2 else 'mute',solo[j],.366,-.061,grace=.11)
            if s==3 and j%2==0:p.playbar('gtr',solo[j][-3:],.226,.404,octave=-12)
        elif j<6:
            p.playbar('gtr',mute[j],.391,-.094,grace=.132)
            p.playbar('mute',mute[j][:1],.274,.278,offset=.29)
        elif j==6:p.playbar('setar',mute[j],.43,.41)
        else:
            p.playbar('mute',[(0,67,4.3),(5.493,62,.436),(6.6,64,.341),(7,65,.5)],.327,.112)
    p.bar(p.bars)
    p.chord('keys',chord('Gm6')[1],0,.249,12.3,-.11,56,.075)
    p.put('finger',.027,31,8.,.528)
    p.put('mute',.162,67,5.53,.311,.141,True,bend=.71)
    p.drum('ride',.0,.223,.43)
    p.finish(1.452,.237,.076,-17.72)

def gilas(preview=0):
    """A fast 6/8 with an answering 3/4 hand pattern and a surprise key change."""
    p=Program(7,108,6,15,unit=3,swing=.026,tail=3.24,pre=.312,preview=preview)
    a=chart('Fsm Fsm D E A E Cs7 Fsm')
    b=chart('Bm Fsm D Cs7 Bm Fsm Cs7 Cs7')
    c=chart('A E Fsm E D A Bm Cs7')
    head=line('0:73 1:73:.538 2:71 3:69:2.04 5.09:68|0:66:1.77 2:68 3:69 4:71 5:73|0:74 1:74:.486 2:73 3:71:1.46 4.67:69 5.33:68|0:68:2.12 3:66 4.54:68|0:69 1.52:73 2.47:74 3:76:1.62 5:73|0:71 1.58:69 2.5:68 3:64:1.57 5:66|0:65 1:66 2:68 3:71 4:69 5:68|0:66:3.7 4.5:61')
    climb=line('0:62 1:66 2:71 3:74:2.08 5.34:73|0:73 1.6:71 2.38:69 3:66:2.07|0:62 1:66 2:69 3:74 4:73 5:71|0:68:1.62 2:66 3:65:1.42 5:61|0:71 1.5:74 2.33:73 3:71 4.57:69 5.37:68|0:69 1.58:68 2.4:66 3:61:1.62 5:64|0:65 1.04:68 2:71 3:73:1.45 4.5:74 5.11:73|0:71 1:69 2:68 3:65:1.52 5:61')
    fly=line('0:76:2.37 3:73 4:74 5:76|0:71:2.27 3:68 4:69 5:71|0:73:1.41 1.72:74 2.39:73 3:69 4:68 5:66|0:68:3.7 4.53:71|0:69:2.21 3:66 4.06:68 5:69|0:73 1:74 2:76 3:73 4:71 5:69|0:71:1.71 2:69 3:66 4.44:64 5:62|0:61:.49 1:65:.49 2:68:.49 3:73:1.63 5:71')
    parts=[(a,head,'kaman'),(b,climb,'organ'),(b,climb,'tar'),(a,head,'brass'),(a,head,'tar'),
           (c,fly,'spic'),(c,fly,'flute'),(b,climb,'organ'),(a,head,'kaman'),(a,head,'brass'),
           (c,fly,'santur'),(b,climb,'tar'),(a,head,'brass'),(c,fly,'violin'),(a,head,'tar')]
    for n in range(p.bars):
        if not p.bar(n):break
        s,j=divmod(n,8)
        notes,phrase,lead=parts[s]
        b0,tones=notes[j];tr=2 if s>=12 else 0
        root=b0+tr;ch=[k+tr for k in tones]
        soft=s in (0,7,10) or n==95
        drive=.46 if soft else 1.
        if n<3:drive=0.
        rise=s in (3,4,8,9,12,13,14)
        if j!=7 or s not in (2,7,11):
            for x,k,d,v in [(0,0,1.338,.817),(1.78,7,.386,.538),(2.34,12,.384,.472),(3,0,1.32,.654),(4.63,7,.473,.544),(5.25,12,.462,.433)]:
                if soft and x%3:continue
                p.put('pick',x,root+k,d,v*drive)
            pulse(p,'kick','0 3:.71' if j%2==0 else '0 2.33:.48 3:.86 5.13:.38',.873*drive)
            pulse(p,'snare','3 4.58:.28' if j%2 else '3',.394*drive,.13)
            pulse(p,'frame','0:.713 1.99:.617 4.02',.283*drive,-.41)
            if rise:p.drum('clap',3.039,.525,.363)
            if drive:
                for z in range(6):
                    p.drum('tings',z+.005,(.108 if z%3 else .168)*drive,.483)
                    if rise:p.drum('hat',z+.49,.114,-.44)
        if n>1:
            pulse(p,'tom','0 1.676:.74 3 4.83:.52' if j%2 else '0 2:.81 3:.794 5:.513',.318,-.24)
            pulse(p,'bak','1:.64 4 5.53:.61',.231,.336)
            if j==7:
                for f in range(6):p.drum('roll' if f<5 else 'quinto',3.37+f*.457,.193+.037*f,-.29+.115*f)
        if rise:
            p.strings(ch,.082,58)
            for z in (1.,2.,4.,5.):p.chord('gtr',ch,z,.118 if z%3==2 else .079,.38,-.495,56)
            if n%4<2:p.horn(ch,4.69,.167,.544)
            p.drum('open',1.996,.125,-.391)
        else:
            p.chord('organ' if s in (2,5,6) else 'keys',ch,.025,.127,2.48,-.21,56)
            p.chord('piano',ch,3,.147,1.46,.291,58,.071)
            if s in (2,5,6):p.chord('spic',ch,4.512,.116,.71,.41)
        if n<2 or n==95:continue
        p.playbar(lead,phrase[j],{'tar':.543,'spic':.438,'kaman':.397,'brass':.441}.get(lead,.398),.064,octave=tr,grace=.34)
        if rise or s in (2,6):
            p.playbar('tar' if lead!='tar' else 'spic',phrase[j],.231,-.344,.084,octave=tr-12 if lead!='tar' else tr,vel=.571)
        if s in (0,7,10):
            for i,k in enumerate(voice(ch,54)):p.put('santur',3+i*.76,k+12,1.53,.234,.417,True)
    for i in (8,24,40,64,96):p.lift(i,.221)
    endnote(p,68,32,[8,11,15],68,'brass')
    p.finish(1.158,.196,.147,-16.73)

def valiasr(preview=0):
    """A night drive down Valiasr in C, with a Mahur tar solo over a motorik groove."""
    p=Program(8,136,8,10,tail=3.86,pre=.271,preview=preview)
    verse=chart('C C6 Gm7 Gm7 FM7 Fm6 C G7')
    bridge=chart('EbM7 BbM7 Fm7 G7 EbM7 BbM7 Fm6 G7')
    rest=chart('C2 C2 Gd Gd Cd Cd Gd Gd')
    home=line('0:60:.776 1.5:67:1.41 3:69:.617 4.5:67 5.5:64 6.5:62|0:64:2.7 3.5:62 4.5:60:1.92|0:62:.55 1.5:67:1.39 3:69:.618 4.5:67 5.5:65 6.5:63|0:62:3.06 3.5:63 4.5:65:2.37|0:64:.79 1.52:69 3:72:1.44 4.5:74 5.5:72 6.5:69|0:68:1.74 2.5:65 4:62:1.9 6:65 7:68|0:67:2.43 3:64 4.5:62 5.5:64 6.5:60|0:59:2.81 4.5:62 5.5:65 6.5:67')
    roof=line('0:75:3.29 3.5:74 4:70 5.5:67:1.34|0:69:2.68 3.5:70 4.5:72 6.5:74|0:75:2.4 2.5:77 3.5:75 4.5:72 5.5:68 6.5:65|0:67:2.11 3:71 4.5:74:2.7|0:75 1.5:79 2.5:82:1.77 4.5:79 6:75|0:74:2.12 2.5:72 3.5:74 4.5:77:1.63 6.5:74|0:72:3.24 4.5:68 5.5:65 6.5:62|0:59:2.11 2.51:62 3.54:65 4.49:67:2.76')
    p.tape('mahur',.506,28.33,16,.793,offset=-.125,ramp=.018,tail=.347,pan=.032)
    # The skyline figure climbs over sixteen bars, unbroken through the guitar break.
    for n in range(p.bars):
        if not p.bar(n):break
        s,j=divmod(n,8)
        live=s in (2,3)
        up=s in (4,6,8)
        small=s in (0,5,9)
        bass,ch=(rest if live else bridge if up else verse)[j]
        if live:bass=36
        if n<3:
            p.chord('pad',ch,.16,.143,7.8,-.117,58)
            p.put('keys',0,36,5.94,.265)
            p.put('spark',4.5,[60,67,72][n],1.67,.276,.44,True)
            continue
        if n in (7,15,31,47,55,63,71):
            pulse(p,'snare','4:.42 4.5:.39 5:.53 5.5:.69 6:.75',.382)
            p.drum('splash',6.47,.226,.35)
        elif 72<=n<76:
            p.drum('tom',0,.39)
            pulse(p,'bak','2:.53 4 6:.531',.218,-.37)
        else:
            pulse(p,'kick','0 2:.798 4:.947 6:.849',.756 if not small else .554)
            pulse(p,'back','2 6',.479)
            pulse(p,'open','1 3:.826 5 7:.754',.129 if live else .158,.39)
            pulse(p,'hat','0:.67 .5 2:.58 2.5:.65 4:.64 5.5:.7 6:.74 7.5',.099,-.53)
            if up or s==7:pulse(p,'clap','2 6',.298,-.26)
            if j%2:pulse(p,'bak','3.5:.6 4.5 5:.69 7.5',.161,.33)
        for x in range(8):
            r=bass+(12 if x in (1,3,7) else 7 if x==5 else 0)
            if small and x%2==0:continue
            p.put('sub' if n<40 else 'pick',x+.022,r,.627,.376 if x%2 else .551)
            if not live and (up or j%2==0):
                q=voice(ch,55)
                k=q[(x*2+n)%len(q)]
                p.put('pluck',x+.483,k,.49,.157,.506*(-1)**x)
        if live:
            if n>=24:
                p.chord('pad',[0,7,2],.05,.088,7.56,.201,53)
                p.chord('gtr',[0,7],3.5,.146,.48,-.4,56)
            continue
        p.chord('pad' if not small else 'keys',ch,.017,.092 if up else .146,7.77,-.154,54)
        if not small:
            for x in (1.5,3.,5.5,7.):p.chord('gtr',ch,x,.119,.364,.442,57)
        if up:p.strings(ch,.093,58)
        idx=['keys','gtr','','','lead','setar','piano','gtr','lead','tar'][s]
        phrase=roof[j] if up else home[j]
        p.playbar(idx,phrase,.447 if idx in ('setar','tar','gtr') else .382,.06,grace=.194)
        if up or s==7:
            p.playbar('spark' if up else 'tar',phrase,.204,-.393,offset=.053,octave=-12 if up else 12)
            if j==7:p.horn(ch,6.5,.258,.734)
    for n in (8,16,32,48,64):p.lift(n,.253,1.86)
    endnote(p,60,36,[0,4,7,14],60,'tar')
    p.finish(1.434,.218,.231,-17.03)

def haft(preview=0):
    """Ten eighths in three, two, two and three. The last three are a reply to the seven."""
    p=Program(9,116.75,10,7,tail=4.274,pre=.338,preview=preview)
    p.tape('tork',.092,42.5,8,.834,offset=-.141,ramp=.023,tail=.516,pan=-.067)
    riff=line('0:69 1:67 2:69 3:72:1.79 5:74:1.33 7:72 8:69 9:65|0:63.44 1.4:65 2:67 3:69 4:67 5:65:1.47 7:60 9:63.41|0:65 1:67 2:69 3:72 4:74 5:75.41:1.71 7:74 8:72 9:69|0:67:2.55 3:65 4:63.4 5:60 6:63.4 7:65:2.06|0:69:1.48 2:72 3:74 4:75.39 5:77:1.63 7:75.4 8:74 9:72|0:69 1:67 2:65 3:63.4 4:65 5:67 6:69 7:72:2.1|0:72 1:74 2:72 3:69 4:67 5:65 6:63.43 7:60 8:58 9:60|0:63.4 1:65 2:67 3:65:3.8 7:53 8:60 9:65')
    b=line('0:77:2.58 3:75.44 4:74 5:72:1.8 7:69 8.66:67|0:65:4.68 5:67 6:69 7:72:2.07|0:74 1:75.41 2:77 3:79:1.61 5:77:1.46 7:74:1.8 9:72|0:69:3.8 5:67:1.44 7:65:2.15|0:63.43:2.53 3:65 4:67 5:69:1.83 7:72:2.48|0:74:1.72 2:72 3:69:1.91 5:67 6:69 7:65:2.65|0:69 1.46:67 2:69 3:72 4:69 5:67 6:65 7:63.41 8:60 9:63.41|0:65:5.36 7:72 8:69 9:67')
    for n in range(p.bars):
        if not p.bar(n):break
        s,j=divmod(n,8)
        solo=s in (1,2)
        bass=29 if solo else [29,36,34,29,34,36,36,29][j]
        if n<2:
            p.put('cello',0,41,8,.24,-.21)
            p.chord('santur',[5,0,9],.826,.246,7.12,.42,62,.761)
            continue
        if n in (8,9,23,39,47,55):
            p.drum('tom',.0,.303,-.14)
            p.drum('roll',7,.296,.063)
        else:
            pulse(p,'tom','0 3:.743 5:.92 7' if n%2==0 else '0 2 5:.72 7 9:.59',.423,-.065)
            pulse(p,'bak','1.5:.63 2 4:.8 6:.85 8.5 9:.73',.277,.311)
            pulse(p,'tap','0:.731 3 5:.741 7',.234,-.345)
            if s in (0,2,3,5,6):
                pulse(p,'daf','0 5:.681 7:.91',.34,.273)
                pulse(p,'frame','1 4:.71 6 9',.243,-.38)
                if not solo:
                    pulse(p,'heel','0 3:.411 5:.671 7:.846',.448)
                    for f in range(10):
                        p.drum('tings',f+.479,.116 if f%2 else .086,-.589)
            if j in (3,7):
                for z in range(7):p.drum('roll',7.46+z*.333,.144+.024*z,.421-.094*z)
        p.put('cello',-.147,bass+12,4.81,.202,-.39)
        p.put('cello',4.93,48 if bass==29 else 53,4.87,.186,-.36)
        if n>=14 and s!=4:
            for x,k in [(0,bass),(3,bass+12),(5,bass+7),(7,bass)]:
                p.put('finger',x,k,1.58 if x!=7 else 2.53,.572 if not solo else .419)
        if solo:
            if j in (3,7):
                for z,k in enumerate([77,72,69,65]):p.put('santur',7+.61*z,k,1.748,.182,.422,True)
            continue
        tune=b[j] if s in (4,6) else riff[j]
        lead={0:'santur',3:'tar',4:'flute',5:'kaman',6:'flute'}[s]
        p.playbar(lead,tune,.504 if lead in ('tar','santur') else .411,.048,grace=.429)
        if s in (3,5,6):
            p.playbar('tar' if s!=3 else 'spic',tune,.288,-.312,.045,octave=-12 if s!=3 else 0)
        if s in (0,4,6):
            p.put('violin',-.14,65,9.74,.119,-.14)
            p.put('violin',-.06,72,9.74,.092,.364)
        if s in (0,3,4,5):
            p.playbar('setar' if s!=5 else 'santur',riff[j][-3:],.234,.483,offset=.149)
    p.lift(24,.122)
    p.lift(40,.174)
    endnote(p,65,29,[5,9,0],65,'tar')
    p.finish(1.768,.216,.107,-17.58)

def last_light(preview=0):
    """The four station notes are the first phrase, and the last thing heard."""
    p=Program(10,72,8,5,tail=7.413,pre=.367,preview=preview)
    a=chart('Aa9 E6 Fsm7 DM7 Bm9 E7 DM7 A2')
    b=chart('DM9 E7 Csm7 Fsm Bm7 Cs7 Fsm7 E7')
    clear=chart('Aa9 E6 Fsm7 DM7 Bm7 E7 A2 Aa9')
    tune=line('0:69 1.55:73 3:76 4.51:71:2.71|0:68 1.54:71 3.5:73 4.5:71:2.9|.093:69 1.51:68 2.11:69 3.52:73 4.5:76 6:73|0:69:3.33 4.539:66 6:64|0:62 1.49:66 3:69 4.5:73:2.41|0:71 1.53:69 3:68 4.48:64:2.72|.05:66 1.5:69 3:73 4.5:69:2.8|0:64:4.08 5.746:61:1.5')
    climb=line('0:74:1.82 2:73 3.5:69 4.52:66 6:69|0:71 1.5:76 3:74 4.5:71:2.7|0:68 1.58:71 3:76 4.55:80:1.89 6.75:78|0:78:3.7 4.482:76 6:73|0:74 1.5:73 3:71 4.5:69:1.38 6:66|0:65 1.55:68 3:71 4.473:73:1.41 6:74|0:73:2.86 3.49:69 4.5:68 6:66|0:64:3.71 4.5:68 6:71')
    for n in range(p.bars):
        if not p.bar(n):break
        s,j=divmod(n,8)
        chart0=clear if s==4 else b if s==2 else a
        root,c=chart0[j]
        ch=voice(c,53)
        amp=[.84,1.,1.046,1.107,.734][s]
        if n>35:amp*=1.-.097*(n-36)
        p.put('piano',-.01,root+12,7.07,.35*amp,-.212,False,.015)
        if n>=38:continue
        pattern=[[0,1,2,1,2,1,0,1],[0,1,2,0,1,2,1,0],[0,1,2,1,2,0,1,2]][n%3]
        for u,q in enumerate(pattern):
            if s in (0,4) and u in (0,4,7):continue
            p.put('piano',u+[.0,.08,.116,.04,.0,.051,-.027,.04][u],ch[q],2.463,
                  [.189,.119,.159,.131,.18,.107,.127,.088][u]*amp,.232,False,.022)
        if s>0 and (s<4 or j<3):
            p.put('cello',-.15,root+12,7.85,.13,-.32)
            p.strings(c,[.06,.086,.102,.134,.072][s],low=57)
            if n%2==1:p.put('pad',-.13,ch[0]+12,7.84,.083,.47)
        if s in (2,3):
            pulse(p,'tom','0 3:.53 4:.689 6.5:.43',.236,-.22)
            pulse(p,'bak','1.54:.61 2 5:.73 6',.143,.29)
            p.drum('frame',.04,.185,.321)
            if s==3:
                p.put('finger',.041,root,5.54,.493)
                p.drum('deep',0,.447)
                p.drum('snap',4.043,.214,-.32)
                pulse(p,'sand','0:.43 1 2:.42 3:.85 4:.57 5 6:.49 7:.87',.109,.534)
        melody=climb[j] if s==2 else tune[j]
        instrument0=['piano','flute','violin','tar','setar'][s]
        p.playbar(instrument0,melody,.478*amp,.1,grace=.22 if s else 0.)
        if s in (1,3):
            p.playbar('santur',melody,.239,.332,.098,octave=0 if s==1 else 12)
            if j%2:
                for i,k in enumerate(ch[::-1]):
                    p.put('setar',5.016+.67*i,k+12,1.6,.266,-.418,True)
        if s==2:p.playbar('flute',melody,.23,-.18,.086,octave=-12)
        if s in (0,4) and j%2==0:p.put('chime',.146,melody[0][1]+12,6.,.094,-.412,True)
    p.lift(16,.118);p.lift(24,.212)
    p.bar(38)
    p.chord('piano',chord('Aa9')[1],.203,.159,12.,-.171,56,.212)
    p.put('cello',.092,45,8.3,.133,.23)
    p.bar(39)
    p.put('piano',.069,45,8.,.248)
    p.chord('piano',[9,4,1],.51,.136,9.45,-.1,52,.197)
    p.ident('santur',at=p.ps+.444,gain=.243,spacing=.644)
    p.ident('chime',at=p.ps+.444+.16,gain=.184,spacing=.653)
    p.bar(p.bars)
    p.put('piano',.0,45,12.,.269)
    p.chord('piano',[9,4,1,11],.232,.173,11.,.066,56,.23)
    p.put('setar',1.416,69,6.,.372,.02,True)
    p.finish(2.84,.379,.123,-18.418)

songs=[chenar,shomal,neon,mirror,peyk,blue,gilas,valiasr,haft,last_light]
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tracks',type=int,nargs='*',help='one-based track numbers, default all')
    parser.add_argument('--ids',action='store_true',help='remix dry station voices as well')
    parser.add_argument('--preview',type=float,default=0.,help='only render this many seconds to the work folder')
    options=parser.parse_args()
    if options.ids:station_ids()
    for track in options.tracks or range(1,len(songs)+1):
        if not (1<=track<=len(songs)):parser.error('choose tracks 1..10')
        songs[track-1](preview=options.preview)
