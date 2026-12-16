"""چتر. Spring steel umbrellas / hand sockets from the final fitted costume.
Articulation uses shoulder and wrist pivots from each of the twelve character meshes.
All geometry local to a vertical umbrella shaft. The right hand is at the origin.
"""
from Form import *
import sys
from Tailor import unpack
base=cache.parent
def poses():
    grips=[]
    for i in range(12):
        _,l=unpack(base/'Oratory'/('Local%02d.tj'%i))
        k,v,r,f=next(q for q in l[0] if q[0].startswith('Palm'))
        ids=(v['p'][:,1]>0.)&(r[:,1]>.97)
        # The grip sits against the curved fingers, a few mm toward the thumb.
        p=np.median(v['p'][ids],axis=0)
        j=r[ids][0]
        p[1]-=.009
        p[2]+=.015
        p[0]-=.002
        x,z,ex,ez=j[6:10]
        rest=p*100.
        top=j[13]
        grips.append([i,x,z,ex,ez,*rest,top])
    (data/'Chatr.tsv').write_text('\n'.join(fmt(row) for row in grips)+'\n')
    print('Grips fitted',len(grips))
canvas='ChatrSilk';frame='ChatrRib'
reed='553430';dark='242325';brass='d19547';champagne='f1cf80';steel='777977'
dyes=[('193651','152c49','cf9c61'),('933120','ab381f','e3a24c'),('16494a','1c6256','f4ba61'),
    ('ed9b26','ecaa37','8e4221'),('20212b','1b1c27','b5834d'),('8d122e','99223a','e19a58'),
    ('1b3461','f9d898','ea9841'),('25474e','243c41','e3c591'),('d2b587','e3cea3','a7652b')]
def parasol():
    m=Mesh('Chatr')
    # A wrapped cane grip, brass ferrules and a cuff button in metal. Alpha
    # encodes parts sharing one metal shader. The folding pieces use alpha 1.
    tip=.787
    m.tube(frame,Z*.083,Z*(tip+.057),.0063,'82714b00',n=12)
    m.lathe(frame,O,[(-.102,.014),(-.09,.017),(-.071,.016),(-.049,.014),(.036,.013),(.061,.015),(.084,.016)],'4c2a1700',n=18)
    for z in [-.077,-.073,.072,.078,.084]:
        m.hoop(frame,Z*z,.0154,.00167,'d0924300',n=18,sides=5)
    t=np.linspace(0.,pi*1.073,17)
    hook=np.stack([-.042+.042*np.cos(t),np.zeros_like(t),-.094-.042*np.sin(t)],axis=-1)
    m.pipe(frame,hook,.0132,'572d1900',n=11,caps=True)
    m.ball(frame,hook[-1],.0135,'d09e5b00',n=11,v=6)
    for z,r,w in [(tip,.016,.024),(tip+.046,.008,.038),(tip-.246,.016,.046),(tip-.279,.011,.018)]:
        m.tube(frame,Z*(z-.5*w),Z*(z+.5*w),r,'b9824200',n=13)
    m.ball(frame,Z*(tip+.061),.0091,'d9ae6c00',n=11,v=7)
    n=10
    def cloth(i,a,t):
        u,v=np.broadcast_arrays(a,t)
        bearing=(i+u)*tau/n
        sel=np.sin(pi*u)
        radius=(v*.517+.008)*(1.-sel*.042)
        radius+=.0047*np.sin(2.*v*pi)*sel
        height=tip-.2117*v**1.73-.0436*v-.0103*np.sin(v*pi)*sel+.0193*sel*v**5
        return np.stack([radius*np.cos(bearing),radius*np.sin(bearing),height],axis=-1)
    for i in range(n):
        uv=texgrid(np.linspace(0.,1.,11),np.linspace(0.,1.,14))
        p=cloth(i,uv[:,:,0],uv[:,:,1])
        uv[:,:,0]+=i
        cols=np.ones((*uv.shape[:-1],4),np.uint8)*255
        cols[:,:,3]=187 if i%2 else 255
        forward=np.cross(np.gradient(p,axis=0),np.gradient(p,axis=1))
        m.grid(canvas,p,cols,uv,unit(forward),flip=True)
        shank=cloth(i,.0,np.linspace(0.,1.,13))
        m.pipe(frame,shank-.004*Z,.00258,dark,n=5)
        m.pipe(frame,shank+.0009*Z,.00182,'8a673d',n=5)
        welt=cloth(i,np.linspace(0.,1.,16),1.)
        m.pipe(frame,welt,.00236,champagne,n=5)
        m.ball(frame,welt[0],(.0052,.0052,.0066),brass,n=7,v=5)
        m.tube(frame,Z*(tip-.246),shank[6]-.004*Z,.00231,steel,n=6)
        m.ball(frame,shank[6]-.004*Z,.0051,brass,n=6,v=4)
    print('Umbrella',m.save())
def fit_views():
    poses=np.loadtxt(data/'Chatr.tsv')
    lines=[]
    for i in [1,2,3,4,5,7,8,10,11]:
        h=poses[i,8]*.01
        for phi in [16.,-59.]:
            lines.append(fmt([i,3.37,1.414,phi,1.132,72,0,.0,.1,1.,0.,.0,.27]))
    for i in [1,4,7,8,9]:
        h=poses[i,8]*.01
        for phi in [12.,54.,135.]:
            lines.append(fmt([i,1.47,h-.071,phi,h-.127,48,0,.0,.1,1.,.0,.0,.76]))
    (data/'Chatr.cameras').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
    poses()
    import Knuckles
    Knuckles.build()
    parasol();fit_views()
