"""Offline listening tests for the vehicle mix and the loose radio stems.

These deterministic ramps test approximate gains and pitches on a silent machine.
They are not a capture from Unreal. UE supplies spatialization, filtering,
pitch interpolation, occlusion and real controls during play.
"""
from ChenarStudio import *
import argparse

def ramp(t,*points):
    times,values=zip(*points)
    return np.interp(t,times,values).astype(F)
def clip(key):
    return read(audio/(key+'.wav'),False)
def spin(x,t,pitch):
    i=np.cumsum(np.zeros_like(t)+pitch,dtype='d')
    j=(i%len(x)).astype('i')
    u=((i%len(x))-j).astype(F)
    return x[j]+(x[(j+1)%len(x)]-x[j])*u[:,None]
def voice_level(data):
    dbfs=20*np.log10(np.max(np.abs(data))+.0000001)
    return round(float(dbfs),2)
def loops(target):
    # Turn on a dry street, two changes of gear, then a skid and a wet return.
    t=timebase(31.5)
    out=np.zeros((len(t),2),dtype=F)
    def bed(name,gain,pitch=1.):
        x=spin(clip(name),t,pitch)
        out[:]+=x*(np.zeros_like(t)+gain)[:,None]
    def hit(name,at,gain,pan=0.):
        y=read(audio/(name+'.wav'))
        panadd(out,y,at,gain,pan)
    rpm=ramp(t,(0,825),(2.9,825),(3.38,1630),(7.,4910),(7.36,2740),(10.36,4680),(10.59,3000),
             (12.8,4060),(13.23,3820),(14.58,1230),(15,825),(17.73,825),(18.13,1740),(21.,4020),
             (21.24,2450),(22.62,3070),(23.73,825),(31.5,825))
    speed=ramp(t,(0,0),(3,0),(7.,10.6),(10.4,18.),(12.78,22.8),(13.45,19.72),(14.52,2.82),(14.97,0.),
               (17.8,0.),(21.,9.1),(22.62,12.85),(23.5,0.),(31.5,0.))
    gas=ramp(t,(0,0),(2.91,0),(3.24,.93),(6.97,.95),(7.19,.3),(7.5,.77),(10.27,.79),(10.51,.32),(10.88,.62),
             (12.8,.65),(13.,0),(17.48,0),(17.91,.86),(20.87,.81),(21.18,.2),(21.53,.54),(22.61,.71),(22.81,0),(31.5,0))
    wet=ramp(t,(0,0),(15,0),(19.2,.67),(24.5,.82),(31.5,.72))
    fx=.88
    dist=ramp(t,(0,1),(25,1),(27.1,.63),(31,0))
    volume=fx*dist*(.131+.211*gas+.12*sbend((rpm-811.)/3610.))
    a=sbend((rpm-1010.)/493.);b=sbend((rpm-1830.)/901.);c=sbend((rpm-3310.)/1360.)
    for key,level,base in [('CamIdle',1.-a,900.),('CamUrban',a*(1.-b),1680.),
                           ('CamPull',b*(1.-c),3120.),('CamTop',c,5160.)]:
        bed(key,volume*np.sqrt(level),np.clip(rpm/base,.44,1.78))
    bed('CamOpen',volume*.36*gas*sbend((rpm-1440.)/1490.),np.clip(rpm/3120.,.44,1.78))
    roll=fx*np.sqrt(speed/26.)
    bed('Tires',roll*(.319-.076*wet),.713+.022*speed)
    bed('TyreWet',roll*.389*wet,.796+.013*speed)
    bed('Wind',fx*.348*sbend(speed/24.3),.71+.018*speed)
    slip=ramp(t,(0,0),(12.85,0),(13.05,.66),(13.38,.94),(14.41,.43),(14.6,0),(22.27,0),(22.54,.72),(23.42,.44),(23.7,0))
    bed('TyreDry',fx*slip*(.623-.313*wet),.966+.146*sbend(speed/21.)-.184*slip)
    bed('Navab',.293*fx)
    bed('Drizzle',fx*wet*.533)
    bed('Scrub',fx*ramp(t,(0,0),(13.58,0),(13.69,.33),(14.22,.18),(14.41,0)),.978)
    for at in (7.13,10.48,21.12):hit('Shift',at,fx*.33)
    hit('PassSoft',.01,fx*.51,-.37)
    hit('RoadHorn',1.27,fx*.27,.32)
    hit('TyreLash',12.997,fx*.423)
    hit('BodyHit0',13.608,fx*.74,-.327)
    hit('BodyTap1',14.68,fx*.452,.137)
    hit('BodyCrush1',22.884,fx*.987,.139)
    hit('Door',25.17,fx*.68)
    for j in range(11):
        hit('Foot'+str(j%2*3),25.91+.476*j,fx*.384,.098*(-1)**j)
        hit('WetStep'+str(j%2),25.926+.476*j,fx*.342,.187*(-1)**j)
    hit('PassFast',27.42,fx*.521,.437)
    print('Road peak before limiter',voice_level(out),flush=True)
    limit(out,.843)
    write(target/'RoadLevels.wav',fade(out,.073,.425))
def radio(target):
    # At factory settings, the dashboard host fades above the incoming deck.
    x=np.zeros((secs(5.)*10,2),dtype=F)
    for j in range(10):
        with sf.SoundFile(audio/('FM%02d.wav'%(j+1))) as f:
            song=f.read(secs(5.),dtype=F,always_2d=True)
        host=read(audio/('DJ%02d.wav'%(j+1)))
        t=timebase(5.)
        music=song*(1.-.22*sbend((len(host)/sr+.08-t)/.20))[:,None]
        tag=np.zeros_like(music);tag[:len(host)]=host[:,None]*(1.167 if j==9 else 1.52)
        summed=music+tag
        print('FM%02d'%(j+1),'combined peak',voice_level(.72*.943*summed),flush=True)
        panadd(x,fade(summed,.163,.141),5.*j,.72*.943)
    limit(x,.853)
    write(target/'StationLevels.wav',x)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=cache)
    parser.add_argument('--mp3',type=Path,help='optional export of the road mix')
    args=parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    radio(args.output)
    loops(args.output)
    if args.mp3:
        subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-nostdin','-y','-i',str(args.output/'RoadLevels.wav'),
            '-codec:a','libmp3lame','-b:a','320k','-id3v2_version','3','-metadata','title=Driving Audio · Offline Mix Test',
            '-metadata','artist=Tajrish · Second Sun','-metadata','comment=Scripted listening test of the game sound effects. Sources in Credits.md.',
            str(args.mp3)],check=True)
