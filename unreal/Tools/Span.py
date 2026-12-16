"""Facade-supported overhead lines along the established shop run."""
from Frontage import *
from Pishtaz import world,yaw,B,FA
def terminals():
    site={}
    for line in (data/'Frontage.plan').read_text().splitlines():
        w=line.split()
        if not w[0].startswith('Imarat'):continue
        j=int(w[0][-2:])
        if levels[j]<1:continue
        p=arr(w[1:4])
        station=round(float(nearest(p)))
        R=rot(float(w[4]))
        dh=seed('Shemiran flats'+str(j)).uniform(2.95,3.46)
        site[station]=(p+Z*(floor+dh-.034),R@(-Y),R@X,(base*.5-.414)*float(w[7]))
    site[0]=(world((0.,0.,8.914)),rot(yaw)@X,rot(yaw)@Y,FA-.574)
    return site

def hook(m,spec,t):
    c,n,k,r=spec
    p=c+r*t*k
    with m.at(p,degrees(atan2(n[1],n[0]))):
        m.box('Metal',(.174,.0,.0),(.273,.192,.613),'615d59')
        for h in (-.207,.208):
            m.tube('Metal',(.241,.0,h),(.344,.0,h),.037,'373a3c',6)
        m.tube('Metal',(.25,.0,.0),(.721,.0,.0),.039,'43474d',8)
        m.tube('Metal',(.287,.0,-.223),(.667,.0,.0),.019,'4b4645',6)
        m.tube('Metal',(.697,.0,-.404),(.697,.0,.382),.031,'5c524b',7)
        for z in (-.311,.0,.311):
            m.tube('Metal',(.697,.0,z),(.902,.0,z),.024,'403d37',7)
            for a in (.746,.815,.886):
                m.tube('Solid',(a,.0,z),(a+.023,0.,z),.064,'855a41',10)
        return m.point([.904,.0,.0])

def wire(m,p,q,j):
    # Solve the unequal-height catenary at constant horizontal tension.
    c=p+Z*(.311*j);d=q+Z*(.311*j)
    L=dist((q-p)[:2]);h=q[2]-p[2]
    a=(225.+38.*j)
    b=L*.5-a*asinh(h/(2.*a*sinh(L/(2.*a))))
    t=np.linspace(.0,1.,37)
    u=c+np.outer(t,(q-p)*vec(1,1,0))+np.outer(a*(np.cosh((L*t-b)/a)-cosh(-b/a)),Z)
    assert dist(u[-1]-d)<.00001
    m.pipe('Rubber',u,.0118,'1f2127',6)
    return u
def run():
    anchors=terminals()
    segments=[]
    for key,i,s,j,t in [(18,32,-.798,0,.857),(73,72,-.836,1009,.611),(149,152,-.9,929,.721),
        (211,210,-.873,872,.915),(383,362,-.817,758,-.927),(621,636,.673,438,-.821),
        (765,769,.961,349,-.921),(867,852,-.827,237,-.837),(1002,997,.56,87,.743),(1049,0,-.945,45,.313)]:
        m=Mesh('Cord%04d'%key)
        p=hook(m,anchors[i],s);q=hook(m,anchors[j],t)
        for k in (-1,0,1):seg=wire(m,p,q,k)
        segments.append(seg)
        print(key,round(float(dist(p-q)),1),'m',m.save())
    for i,u in enumerate(segments):
        for j,v in enumerate(segments[:i]):
            from scipy.spatial import cKDTree
            def dense(x):
                return (x[:-1,None,:]+np.diff(x,axis=0)[:,None,:]*np.arange(20)[None,:,None]/20.).reshape(-1,3)
            near=float(cKDTree(dense(u)).query(dense(v))[0].min())
            if near<.624:print('close',i,j,near)
if __name__=='__main__':run()
