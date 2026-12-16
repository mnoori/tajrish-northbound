"""Mature chenar, fruit trees and planted edges. All silhouettes and trunk forks built in 3D."""
from Civil import *
from functools import lru_cache
@lru_cache(maxsize=1)
def leafgrid():
    u,v=np.meshgrid(np.linspace(-.5,.5,4),np.linspace(0.,1.,4))
    # Leave transparent corners intact, crown bends towards the tip.
    return u.ravel()[:,None],v.ravel()[:,None],np.stack([u+.5,1.-v],axis=-1).reshape(-1,2)
def spray(m,p,axis,width,twist,col,rng,fold=.12,mat="Leaves"):
    u,v,uv=leafgrid()
    tip=unit(axis)
    basis=frame(tip)
    dx=basis[:,0]*cos(twist)+basis[:,1]*sin(twist)
    face=unit(np.cross(dx,tip))
    curl=width*fold*(np.square(u)*2.4+v*v*.56+.12*np.sin(11*u))
    pts=p+dx*(width*u)+tip*(v*.67*width)+face*curl
    # Orient leaf clumps for soft, continuous canopy shading.
    normals=unit(face+dx*(-u*1.2)+tip*((v-.5)*.42))
    color=tone(col,.74+.28*v[:,0]+.039*u[:,0])
    if mat!='Leaves':
        color=tone(mix(color,'f6ddc0',.271),.94+.058*v[:,0])
        # Retain the branch tip weight independently of the UV for wind deformation.
        color[:,3]=np.clip(262.*v[:,0]**1.5,0.,255.)
        normals=unit(normals+unit(pts-p)*.53+Z*.392)
    m.raw(mat,pts,faces(4,4),color,normals,uv)
def trunk(m,stem,rad,div,rng,shade=.87,root=False):
    pts=arr(stem)
    rad=arr(rad);LIM=len(pts)
    along=unit(np.gradient(pts,axis=0))
    ref=[frame(along[0])]
    for ax in along[1:]:ref.append(frame(ax,ref[-1][:,0]))
    ang=samples(div)
    around=ring(div)@np.transpose(ref,(0,2,1))
    wob=np.sin(ang*5+rng.random()*tau)*.065+np.cos(ang*9)*.045
    corr=rad[:,None]*(1.+wob[None,:])
    if root:corr[:3]*=1.+arr([.62,.38,.17])[:,None]*((np.sin(ang*6)+1.)*.5)[None,:]
    vertices=pts[:,None,:]+around*corr[:,:,None]
    S=np.r_[0,np.cumsum(dist(np.diff(pts,axis=0)))]
    uv=texgrid(np.linspace(.0,max(.21,rad.mean()*tau)/1.55,div+1)+rng.random(),-S/1.73+rng.random())
    colors=[tone('fcebd5',shade*(.53 if root and i==0 else .76 if root and i<3 else rng.uniform(.92,1.05))) for i in range(LIM)]
    m.grid('PlaneBark' if m.name.startswith('Chenar') else 'Bark',vertices,np.repeat(arr(colors)[:,None,:],div+1,axis=1),uv,around)
def plane(j):
    rng=seed('Platanus orientalis'+str(j));un=rng.uniform
    h=un(4.3,6.3);r=un(.255,.435)
    m=Mesh('Chenar%02d'%j)
    lean=polar(un(0,tau),un(.33,1.31))
    crown=lean+Z*h
    t=arr([-.09,.0,.032,.08,.16,.28,.40,.60,.73,.86,.92,1.,1.15])
    pts=t[:,None]*crown+arr([polar(j+w*.67,un(.05,.15)) for w in range(len(t))])+np.sin(t*pi)[:,None]*polar(j*1.7,.24)
    radii=r*arr([1.42,1.31,1.22,1.1,1.02,.98,.94,.87,.9,1.,1.11,.81,.14])
    trunk(m,pts,radii,18,rng,1.,True)
    for w in range(7):
        theta=w*(tau/7)+un(-.25,.25)
        end=polar(theta,r*un(1.5,2.5),-.072)
        m.tube('Bark',polar(theta,r*.6,.29),end,r*.46,'a59f86',7,r2=r*.17,caps=False)
    for k in range(1):
        z=un(.38,.81);a=un(0,tau)
        c=pts[int(z*8+2)]+polar(a,r*un(.68,.78))
        m.ball('Bark',c,arr([r*.23,r*.20,r*un(.41,.70)]),'d3bfa6',r=degrees(a),n=8,v=5)
    variants=['92bd8b','c5d88a','b3c784','d9cd82','91b58d','a6c677','8fb475','b9ce85']
    color=variants[j%len(variants)]
    light=seed('Sunfall'+str(j));ser=light.uniform
    ny=rng.randint(4,5)
    for k in range(ny):
        t0=un(0,.65)+tau*k/ny+j*.9
        H=un(5.8,9.75);radius=un(2.,5.)
        a=pts[rng.choice([8,9,10,10,11])]
        if k==0:
            a=pts[10];radius=un(.3,1.1);H+=1.65
        end=crown+polar(t0,radius,H)
        ax=unit(end-a)
        t=np.linspace(0,1,10)
        path=a+(end-a)*t[:,None]+np.sin(pi*t)[:,None]*polar(t0+un(-.3,.3),un(.47,.97),un(-.84,.24))
        path[1:]+=arr([polar(t0+i*1.8,un(.06,.25),un(-.12,.12)) for i in range(1,len(t))])
        stemr=r*un(.46,.68)
        trunk(m,path,stemr*arr([1.15,1.03,.9,.78,.69,.61,.51,.41,.24,.056]),11,rng,.91)
        for minor in range(5):
            c0=path[2+minor]
            phi=t0+un(.54,1.54)*(1 if minor%2==0 else -1)
            if k==0:phi=t0+minor*2.1
            b=c0+polar(phi,un(1.6,3.8),un(.76,3.73))
            # Leave head clearance over the carriageway.
            b[2]=max(b[2],5.3)
            side=polar(phi+1.62,1.)
            arc=[c0,lerp(c0,b,.23)+side*un(-.21,.21)+Z*.19,lerp(c0,b,.51)+side*un(-.34,.34),lerp(c0,b,.8)+Z*un(-.47,.15),b]
            trunk(m,arc,arr([.106,.088,.062,.048,.02])*un(.66,1.13),7,rng,.88)
            for tip in range(4):
                start=arc[2+min(tip,2)]
                direction=polar(phi+un(-2.65,2.65),un(.48,1.6),un(-.55,1.82))
                target=start+direction
                mid=lerp(start,target,.54)+Z*.09+side*un(-.20,.2)
                m.tube('Bark',start,mid,.037,'8d8970',5,r2=.021,caps=False)
                m.tube('Bark',mid,target,.024,'88836e',5,r2=.009,caps=False)
                for l in range(3):
                    tdir=unit(direction)+polar(un(0,tau),un(.4,1.26),un(-.77,.75))
                    origin=target if l!=2 else mid
                    toneK=un(.84,1.15)*(.825+min(1.,origin[2]/14)*.22)
                    size=un(2.15,3.62)
                    ends=l==1 and (minor+tip+j)%4!=0
                    spray(m,origin,tdir,size*(.73 if not ends else .812),un(0,tau),tone(color,toneK),rng,ser(.117,.224),'Sycamore' if not ends else 'Tracery')
                    if l==0 and (tip+minor+k+j*2)%3!=0:
                        # Narrow, slightly drooping twigs break up the outline at irregular intervals.
                        droop=unit(.675*unit(direction)+polar(ser(0,tau),.716,ser(-1.21,.051)))
                        point=target+.744*droop
                        m.tube('Bark',target,point,.017,'c4a57e',5,r2=.006,caps=False)
                        spray(m,point,droop,ser(1.42,2.12),ser(.0,tau),tone(color,ser(.86,1.19)),light,.156,'Tracery')
        for l in range(9):
            p=path[7+l%3]
            spray(m,p,polar(l*2.4,un(.5,1.6),un(.15,1.7)),un(2.073,3.353),un(0,tau),tone(color,un(.91,1.12)),rng,.152,'Sycamore')
    return m
def shrub(j):
    rng=seed('boxwood'+str(j))
    un=rng.uniform
    m=Mesh('Shrub%d'%j)
    for i in range(23):
        a=rng.random()*tau;v=un(.1,.79)
        p=polar(a,v*.62,un(-.05,.32))
        shade=rng.choice(['85b877','5b9e6d','8ea56f','9bb974'])
        spray(m,p,polar(a,un(.08,.84),un(.28,1.)),un(.6,1.18),un(-pi,pi),shade,rng)
    if j:
        shade=rng.choice(['fc762a','ff7aa4','ff3d67','e9d05a','f4ea8a','c876f9'])
        for i in range(23):
            t=un(0,tau);v=un(.0,.58)
            p=polar(t,v,un(.53,.86)-v*.20)
            m.tube('Solid',p-Z*.31,p,.006,'4b793d',4,caps=False)
            for k in range(4):
                a=tau*k/4
                m.ball('Silk',p+polar(a,.027),(.035,.021,.019),tone(shade,un(.84,1.16)),r=(degrees(a),25,0),n=5,v=3)
            m.ball('Solid',p+Z*.02,.016,'ffb654',n=5,v=3)
    return m
def cypress(j):
    rng=seed('Shemiran'+str(j))
    m=Mesh('Cypress%d'%j)
    h=9+j*.7
    m.tube('Bark',O,Z*h,.189,'979177',9,r2=.04)
    for k in range(84):
        a=k*2.4;z=h*(.15+.828*k/84)
        r=(1.-(z/h)**2.87)*.91*rng.uniform(.83,1.1)
        p=polar(a,r*.61,z)
        spray(m,p,polar(a,rng.uniform(.14,.8)*r,1.1),rng.uniform(1.1,1.68)*(.55+r),a*.7,tone('527967',rng.uniform(.73,1.21)),rng)
    return m
def litter():
    rng=seed('fallen')
    m=Mesh('SycamoreLitter')
    for i in range(23):
        p=vec(rng.uniform(-1.3,1.3),rng.uniform(-.16,.18),.004+rng.random()*.006)
        with m.at(p,rng.uniform(-180,180),rng.uniform(.025,.086)):
            v=arr([(0,-.64,.04),(-.22,-.22,.02),(-.98,-.13,.09),(-.59,.04,.13),(-.81,.67,.05),(-.23,.37,.035),(0,.92,.11),(.25,.41,0.),(.68,.68,.15),(.45,.03,.07),(.9,-.29,.13),(.11,-.26,.06),(0,.02,.07)])
            f=np.array([(12,(i+1)%12,i) for i in range(12)])
            m.raw('Solid',v,f,rng.choice(['cea049','c2a541','945b28','b77139','b39038','abab4a','6d8342','759745']),Z)
    return m
def roots():
    m=Mesh('TreeBase')
    m.box('Soil',vec(0,0,.008),(1.48,.759,.036),'bdaa90')
    for side in (-1,1):m.box('Cement',(.76*side,0,.04),(.06,.78,.09),'aaa89c')
    m.rect('Shadow',(0,0,.034),1.61,.88,'180a00da',right=X,up=Y)
    return m
def build():
    from Crossroads import clear
    scene=Layout('Garden');rng=seed('PlanePlacement');un=rng.uniform
    for i in range(8):
        scene.tris+=plane(i).save()
    for i in range(3):scene.tris+=shrub(i).save()+cypress(i).save()
    scene.tris+=litter().save()+roots().save()
    positions=[17.3,33.6,45.8,61.3,69.6,86.4,105.,119.,135.3,144.2,154.8,181.4]
    x=185.
    while x<L:
        if gap(x)>1.57 and not (Bstart-3<x<Bstart+56 or Bstart+76<x<Bstart+101 or L-26<x<L):
            positions.append(x)
        x+=un(8.9,16.5)
    for i,s in enumerate(positions):
        if not clear(s,1.5) or s<25:continue
        size=un(.82,1.26)
        if on_curve(s):size*=.87
        p=walk(s,5.421)
        scene.place('Chenar%02d'%rng.randrange(8),p,r=un(-180,180),s=(size,size,size*un(.90,1.11)),maxD=264.)
        scene.place('TreeBase',p,angle(s,5.42),maxD=78.)
        scene.block(p,(.39*size,.39*size),az(s))
        if rng.random()<.62:scene.place('SycamoreLitter',pos(s,4.561,.009),angle(s,4.56),maxD=50.,flags=1)
        for _ in range(2):
            k=s+un(-2.3,2.3)
            scene.place('SycamoreLitter',walk(k,un(7.1,8.77),.021),angle(k),s=un(.4,1.12),maxD=35.,flags=1)
    # Fruit trees over private courtyards, lower density along the shop fronts.
    for s in np.arange(32,L-34,12):
        if rng.random()<.43 or in_square(s) or s>1021.:continue
        x=s+un(-3.,3.);d=un(15.,22.)
        scale=un(.85,1.25)
        scene.place('Chenar%02d'%rng.randrange(8),walk(x,d),un(0,360),scale,maxD=171.)
    for s in np.arange(30.,L-32.,1.68):
        if in_square(s) or on_curve(s) or not (103<s<169 or 253<s<335 or 665<s<755 or 893<s<965):continue
        if gap(s)<.81:continue
        p=pos(s,-inner(s)-.54,.12,True)
        size=un(.47,.88)
        scene.place('Shrub%d'%rng.choice([0,0,0,1,2]),p,un(-14,14),s=(size,size*.8,un(.45,.69)),maxD=75.)
    for a,b in [(Ustart-31,Uend+30),(302.,330.),(714.,781.),(1218,1236)]:
        for s in np.arange(a,b,4.5):
            if gap(s)<.98 or not clear(s,1.8,10.8) or 499.<s<517.5 or 529.85<s<539.6:continue
            p=walk(s,10.74)
            scene.place('Cypress%d'%rng.randrange(3),p,un(0,360),un(.72,1.1),maxD=167.)
            scene.block(p,(.3,.3),az(s))
    scene.save()
if __name__=='__main__':build()
