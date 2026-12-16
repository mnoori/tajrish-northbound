"""Recirculating pools on a gentle descent. Each reach has a level surface.
Alternative exhibition configuration with flowing water in every run.
"""
from OrchardSpace import *
from Hoz import jet,coping
import Parterre
def basin(scene,m,rng):
    r0=basin_radius
    with m.at(local(basin_center,.0)):
        m.lathe('Granite',O,[(-.15,r0),(.099,r0),(.124,r0-.029),(.124,r0-.28),(-.16,r0-.288)],'c7baa9',n=80)
        coping(m,r0-.259,r0+.036,.163,.159,32,'Stone',['e2cebc','edddca','e1dace','dacdbf'],rng)
        m.lathe('Glaze',O,[(.019,r0-.264),(.161,r0-.264)],'6ac9e1',n=64,flip=True)
        m.disc('Rill',Z*.101,r0-.234,W,n=86,uv=ring(86)[:-1,:2]*r0)
        m.lathe('Glaze',O,[(-.011,.928),(.275,.952),(.319,.971),(.357,.921),(.396,.674),(.428,.525),(.497,.496),(.552,.43),(.57,.38),(.582,.3),(.584,.23),(.592,.1),(.6,.018)],'8bceed',n=75)
        m.hoop('Enamel',Z*.352,.916,.044,'4fb1ce',n=62,sides=8)
        m.hoop('Spray',Z*.105,1.12,.019,'c2eafdad',n=48,sides=5)
        for j in range(10):
            a=tau*j/10.
            jet(m,polar(a,.699,.437),polar(a+.23,1.543,.118),.221,.014,rng,j)
        jet(m,vec(.0,.0,.62),vec(.936,-.888,.119),1.12,.029,rng,2)
        for j in range(7):
            a=tau*j/7.
            jet(m,polar(a,.222,.623),polar(a+.11,1.367,.132),.627,.021,rng,j)
        for j in range(4):
            d=polar(j*pi/2+pi/4,1.75,.116)
            m.ball('Light',d,(.083,.083,.025),'a7fbff',n=12)
            scene.light(m.point(d+Z*.044),'7eefff',28.,1.63)
        m.hoop('Granite',Z*.0,r0+.483,.073,'cbb8a4',n=82,sides=5)
def stones(scene,m,lo,hi,w,rng):
    for side in [-1,1]:
        t=np.linspace(lo,hi,round((hi-lo)/.616)+1)
        for i,(u,v) in enumerate(zip(t[:-1],t[1:])):
            p=(u+v)*.5
            y=side*(w+.103)
            with m.at(local(p,y),ground_frame(p,y)):
                m.bevel('Granite',Z*(-.119),(v-u-.004,.211,.303),.013,rng.choice(['ccc7bc','ded2c3','e5d7cc','c8c2bc','e5dccc']))
                m.box('Glaze',vec(.0,-side*.113,-.069),(v-u-.001,.039,.143),'56afca')
                if i%3==2:m.box('Metal',(.0,side*.112,-.012),(.149,.019,.024),'4c4645')
    for x in [lo,hi]:
        m.bevel('Granite',local(x,.0,-.106),(.134,w*2+.181,.27),.018,'d9cdbd',ground_frame(x,.0))
def channel(scene,m,lo,hi,w,rng):
    stones(scene,m,lo,hi,w,rng)
    sections=max(2,round((hi-lo)/3.61))
    edges=np.linspace(lo,hi,sections+1)
    levels=[min(elev(v,w),elev(v,-w))-.018 for v in edges[1:]]
    for index,(u,v,h) in enumerate(zip(edges[:-1],edges[1:],levels)):
        if index>0:
            m.box('Enamel',vec(u,.0,h-.058),(.053,2*w,.111),'096080')
            vv=levels[index-1]
            m.quad('Spray',[vec(u+.021,-w,h-.009),vec(u+.021,w,h-.009),vec(u-.01,w,vv+.01),vec(u-.01,-w,vv+.01)],'b2ebefbc')
        m.quad('Rill',[vec(u,-w,h),vec(v,-w,h),vec(v,w,h),vec(u,w,h)],'ecffff',arr([[u,w],[v,w],[v,-w],[u,-w]]))
        # Fitted slate overflow cleats. Flow drops between reaches as the walk falls.
        x=(u+v)*.5
        m.lathe('Enamel',vec(x,0,h),[(-.17,.119),(.0,.094),(.027,.083),(.07,.046),(.089,.045)],'497889',n=12)
        jet(m,vec(x,.0,h+.094),vec(x+.075,-.025,h+.01),rng.uniform(.237,.502),.013,rng,-1)
        for j in range(rng.randint(3,6)):
            # A few plane leaves adrift at water level.
            d=vec(rng.uniform(u+.32,v-.32),rng.uniform(-w+.11,w-.11),h+.009)
            angle=rng.uniform(.0,tau);sz=rng.uniform(.041,.096)
            color=rng.choice(['a17436','976438','d4ac58','ad8344'])
            p=arr([d+polar(angle+a,sz*(.75-.25*cos(5*a)))for a in samples(10)[:-1]])
            m.raw('Silk',np.vstack([p,d+Z*.011]),[(j,(j+1)%10,10)for j in range(10)],color,Z)
def build():
    scene=Layout('FerdowsEvening');rng=seed('Garden of mirrors')
    for i,(lo,hi,w) in enumerate(garden_low):
        m=Mesh('Rill%02d'%i,scene)
        with m.at(P0,yaw0):channel(scene,m,lo,hi,w,rng)
        m.bake(flags=3,maxD=146.)
    m=Mesh('Darya',scene)
    with m.at(P0,yaw0):basin(scene,m,rng)
    m.bake(flags=2,maxD=176.)
    scene.save()
if __name__=='__main__':build()
