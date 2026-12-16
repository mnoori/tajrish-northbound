"""Fully modeled handheld props following the hand pivot in the shared walk shader."""
from Form import *
from PortraitFit import asrig
from Letters import swatch
def package(m,i,rng):
    # Grab centre is local 0 with the draw strings passing through the palm.
    c=['ad7644','587986','a1683a','b08b57','9d303d','e3c990','255d50','cd9563','f9e4b7','9f2e27','a97644','a59c73'][i]
    w=rng.uniform(.236,.33);d=rng.uniform(.139,.183);h=rng.uniform(.273,.347)
    top=-.119
    # Slightly deformed folds in the kraft paper
    loops=[]
    corners=arr([[1,1],[.2,1.01],[-1,1],[-1,0],[-1,-1],[-.33,-1.01],[1,-1],[1,0],[1,1]])
    for f in [1.,.78,.27,.06,.0]:
        nextrow=np.c_[corners*vec(w,d)*.5*(1.+.128*(1.-f)),np.full(len(corners),top-h*f)]
        nextrow[:,1]+=.011*(1.-f)*np.cos(4.*corners[:,0])
        nextrow[[3,7],0]*=.87+.13*f
        nextrow[:,2]+=.005*(1.-f)*np.sin(4.*corners[:,0]+corners[:,1])
        loops.append(nextrow)
    m.grid('Parcel',loops,tone(c,arr([.69,.83,.963,1.03,.92]))[:,None,:]*np.ones((1,len(corners),1)))
    m.box('Parcel',(0.,0.,top-h+.004),(w,d,.01),tone(c,.6))
    m.box('Parcel',(0.,0.,top-.041),(w*.843,d*.97,.008),tone(c,.4))
    for sign in (-1,1):
        t=np.linspace(pi,0.,16)
        q=np.stack([.057*np.cos(t),sign*(d*.513*(1.-np.sin(t))+.018*np.sin(t)),top-.011+.151*np.sin(t)**.7],axis=1)
        q[:,1]-=np.sin(t)**2*.007
        m.pipe('Parcel',q,.0048,'b79761',n=5)
        for x in [-.057,.057]:m.disc('Parcel',(x,sign*(.57*d),top-.022),.0088,'d5b280',Y*sign,n=8)
    # Folded band wrapping the front and an eight-pointed sun stamp.
    m.box('Parcel',(0.,-.567*d,top-h*.81),(w,.006,.019),'e6be73')
    for j in range(8):
        a=j*tau/8
        angle=degrees(a)
        m.box('Parcel',(.042*cos(a),-.578*d,top-h*.403+.042*sin(a)),(.042,.006,.021),'f4deaa',(0,angle,0))
    m.disc('Parcel',(0,-.593*d,top-h*.403),.0271,'e7ab56',-Y,16)
    if i%3==0:
        for x in [-1.,1.]:
            m.ball('Parcel',(x*.044,.032,top-.021),(.043,.043,.048),'f69c27',n=9,v=5)
            m.ball('Parcel',(x*.064,.028,top+.021),(.026,.014,.008),'4e812b',n=6,v=4)
    if i in [4,5,9,10]:
        for j in range(6):
            a=polar(j*tau/6,.026,top-.06)
            stem=a+polar(j*tau/6,.051, .302+rng.uniform(-.047,.041))
            m.tube('Parcel',a,stem,.0023,'2a5f23',5)
            m.ball('Parcel',stem,(.023,.022,.034),rng.choice(['fa6962','e91c39','fff9e3','fff6da']),n=7,v=5)
def phone(m,i):
    c=['361917','291c1b','372728','21222f','1f2331','879268','2a2934','e4c689','505053','a09471','31323f','637072'][i]
    with m.at((.012,-.033,.013),(3.,-34.,-12.)):
        m.bevel('Handset',O,(.151,.074,.013),.005,c,steps=2)
        m.bevel('Handset',Z*.0064,(.143,.069,.004),.002,'132434')
        for j in range(4):
            m.box('Handset',(-.03+.023*j,.013,.009),(.016,.026,.001),'548289')
        m.bevel('Handset',(.049,.016,-.008),(.036,.034,.006),.0027,'311c17')
        for x in (-.007,.007):
            m.disc('Handset',(.049+x,.016,-.012),.0066,'050914',-Z,n=10)
def task(b,i):
    out=[];rng=seed('supply'+str(i))
    for k in [0,1]:
        j=6*k
        g=b.rig[j+2]+vec(.031,(.031 if not k else -.031),-.106)*(b.hp[2]/1.619)
        m=Mesh('Hand')
        with m.at(g):
            if not k:package(m,i,rng)
            else:phone(m,i)
        for name,v,rig,f in asrig(m,b,head=0.):
            rig[:,0:2]=1.
            rig[:,6:8]=b.rig[j][[0,2]]*100.
            rig[:,8:10]=b.rig[j+1][[0,2]]*100.
            rig[:,10:12]=g[[0,2]]*100.
            # A negative spare foot weight marks the suspended contents.
            if not k:rig[:,4]=-1.
            out.append((name,v,rig,f))
    return out
