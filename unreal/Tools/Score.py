"""Four original cues for Second Sun. All rhythmic offsets are written in eighth notes.
A, C#, E, B are the chime that the player hears inside the taxi. The fourth note
becomes A in the counterfeit version. The two versions trade answers in the coda.
"""
from Resonance import *
from dataclasses import dataclass
import argparse

# Bass, voicing around A3, two notes to catch on the way to the next downbeat.
A=(45,[57,61,64,71],76,73)
G=(43,[55,62,65.96,69,71],74,71)
D=(42,[54,57,62,69],73,69)
E=(40,[56,59,62,66],76,68)
Bm=(47,[57,62,66,69,73],74,71)
C=(49,[57,61,64,69],73,76)
Fsharp=(42,[57,61,64,68],73,69)
D2=(38,[57,62,64,66,73],74,66)
Am=(45,[57,60.55,64,67,69],72.55,69)
B=(47,[59,63,66,69],75,78)
H=(40,[57,59,62,64],74,71)

# Melodic motifs. Microtonal turns, grace notes and the occasional short rest.
hook=[
[(0,69,1.37),(1.59,73,.68),(2.927,76,1.15),(4.86,71,.793)],
[(.0,74,1.64),(1.92,73,.71),(2.887,71,.86),(4.01,70.53,.43),(4.59,69,.98)],
[(.0,66,1.881),(2.,69,.8),(3.02,73,.764),(3.99,74,.34),(4.48,73,.276),(4.981,69,.712)],
[(.0,71,2.84),(3.92,69,.53),(4.94,68,.75)],
[(.0,69,1.61),(1.89,71,.852),(3.,73,1.45),(4.55,74,.489),(5.12,76,.75)],
[(0.,78,1.45),(1.74,76,.74),(2.936,74,1.27),(4.39,73,.31),(4.88,71,.825)],
[(.0,69,1.11),(1.32,66,.964),(2.952,64,1.76),(5.03,68,.73)],
[(.0,69,3.61),(4.37,73,.424),(5.04,71,.684)]]
answer=[
[(0.,76,1.67),(1.771,78,.78),(3.01,81,2.67)],
[(0.,79,1.7),(1.847,78,.456),(2.35,76,.514),(3.,74,1.43),(4.847,71,.734)],
[(.0,73,1.37),(1.549,74,.527),(2.34,73,.321),(3.,69,1.538),(4.91,66,.894)],
[(.0,68,1.43),(1.641,69,.853),(3.,71,2.59)],
[(0.,66,1.413),(1.598,69,1.09),(2.94,74,1.131),(4.189,73,.516),(5.02,71,1.)],
[(.018,73,2.369),(2.54,76,.419),(3.07,78,1.343),(4.617,76,.874)],
[(.0,74,1.53),(2.,73,.883),(3.016,71,.718),(4.312,70.55,.32),(5.,68,.737)],
[(.0,69,2.556),(3.37,64,1.63)]]
shadow=[
[(.0,69,1.52),(2.,70.55,.61),(3.,72.63,2.46)],
[(0.,74,1.12),(1.98,72.53,1.3),(3.61,70.55,1.9)],
[(0.,69,2.72),(4.81,66,.84)],
[(0.,68,2.89)],
[(.0,69,1.29),(1.51,73,.97),(3.,76,2.39)],
[(0.,79,1.207),(1.37,78,1.39),(3.1,74,1.963)],
[(0.,73,1.49),(1.796,71,.98),(3.,69,1.66),(5.,68,.75)],
[(0.,71,2.481),(4.,64,.612),(5.,68,.712)]]
progressions=[
 [A,G,D,E,A,Bm,E,A],
 [Fsharp,G,D,E,Bm,D2,H,A],
 [Am,G,D,E,A,G,D,E],
 [A,C,D2,Bm,D2,C,H,A],
]
@dataclass
class Section:
    changes:int;instrument:str;drums:float;drive:float;lift:float;pattern:int=1
class Score:
    def __init__(self,pulse,bars,name,bonus=0.,lead=0.):
        self.unit=60./(pulse*3)
        self.name=name
        self.duration=bars*self.unit*6+bonus
        self.offset=lead
        self.dry=np.zeros((int(round(self.duration*rate)),2),dtype=F)
        self.top=np.zeros_like(self.dry)
        self.loop=bonus==0.
        self.pulse=pulse
    def event(self,s,x,k=.6,pan=0.,direct=False,human=.0):
        # Slightly different timing on every attack, but theme and drum share downbeats.
        pos=self.offset+s*self.unit+rng.uniform(-human,human)
        mix(self.dry if direct else self.top,x,pos,k,pan,self.loop)
    def bar(self,number,chord,style,figure):
        n=number*6;bassNote,voicing,up,down=chord
        idx=number%8
        scale=style.lift
        for j,f in enumerate(voicing[:-1] if idx in (3,6) else voicing):
            pan=np.clip((j-2)*.41+.129*(-1)**number,-.86,.86)
            self.event(n+.043*j,string(f,round(self.unit*6,3)),.132*scale,pan,human=.021)
        # Two hands pick across the courses. Descent ends on the neighbouring string.
        stroke=[(.0,voicing[0],.505),(.965,voicing[2],.317),(2.,voicing[1],.406),(3.,voicing[-1],.393),(4.516,voicing[1],.217),(5.03,voicing[2],.211)]
        if idx%2:stroke=[(.0,voicing[0],.501),(1.577,voicing[1],.255),(2.,voicing[2],.235),(3.,voicing[1]+12,.329),(3.991,down,.238),(5.03,voicing[0]+12,.183)]
        for j,(beat,key,amp) in enumerate(stroke):
            if style.pattern==0 and j in (1,3,5):continue
            self.event(n+beat,course(key,1,j%3),amp*(.48+.23*style.drive),-.451+.22*(j%2),human=.013)
            if j in (3,5) and style.pattern==2:self.event(n+beat+.431,course(key,0,1),amp*.378,.47,human=.006)
        if idx in (0,2,4,7):
            self.event(n,course(voicing[-2],2,1),.113,.594)
        # The bass doubles the frame drum in octaves and approaches from a fifth.
        for beat,f,k,d in [(0.,bassNote,.47,2.31),(2.547,bassNote+12,.191,.348),(3.028,bassNote,.358,1.47),(5.029,bassNote+7,.21,.713)]:
            if beat>0 and style.drive<.27:continue
            self.event(n+beat,bass(f,round(d*self.unit,3)),k*(.36+.713*style.drive),.0,True,.004)
        if style.drums>0.:
            rhythm=[(0.,'tom',.684,-.29),(2.,'skin',.424,-.33),(3.,'frame',.565,.47),(4.017,'wood',.227,-.56),(5.019,'skin',.351,-.34)]
            if idx in (1,5):rhythm+=[(1.743,'snap',.231,.17),(2.545,'tom',.382,-.171),(4.51,'snap',.215,.61)]
            if idx%4==3:rhythm+=[(4.358,'tom',.481,-.37),(4.727,'skin',.362,-.223),(5.365,'skin',.332,-.327),(5.709,'skin',.257,.11)]
            for beat,name,k,pan in rhythm:
                self.event(n+beat,hand(name,(idx+int(beat))%4),k*style.drums,pan,True,.007)
            if style.pattern==2:
                for s in [0.,3.]:
                    self.event(n+s,hand('kick'),(.504 if not s else .372)*style.drive,0.,True)
                self.event(n+3.057,hand('clap',idx%3),.234*style.drums,.162,True)
                if idx%2==1:self.event(n+5.,hand('kick'),.306*style.drive,0.,True)
            for i in range(6):
                self.event(n+i+.021,hand('ring',i%4),(.132+.115*(i%3==0))*style.drums,.68,True,.008)
                if style.pattern:self.event(n+i+.48,hand('sand',i%4),.132*style.drums,-.682,True,.015)
        if not figure:return
        prev=0
        for j,(start,key,length) in enumerate(figure):
            f=n+start
            gain=.77+.147*(j==0)+rng.uniform(-.068,.062)
            if style.instrument in ('mezrab','duo','bright'):
                self.event(f,course(key,0,(idx+j)%3),.585*gain,.157,human=.009)
                self.event(f+1.503,course(key,0,1),.127*gain,-.65)
                self.event(f+3.012,course(key,0,2),.058*gain,.65)
                if length>1.33 and (idx+j)%2==0:
                    # Restrained tremolo on held notes with a single grace note.
                    for l in range(1,int(length/.295)):
                        self.event(f+.277*l,course(key,0,l%3),.252*gain*(.724**l),.23,human=.01)
                if j==0 and idx in (2,4,6):self.event(f-.206,course(key-.68,0,1),.164,-.09)
                if style.instrument=='bright':
                    self.event(f,course(key+12,3,1),.271*gain,-.61,human=.008)
            if style.instrument in ('bow','duo'):
                self.event(f,bow(key-12,round(length*self.unit,3),-1 if j==0 else 0),.211*gain,.203,human=.014)
            if style.instrument in ('reed','bright'):
                self.event(f,reed(key,round(length*self.unit,3),prev),gain*.264,-.144,human=.016)
                self.event(f+1.53,reed(key,round(length*self.unit,3),prev),.057*gain,.59)
            if style.instrument=='stars':self.event(f,glass(key+12),gain*.21,-.11+idx*.047)
            prev=key
    def write(self,level=-19.1):
        print('Mastering',self.name,flush=True)
        filt=filter(self.top,91,14300)
        duck=np.mean(abs(self.dry),1)
        env0=ss.sosfilt(ss.butter(1,8.,fs=rate,output='sos'),duck)
        filt*=np.clip(1.-.916*env0,.651,1.)[:,None]
        y=room(filt,2.21,.231,self.loop)+self.dry
        y+=.098*filter(y,2190,10113,1)
        master(self.name,y,level,loop=self.loop)
def piece(title,pulse,plan):
    score=Score(pulse,8*len(plan),title)
    for section,s in enumerate(plan):
        print(title,section,s.instrument,flush=True)
        theme=[hook,answer,shadow,hook][s.changes]
        for n,chord in enumerate(progressions[s.changes]):
            figure=theme[n] if s.instrument and (s.instrument!='stars' or n%4 in (0,2)) else None
            score.bar(8*section+n,chord,s,figure)
    score.write()
def boulevard():
    piece('Raah',91.,[
        Section(0,'',.51,.62,.996),Section(0,'mezrab',.861,.872,1.116,2),
        Section(1,'reed',.962,.986,.726,2),Section(2,'',.431,.641,1.21,0),
        Section(2,'bow',.736,.752,.952),Section(1,'duo',.975,1.,1.08,2),
        Section(3,'bright',1.016,1.,1.15,2),Section(0,'',.721,.866,.962,2),
        Section(1,'mezrab',.582,.68,.898),Section(3,'stars',.392,.561,1.054,0)])
def title():
    piece('Aftab',72.,[Section(0,'mezrab',.0,.243,1.294,0),Section(1,'reed',.514,.485,1.323,1),
      Section(0,'duo',.64,.57,1.297,1),Section(3,'stars',.131,.183,1.211,0)])
def racing():
    piece('YellowLine',114.,[Section(0,'mezrab',.97,.881,.81,2),Section(1,'bright',1.027,1.,.877,2),
            Section(2,'duo',1.,.996,1.,2),Section(0,'',.93,1.,1.,2),Section(1,'duo',1.,1.03,1.06,2),
            Section(3,'bright',1.,1.,1.035,2)])
def flame():
    # Timed around the first gilded wing appearing above the pool at 6.34 seconds.
    p=Score(78.,16,'Birthday',bonus=5.17,lead=.19)
    for j,chord in enumerate([D2,H,Bm,E]):
        for i,k in enumerate(chord[1]):
            p.event(6*j+.055*i,string(k,2.111),.173+.021*j,-.79+.361*i)
        p.event(6*j,glass(chord[2]),.217,-.071)
        if j==3:
            for i,key in enumerate([64,66,68,71,76,80]):
                p.event(6*j+i,course(key,2),.162*(1.+.22*i),-.62+i*.234)
    for j,chord in enumerate([A,G,D,E,A,Bm,E,A]):
        p.bar(4+j,chord,Section(0,'bright' if j<4 else 'duo',.897 if j<4 else .676,1.,1.,2 if j<4 else 1),hook[j])
    for n,chord in enumerate([D2,C,H,A]):
        p.bar(12+n,chord,Section(0,'mezrab',.618 if n<3 else .0,.317,1.45,0),answer[4+n])
    for i,k in enumerate([45,52,61,64,69,71,76,81]):
        p.event(96.+i*.098,course(k,2),.446,-.731+.207*i)
        p.event(96.,string(k,2.141),.183,-.714+.197*i)
    p.write(-18.4)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stems',nargs='*')
    keys=p.parse_args().stems
    for fn in [title,boulevard,racing,flame]:
        if not keys or fn.__name__ in keys:fn()
