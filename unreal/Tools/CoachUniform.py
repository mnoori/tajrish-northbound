"""A uniform for the Aftab driver and arm alignment for a 428 mm steering rim."""
from Cast import *
from PortraitFit import asrig
pivot=vec(.476,0,.154)
axis=unit(vec(-.608,0,.794))
tangent=np.cross(Y,axis)
navy='1c3444';aqua='237985';straw='eab052'
def wheel_hands(b):
    top=b.rest(b.p,BW)[F[:,:,0],2].max()
    scale=b.h*.473/(top-b.pivots[3,2])
    origin=b.pivots[3]*vec(1.,0.,1.)
    for side,d in enumerate([-1.,1.]):
        letter='R' if side else 'L'
        i=6*side
        s0,s1,s2=[b.transforms[i+ix][0] for ix in range(3)]
        goal=pivot+Y*(d*.247)+axis*.084-tangent*.012
        wrist=origin+goal/scale
        diff=wrist-s0;along=unit(diff)
        a=dist(s1-s0);u=dist(s2-s1)
        l=dist(diff)
        assert abs(a-u)<l<a+u
        r=(a*a+l*l-u*u)/(2.*l)
        pole=unit(vec(-.08,d*.18,-1.))
        elbow=s0+along*r+unit(pole-along*(pole@along))*sqrt(max(1.e-8,a*a-r*r))
        def joint(name):return b.p[joints[name+'.'+letter+'____head']].mean(0)
        down=unit(joint('finger3-1')-joint('metacarpal2'))
        cross=unit(joint('finger2-1')-joint('finger5-1'))
        inside=unit(np.cross(cross,down))*(-d)
        cross=unit(np.cross(down,inside))*(-d)
        # The MCPs are on the far side of the rim. Thumbs face forward.
        normal=unit(-axis-Y*d*.073)
        across=tangent
        palmar=unit(np.cross(across,normal))*(-d)
        hand=np.stack([normal,across,palmar]).T@np.stack([down,cross,inside])
        b.transforms[i:i+3]=[(s0,axisrot2(s1-s0,elbow-s0),s0),(s1,axisrot2(s2-s1,wrist-elbow),elbow),(s2,hand,wrist)]
        b.pivots[i+1]=elbow
        b.pivots[i+2]=wrist
        print('Driver wrist / elbow',(wrist*scale-origin*scale).round(3),((elbow-origin)*scale).round(3),flush=True)
def headwear(b):
    # Six-panel peaked cap, contrast edge tape, raised shield, eyelets and a stitched brim.
    m=Mesh('Cap');h=b.hp
    origin=h+vec(.001,0.,.082)
    def cap(a,t,off=0.):
        c,s=np.cos(a),np.sin(a)
        w=(1.+.019*np.cos(a*6.))*np.cos(t*1.570796)
        return origin+np.stack([.006+(.128*w+off)*c-.011*t,(.095*w+off)*s,.096*np.sin(t*pi*.5)+(.018-.015*c)*(t-1.)],axis=-1)
    angles=np.linspace(0.,tau,91)
    for j in range(6):
        a=angles[15*j:15*j+16]
        m.grid('Woven',[cap(a,z) for z in np.linspace(.0,1.,14)],navy)
        m.pipe('Tailor',cap(a[0],np.linspace(.0,.986,24),.00043),.00081,'426278',n=5)
        center=cap(a[8],.421,.00077)
        norm=unit(center-origin)
        m.hoop('Tailor',center,.0034,.00084,'547786',axis=norm,n=10,sides=5)
        m.disc('Woven',center,.0029,'0e1821',norm,10)
    m.ball('Woven',origin+vec(-.005,0.,.096),(.008,.008,.004),navy,n=9)
    for t,dy,col in [(0.,.0024,aqua),(.034,.00073,'1b1f27'),(.054,.00056,'305964')]:
        m.pipe('Tailor',cap(angles,t,.00061),dy,col,n=6)
    u=np.linspace(-1.,1.,45)
    def brim(t):
        edge=.022+.088*np.cos(u*pi*.5)+.069*np.sqrt(np.clip(1.-u*u,0.,1.))
        x0=.025+.058*np.cos(u*pi*.5)
        y=u*(.092+.018*t)
        return origin+np.stack([x0*(1.-t)+edge*t,y,-.006-.0011*t-.016*u*u-.004*t*t*(1-u*u)],axis=1)
    m.grid('Woven',[brim(t) for t in np.linspace(.0,1.,10)],navy)
    m.pipe('Woven',brim(1.),.00247,navy,n=7)
    for t in (.832,.911):m.pipe('Tailor',brim(t)+Z*.00043,.00047,aqua,n=4)
    reg=origin+vec(.141,0.,.029)
    m.disc('Earring',reg,.0184,straw,X,24)
    m.disc('Enamel',reg+.00074*X,.015,aqua,X,20)
    from Signsmith import script
    script(m,'۷',reg+X*.0012,.02,.018,'faedd3',-Y,Z,'Pearl',style='Vazirmatn',weight=863,detail=3)
    return asrig(m,b)
def uniform(b,wardrobe):
    from TajCloth import closures,surface
    placket=closures(b,0,wardrobe,True)
    scan=surface(wardrobe[0])
    badge=Mesh('Livery')
    # A woven chest patch, tiny divided piping, pocket and enamel clasp.
    h=b.hp[2]
    for sign in [-1.,1.]:
        y=.091*sign
        a=scan(y,arr([h-.297]))[0]
        for z in [.0,-.008]:
            axis=np.linspace(y-.045,y+.045,19)
            path=scan(axis,np.full_like(axis,a[2]+z))
            badge.pipe('Woven',path+X*.002,.0023,navy,n=4)
        if sign>0:
            p=a+vec(.0045,.0,.033)
            badge.bevel('Woven',p,(.007,.071,.034),.003,navy)
            badge.box('Earring',p+vec(.004,0.,-.006),(.001,.052,.002),straw)
            for j in range(3):badge.box('Pearl',p+vec(.0044,.02-j*.021,.004),(.001,.014,.003),straw)
        else:
            p=a+vec(.004,.0,.033)
            badge.disc('Woven',p,.022,aqua,X,n=16)
            badge.hoop('Tailor',p,.0191,.0012,straw,axis=X,n=18,sides=4)
            badge.disc('Pearl',p+X*.00142,.0077,straw,X,n=12)
    for i,(name,v,r,f) in enumerate(wardrobe):
        if name in ('male_casualsuit03','Adultmale'):
            coat=name.startswith('male')
            new='PilotCloth' if coat else 'PilotSkin'
            if coat:
                blue=v['c'][:,3]>58
                v['c'][blue]=tint('86a8b90c');v['c'][~blue]=tint('2334480a')
            # Store actual three-dimensional shoulder, elbow and wrist pins.
            side=np.where(v['p'][:,1]>0.,6,0)
            r[:,2:5]=b.rig[side]*100.
            r[:,5:8]=b.rig[side+1]*100.
            r[:,8:11]=b.rig[side+2]*100.
            r[:,11]=smooth((v['p'][:,0]-.344)/.058)
            wardrobe[i]=(new,v,r,f)
    return placket+asrig(badge,b,head=0.)+headwear(b)
def riders(b,wardrobe,i):
    from TajCloth import closures
    if i==0:return uniform(b,wardrobe)
    # Settle the hands onto the knees, keep existing sleeve and wrist seams
    # coincident. No walk sway should be applied to seated limbs.
    for name,v,r,f in wardrobe:
        if not name.startswith(('male','female','Adult','Young')):continue
        p=v['p'];ix=np.sign(p[:,1])
        r1=r[:,1];r0=r[:,0]
        p[:,1]-=ix*r1*(.074+.035*smooth((p[:,0]-.035)/.17))
        p[:,0]+=.027*r1
        p[:,2]+=(-.029 if i in (1,7) else -.018)*r1
        r[:,:4]=.0
        v['n']=normals3(p,f.reshape(-1,3))
    return closures(b,i,wardrobe,True)
