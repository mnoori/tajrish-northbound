"""Close-up Cedar package. Derive both shells from the authored car.

Run with the art venv, followed by Tools/Editor.ps1 Bake cedarfinish.
The traffic cars, wheels, master coach and standard LOD files are read-only.
"""
from pathlib import Path
from collections import defaultdict
import json
import numpy as np
import Coachwork
from Form import Mesh,X,Y,Z,O,vec,arr,frame,unit
from PanelMeshes import WORK,read_mesh,write_mesh,digest,bisect,surface,area

DEST=WORK/'CedarCoach'
STEEL='b6b7b4'
SATIN='8a918f'
DARK='141a20'
BLUE='233942'
METAL='CedarBright'
LAMP='CedarOptic'

def revise(m):
    # Preserve the original loft, opening dimensions, and all mounting
    # points. Replace the coarse badge, heater, lens and exhaust pieces
    # as assemblies, before the authoring library merges the sections.
    fixed=defaultdict(list)
    for name,parts in m.sections.items():
        for p,n,uv,col,f in parts:
            x,y,z=.5*(p.min(0)+p.max(0))
            c=bytes(col[0,:3].astype('u1')).hex()
            if name=='Car':
                if x<-1.94 and .554<z<.814 and abs(y)>.29:continue
                if x<-2.2 and c=='a31a17':continue
                if c==BLUE and z>1.331 and len(p) in (96,112):
                    # Roof gutter radius from 36 to 17 mm.
                    p=p-.019*n
                elif c==BLUE and z>1.06 and len(p)==96:
                    p=p-.008*n
            if name=='Metal':
                if c=='746851' and x<-.96:continue
                if c in ('5a5856','362326') and x<-1.89:continue
            if name=='Chrome':
                if x<-2.16 and z>.49:continue
                if x>2.27 and c=='b4bbb9':continue
            if name=='Solid' and c=='142033' and x<-2.2:continue
            if name=='Solid' and -1.12<x<-.995 and 1.<z<1.124 and .224<abs(y)<.49:
                # Replace the original rear bench's block-shaped bolsters.
                continue
            if name=='Rubber':
                if c=='171516' and x<-2.:continue
                if c=='1b1a1b' and x<-2.2:continue
                if c=='13161a' and x<-2.2 and abs(z-.499)<.002:continue
                if c=='13161a' and len(p) in (84,112) and z>.89:p=p-.007*n
                if c=='252625' and len(p)==84 and z>1.1:continue
            if name=='Light' and x<-2.:continue
            if name in ('TurnStrip','StopStrip') and x<-2.:continue
            fixed[name].append((p,n,uv,col,f))
    m.sections=fixed

def emblems(m):
    # One small hard-enamel medallion, two die-stamped cedar boughs and
    # a polished bevel. Front and rear use the same original motif.
    for x,z,side in ((-2.228,.789,-1.),(2.285,.601,1.)):
        origin=vec(x,0,z)
        axis=X*side
        m.lathe(METAL,origin,[(-.017,.038),(-.004,.046),(.006,.046),(.009,.042),
                (.011,.038),(.008,.036)],STEEL,n=32,r=frame(axis))
        m.disc('Solid',origin+axis*.0084,.038,'10272b',axis,n=32)
        m.hoop(METAL,origin+axis*.009,.037,.0014,'8d8e83',axis,n=28,sides=5)
        for level in range(3):
            w=.0133+.005*level
            h=.025-level*.013
            q=[origin+axis*.011+Y*(k*w)+Z*(h-abs(k)*.0135) for k in (-1.,0.,1.)]
            m.pipe(METAL,q,.00261,'dbdcd5',n=7,caps=True)
        m.tube(METAL,origin+axis*.011-Z*.024,origin+axis*.011+Z*.024,.0026,'c9c4aa',n=7)
    letters=[
        [[(.87,.89),(.68,1.),(.23,1.),(0,.78),(0,.22),(.23,0),(.68,0),(.91,.15)]],
        [[(.88,1.),(0,1.),(0,0),(.88,0)],[(0,.52),(.73,.52)]],
        [[(0,0),(0,1.),(.64,1.),(.96,.76),(.96,.26),(.65,0),(0,0)]],
        [[(0,0),(.48,1.),(.54,1.),(1.,0)],[(.2,.36),(.82,.36)]],
        [[(0,0),(0,1.),(.68,1.),(.91,.84),(.91,.64),(.69,.486),(0,.486)],[(.47,.486),(.97,0)]]
    ]
    # These are real rounded metal strokes. Increasing Y reads from
    # left to right in the chase camera, unlike a front-facing plate.
    for i,glyph in enumerate(letters):
        for stroke in glyph:
            q=arr([(-2.211,.356+.0387*i+.024*u,.518+.033*v) for u,v in stroke])
            m.pipe('Rubber',q+X*.003-Z*.001,.00342,'111515',n=5,caps=True)
            m.pipe(METAL,q-X*.001,.00261,'dbdcd5',n=6,caps=True)
    # Pressed lid cut and return. The painted top rolls over the rear
    # fascia with the centre crown of the existing trunk skin.
    y=np.linspace(-.631,.631,41)
    lid=np.stack((np.full_like(y,-2.196),y,.818+.041*(1.-(y/.73)**2)),1)
    m.pipe('Rubber',lid,.0032,'131920',n=6)
    m.pipe('Car',lid-X*.0006+Z*.005,.004,BLUE,n=7)
    cut=2.236-.029*(.497-.47374+.00574*(y/.773)**2)/.045
    cut-=.054*(np.maximum(0.,np.abs(y)/.773-.72)/.28)**2
    groove=np.stack((-cut,y,np.full_like(y,.497)),1)
    m.pipe('Rubber',groove,.0039,DARK,n=6)

def plate(m):
    # A lock cylinder in a satin handle, two individual plate lamps, and
    # recessed fixings just outside the printed Persian registration.
    m.bevel('Rubber',(-2.221,0.,.722),(.046,.633,.039),.012,DARK,steps=2)
    m.bevel(METAL,(-2.243,0.,.733),(.022,.614,.016),.0074,STEEL,steps=2)
    m.bevel('Car',(-2.223,0.,.744),(.041,.603,.012),.0052,BLUE,steps=2)
    m.tube(METAL,(-2.231,0,.717),(-2.251,0,.717),.0129,SATIN,n=16)
    m.box('Rubber',(-2.252,0,.717),(.003,.014,.0034),DARK)
    for sign in (-1.,1.):
        m.bevel('Rubber',(-2.234,.176*sign,.71),(.018,.093,.019),.007,DARK)
        m.box('Light',(-2.242,.176*sign,.705),(.005,.069,.006),'ffdfa747')
        m.box(METAL,(-2.224,.279*sign,.628),(.006,.0038,.133),SATIN)
        for z in (.686,.57):
            p=vec(-2.225,.266*sign,z)
            m.tube(METAL,p,p-X*.004,.0049,'b2ad9c',n=10)
            m.box('Rubber',p-X*.0041,(.001,.0054,.0013),'353435')
    # Rolled, hollow tailpipe with a narrow dark soot lip.
    m.lathe('Metal',(-2.168,-.523,.185),[(-.262,.042),(-.082,.042),(-.038,.052),(.026,.052),
            (.042,.051),(.046,.049),(.046,.045),(.039,.043),(-.024,.043)],
            arr([[83,84,80,255],[96,94,92,255],[122,123,117,255],[153,155,153,255],
                 [168,163,147,255],[186,184,181,255],[133,130,123,255],[50,46,42,255],[14,14,15,255]]),
            n=28,r=frame(-X))
    m.disc('Rubber',(-2.146,-.523,.185),.044,'0b0b0c',-X,n=28)
    m.hoop(METAL,(-2.213,-.523,.185),.047,.0017,'9c9b93',-X,n=28,sides=5)

def lamps(m):
    # Lens alpha selects a real circuit: brake, indicator, reversing,
    # running light or an unpowered retroreflector. Each rectangular
    # section has its own silvered edge and a rounded transparent cap.
    for sign in (-1.,1.):
        with m.at((-2.188229,sign*.576,.678),r=sign*4,s=(1,sign,1)):
            m.bevel('Rubber',O,(.113,.447,.21),.021,'11171b',steps=3)
            m.bevel(METAL,(-.054,.0,.0),(.018,.424,.186),.008,'5a5350',steps=2)
            m.bevel('Rubber',(-.061,0,0),(.019,.415,.181),.009,'321316',steps=2)
            bands=[(0.,.040,.406,.088,'ad101a33'),(-.154,-.046,.093,.065,'c8c8bd99'),
                   (-.019,-.046,.168,.065,'85141bcc'),(.135,-.046,.13,.065,'da590c66')]
            for y,z,w,h,color in bands:
                m.bevel(LAMP,(-.074,y,z),(.031,w,h),.0089,color,steps=3)
            m.box('Metal',(-.084,.0,-.008),(.006,.398,.003),'633233')
            for y in (-.187,.186):
                m.tube(METAL,(-.088,y,.004),(-.092,y,.004),.0043,'9e877c',n=9)
        # Sweep one continuous wraparound side marker over the quarter.
        with m.at(s=(1,sign,1)):
            curve=arr([[-2.244,.774],[-2.229,.799],[-2.201,.821],
                       [-2.167,.832],[-2.112,.839],[-2.062,.841],[-2.016,.846]])
            for key,h,b,color in (('Rubber',.088,.0,'231a20'),(LAMP,.077,.005,'9c151bcc')):
                rows=[]
                for height,inset in ((h,-.011),(h-.006,0.),(0.,.003),(-h+.006,0.),(-h,-.011)):
                    rows.append(np.c_[curve[:,0],curve[:,1]+b+inset,np.full(len(curve),.681+height)])
                m.grid(key,rows,color)
            m.bevel('Rubber',(-2.015,.824,.681),(.013,.053,.173),.004,'1d1819')
        m.bevel('Rubber',(-2.234,sign*.606,.277),(.034,.184,.042),.009,'192129',steps=2)
        m.bevel(LAMP,(-2.246,sign*.606,.277),(.016,.163,.028),.007,'a31b22ff',steps=2)
        m.bevel('Metal',(-2.259,sign*.606,.261),(.005,.153,.003),.0013,'625c56')
        # Quarter rubbing strip terminus and small parking sensor collars.
        for y in (.263,.701):
            p=vec(-2.274,y*sign,.408)
            m.tube('Rubber',p+X*.006,p-X*.002,.0135,'101619',n=18)
            m.disc('Solid',p-X*.0021,.0108,'36393b',-X,n=18)
    m.bevel(METAL,(-2.275,0.,.448),(.011,1.551,.005),.0023,'b1aaa0',steps=2)
    for x,z in ((-2.193,.244),(-2.244,.328)):
        m.bevel('Rubber',(x,0.,z),(.011,1.118,.005),.0023,'17191c')
    m.bevel('Rubber',(-2.212,.307,.272),(.043,.107,.054),.011,'19212a',steps=2)
    m.bevel('Car',(-2.234,.307,.272),(.012,.098,.049),.005,BLUE,steps=2)

def cabin(m):
    # Rear parcel shelf and its two broad speaker surrounds are visible
    # through the backlight. Keep the high brake lamp free of the shelf.
    m.bevel('Solid',(-1.314,0.,.916),(.445,1.292,.038),.016,'373d41',steps=2)
    for s in (-1.,1.):
        for x,y,z in ((-1.579,.794,.952),(-.94,.684,1.365),(.332,.692,1.361),(.994,.802,.889)):
            m.ball('Car',(x,y*s,z),(.032,.032,.032),BLUE,n=14,v=8)
        for off in (-.061,.061):
            y=.357*s+off
            m.tube('Metal',(-1.069,y,.987),(-1.049,y,1.093),.007,'979792',n=10)
            m.tube('Rubber',(-1.069,y,.987),(-1.065,y,1.011),.013,'25272a',n=10)
        m.bevel('Solid',(-1.052,s*.357,1.102),(.124,.269,.122),.049,'41494b',r=(0.,-7.,0.),steps=3)
        m.bevel('Solid',(-1.112,s*.357,1.094),(.017,.207,.076),.008,'3b4146',r=(0.,-7.,0.),steps=2)
        with m.at((-1.324,s*.404,.939),s=(.77,1.,1.)):
            m.tube('Rubber',O,Z*.005,.122,'14171b',n=26)
            m.hoop('Metal',Z*.006,.117,.0032,'414748',n=26,sides=5)
            for x in np.linspace(-.092,.092,11):
                y=np.sqrt(.107**2-x*x)
                m.box('Solid',(x,.0,.945-.939),(.009,2*y,.003),'353638')
    m.bevel('Rubber',(-.772,.0,1.448),(.112,.047,.016),.0075,'101316',steps=2)

def build_body(low):
    m=Mesh('Cedar')
    Coachwork.coach(m,BLUE,False,False,51,True)
    for name,v,t in m.flat():
        original,faces=low[name]
        if not np.array_equal(v,original) or not np.array_equal(t,faces):
            raise ValueError('Rebuild original CedarBody before deriving the close-up pass: '+name)
    revise(m)
    emblems(m)
    plate(m)
    lamps(m)
    cabin(m)
    return {name:(v,t) for name,v,t in m.flat()}

def remap(lod,damaged,stage):
    coated={'Car':'CedarCoat','Windscreen':'CedarSolar',LAMP:LAMP,METAL:METAL}
    sections=defaultdict(list)
    for key,(v,t) in lod.items():
        v=v.copy()
        if key in coated:
            name=('Crush' if damaged else '')+coated[key]
        elif damaged:
            name=surface(key,v)
        else:name=key
        if damaged:
            v,t=bisect(v,t,(.105,.209,.429)[stage])
        sections[name].append((v,t))
    out={}
    for key,blocks in sections.items():
        offsets=np.cumsum([0]+[len(v) for v,t in blocks])[:-1]
        out[key]=(np.concatenate([v for v,t in blocks]),
                  np.concatenate([t+int(start) for (v,t),start in zip(blocks,offsets)]))
    assert abs(area(lod)-area(out))<.0003
    return out

def run():
    DEST.mkdir(parents=True,exist_ok=True)
    master=WORK/'Levels'/'CedarBody.tj'
    assert digest(WORK/'Objects'/master.name)==master.with_suffix('.sha').read_text().strip()
    bands,levels=read_mesh(master)
    original=levels[0]
    levels[0]=build_body(original)
    def bounds(lod):
        p=np.vstack([v['p'] for v,t in lod.values()])
        return np.stack((p.min(0),p.max(0)))
    assert np.all(np.abs(bounds(levels[0])-bounds(original))<.00001)
    # The chase camera uses full detail; the distant driver remains on
    # the existing two silhouette levels. No change in physical bounds.
    bands[1:]=(.131,.067)
    manifest={}
    for damaged in (False,True):
        name=('Crush' if damaged else '')+'CedarRoadBody'
        path=DEST/(name+'.tj')
        result=[remap(lod,damaged,i) for i,lod in enumerate(levels)]
        write_mesh(path,bands,result)
        check,readback=read_mesh(path)
        assert np.array_equal(check,bands)
        counts=[sum(len(t) for v,t in lod.values()) for lod in readback]
        manifest[name]={'input':digest(master),'mesh':digest(path),'triangles':counts,
                        'materials':sorted(set().union(*readback))}
        print(name,counts,manifest[name]['materials'],flush=True)
    (DEST/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf8')

if __name__=='__main__':run()
