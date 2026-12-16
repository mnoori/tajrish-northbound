"""Street-scale stock, built around the working area and actual hinge side.
All sold objects and all designs are original to the city. The store interiors
are set dressing. Only the locations identified by gameplay are enterable.
"""
from Form import *
from StreetLettering import ticket,lozenge,notes
from Letters import window
S='Cabinet'; B='Ledger'; H='RangeLight'; L='Light'; G='ShopGlass'
brass='c79b5a'; black='232322'; rust='8d4527'; ivory='e5d9bb'; chrome='c4c4b8'
spines=['d6b986','eee0c2','622520','883124','78431d','4d4b47','203f46','3c4739','c88325','2e283e','61422c','d66936','62453f']
textile=['eedcc4','35616a','22393a','626464','f7dfdb','e6b676','883e2b','802b38','314046','c49a7b','e3c5a4','9f6645','627679']
def rough(color,r=.619):
    return tone(color,1.,round(255*r))
def head(m,j,start,end,near):
    # Backed paper card in a clip-on acrylic pocket inside the shop window.
    # First glass sits at .017 m. No stem or base can float above stock.
    c=vec(start+.31,.031,end+.241)
    m.box(B,c,(.502,.012,.137),brass)
    m.rect(H,c-Y*.0066,.488,.122,opacity(W,.065),ticket(j),right=-X)
    if near:
        for side in (-1,1):
            q=c+X*side*.224+Z*.063
            m.box(B,q,(.016,.017,.015),chrome)
            m.disc(S,q-Y*.009,.012,tone('dfd7bf',.89),-Y,10)
def pool(m,w,h,mat,c,z=.261,y=.617):
    m.box(mat,(0,y,(z+h)*.5),(w,.638,h-z),c)
    m.box(B,(0,y,h-.067),(w+.016,.663,.027),brass)
    m.box(S,(0,y,h-.009),(w+.033,.682,.018),ivory)
def bottle(m,p,h,r,color,near,glass=False):
    cap='b2382c' if color in ['c9ac35','a11f1e'] else 'eee5cf'
    if near:
        m.lathe(S,p,[(0.,.87*r),(.039*h,r),(.73*h,r),(.87*h,.512*r),(.901*h,.466*r),(.944*h,.466*r)],rough(color,.224),n=11)
        m.tube(B,p+Z*h*.944,p+Z*h,r*.532,cap,11)
        if glass:
            m.tube(S,p+Z*h*.313,p+Z*h*.592,r*1.01,rough('f7dda1',.483),11,caps=False)
    else:
        m.tube(S,p,p+Z*h,r,rough(color,.448),5,r*.72)
def basket(m,p,w,h,f,k,rng,near):
    depth=.369 if f else .243
    base=p+Z*h
    m.box(S,p+Z*h*.414,(w,depth,h*.808),'835435' if f else 'ac764c')
    rim=ivory if f else 'c39a5f'
    for s in (-1,1):
        m.box(S,base+vec(s*(.5*w-.009),0,-.03),(.018,depth,.081),rim)
        m.box(S,base+vec(0.,s*(.5*depth-.009),-.033),(w,.015,.077),rim)
        if near:m.box(B,base+vec(s*(.5*w-.016),-.5*depth-.002,-.052),(.03,.014,.083),'937742')
    tc=(k%4*.25+.009,(k//4)*.25+.009,.232,.232)
    m.rect('Harvest',base-Z*.008,w-.021,depth-.019,'f7e9d8',tc,right=X,up=Y)
    if not near:return
    if f:
        t=['f08a16','b6211a','e1c453','9a1623','75a83a','bd9256','a70f26','edbd21'][k]
        n=max(3,int((w-.022)/.092));step=(w-.025)/n
        for row in range(3):
            for i in range(n):
                x=step*(i-(n-1)/2.)+rng.uniform(-.004,.004)
                center=base+vec(x,(row-1)*.109+rng.uniform(-.005,.005),rng.uniform(.014,.039))
                r=min(step*.47,.049)*rng.uniform(.9,1.024)
                m.ball(S,center,(r,r,r*rng.uniform(.89,1.08)),rough(tone(t,rng.uniform(.795,1.127)),.341),n=12 if not row else 9,v=8 if not row else 6,e=.942)
                if rng.random()>.59:
                    m.tube(S,center+Z*r*.883,center+Z*r*1.24+X*.004,.0021,'594326',5)
        for i in range(n-1):
            m.ball(S,base+vec(step*(i+.5-(n-1)/2),rng.choice([-.051,.053]),.089),vec(.048,.048,.044),rough(tone(t,rng.uniform(.986,1.148)),.378),n=14,v=8,e=.961)
    else:
        for i in range(42):
            x=rng.uniform(-.5*w+.023,.5*w-.023)
            y=rng.uniform(-.094,.094)
            c=['b39362','43190c','9e2921','bc711d','974057','cd8622','556a37','a33117'][k%8]
            m.ball(S,base+vec(x,y,rng.uniform(.0,.018)),(.013,.018,.011),tone(c,rng.uniform(.76,1.32)),rng.uniform(-80.,80.),n=5,v=3)
def food(m,j,w,rng,near,fruit,fixed):
    z=1.024 if fixed else .828
    pool(m,w,z,S,'723923' if not fruit else '84572f')
    count=max(3,int(w/(.666 if fruit else .497)))
    size=(w-.071)/count
    ks=[0,2,6,3,1,7,4,0] if fruit else [8,9,10,11,12,15,8,9]
    for row in range(2):
        for i in range(count):
            x=(i-.5*(count-1))*size
            y=.349+row*.389
            h=.197 if not row else .456
            if fixed:h+=.112
            k=ks[(i+row+2*j)%len(ks)]
            if j==12:k=3 if (i+row)%4!=0 else 1
            if j==21:k=[10,11,13,14,12][(row*2+i)%5]
            basket(m,vec(x,y,z),size-.019,h,fruit,k,rng,near)
    # Fridge shelves and five-colour bands of capped bottles.
    if fruit:
        a=w*.23;span=w*.411
        for i in range(2):
            z=1.792+i*.336
            m.box(B,(a,.76,z),(span,.313,.036),black)
            if near:m.box(L,(a,.647,z-.031),(span-.071,.016,.017),'fff1b387')
            for n in range(int(span/.094)):
                bottle(m,vec(a-.5*span+.059+n*.094,.68,z+.02),.268,.043,
                       ['f4b825','bf5823','a11f1e','e8b532','be7519'][(n//4+i+j)%5],near,True)
        for s in (-1.,1.):m.box(B,(a+s*(span*.5-.012),.82,2.216),(.024,.036,1.411),chrome)
    else:
        for i in range(8):
            x=(i-3.5)*w*.105
            h=.287+.03*sin(i+j)
            m.tube(B,(x,.761,1.31),(x,.761,1.31+h),.119,'bf7943',12 if near else 6)
            m.tube(B,(x,.761,1.31+h),(x,.761,1.359+h),.13,brass,12 if near else 6)
            if near:m.ball(B,(x,.761,1.371+h),(.024,.024,.021),brass,n=8,v=4)
    head(m,j,-.48*w,1.366 if fixed else 1.031,near)
def hardback(m,p,dx,dz,hue,near):
    m.box(S,p+Z*dz*.5,(dx,.172,dz),hue)
    if near and dx>.029:
        c=tone(hue,1.23)
        for k in [.17,.821]:
            m.box(S,p+vec(0,-.088,k*dz),(dx*.811,.003,.005),ivory if k>.4 else c)
def books(m,j,w,rng,near,pens=False):
    m.box(S,(0,.605,.508),(w,.589,.487),'714628')
    shelf=w*.61
    x0=w*.19
    for n in range(3):
        z=.756+n*.356
        m.box(S,(x0,.552,z),(shelf,.514,.047),'a8744f')
        for k in range(3):
            m.box(B,(x0+(k-1)*(shelf*.5-.046),.759,z+.184),(.032,.049,.344),brass)
        m.box(L,(x0,.351,z-.031),(shelf-.045,.017,.019),'ffdc99a4')
        span=shelf-.12
        pos=-.5*span
        while pos<span/2.-.068:
            thick=rng.uniform(.037,.091)
            color=rng.choice(spines if not pens else ['49398b','568397','8a2336','e7aa31','294865','e5e6e5'])
            hardback(m,vec(x0+pos+thick*.5,.447+rng.uniform(-.011,.047),z+.024),thick-.002,rng.uniform(.174,.307),color,near)
            pos+=thick
    if near:
        for n in range(3):
            p=vec(x0+(n-1)*shelf*.311,.264,.776)
            for k in range(n+1):
                m.box(S,p+Z*(.02+k*.039),(.244,.19,.037),rng.choice(spines),rng.uniform(-5.,5.))
    for i in range(2):
        x=(i-1.)*.47-.217*w
        p=vec(x,.582,.77)
        for n in range([8,5][i]):
            m.box(S,p+Z*(.023+n*.054),(.398,.321,.052),rng.choice(spines),rng.uniform(-5.5,5.5))
        if not pens:
            dz=[1.447,1.294][i];pos=vec(x,.263,dz)
            m.box(B,pos,(.49,.038,.504),brass)
            m.rect('ArtPrint',pos-Y*.021,.46,.477,W,window((j+i)%4),right=-X)
        else:
            dz=.77+.054*[8,5][i]
            m.tube(S,(x,.542,dz),(x,.542,dz+.188),.103,ivory,12)
            for n in range(15 if near else 7):
                p=vec(x+rng.uniform(-.059,.059),.539+rng.uniform(-.048,.047),dz+.127)
                m.tube(S,p,p+vec(rng.uniform(-.072,.061),rng.uniform(-.05,.051),rng.uniform(.117,.208)),.009,rng.choice(spines),5)
    head(m,j,-.471*w,.772,near)
def tee(m,p,hue,rng,near):
    # A single knit contour on either face. The inset sleeves are stitched
    # to the same vertices as the shoulder and close exactly at the armpit.
    r=rng.uniform(.918,1.025); length=rng.uniform(.572,.717)
    with m.at(p,rng.uniform(-13.,13.),s=(r,r,1.)):
        if near:
            hook=[vec(.023*cos(a),0.,.023*sin(a)) for a in np.linspace(0.,1.5*pi,13)]
            m.pipe(B,hook+[vec(0,0,-.101)],.003,chrome,5)
        else:m.tube(B,(0,0,-.118),(0,0,.013),.0052,chrome,6)
        m.pipe(S,[vec(-.206,0,-.158),vec(.0,.0,-.087),vec(.206,0,-.159)],.011,rust,7)
        t=np.linspace(.0,1.,21 if near else 7)
        u,v=np.meshgrid(np.linspace(-1.,1.,33 if near else 11),t)
        insert=7 if near else 2
        ax=abs(u)
        c=np.cos(5*pi*u+v*1.35)+.42*np.sin(u*22.2+1.3*v)
        x=u*(.211+.047*v-.02*np.sin(v*pi))
        for side in [-1,1]:
            neck=np.sqrt(np.maximum(0.,1.-(u/.367)**2))
            bulk=np.sqrt(np.maximum(.0,1.-ax**6))
            upper=smooth(v*6.)
            depth=(.042+.018*v)*(upper+(1.-upper)*neck)
            ripple=.012*c*(.62+.38*v)
            y=side*bulk*depth+ripple*(.49+.51*upper)
            top=-.088-.08*np.maximum(.0,(ax-.367)/.633)-( .074 if side<0 else .012 )*neck
            z=top*(1-v)+(-.092-length+.011*np.cos(u*7.1))*v
            cloth=np.stack([x,y,z],axis=-1)
            m.grid(S,cloth,tone(hue,.923-.046*c-.082*ax**5,214),flip=side<0)
            for edge in [-1,1]:
                base=cloth[:insert+1,0 if edge<0 else -1]
                cuff=np.linspace(0,1,insert+1)
                wave=np.sin(pi*cuff)
                span=np.stack([edge*(.338-.108*cuff),side*wave*.042+.008*np.sin(cuff*9.),-.315-.071*cuff],axis=-1)
                u2=np.linspace(0,1,8 if near else 4)[None,:,None]
                sleeve=lerp(base[:,None,:],span[:,None,:],u2)
                sleeve[:,:,0]+=edge*.019*np.sin(pi*u2[0,:,0])
                sleeve[:,:,1]+=(.005*side*wave[:,None]+.004)*np.sin(pi*u2[0,:,0])
                m.grid(S,sleeve,rough(hue,.827),flip=side*edge<0)
                if near:
                    m.pipe(S,sleeve[:,-1],.0043,tone(hue,.817),5)
                    m.pipe(S,base,.003,tone(hue,.75),5)
            if near:
                neck=cloth[0,10:23].copy()
                m.pipe(S,neck,.009,tone(hue,.831),7)
                m.pipe(S,cloth[-1],.0045,tone(hue,.87),4)
        if near:
            m.pipe(B,[vec(.063,-.032,-.119),vec(.085,-.077,-.209)],.0018,ivory,4)
            m.box(S,(.088,-.079,-.236),(.049,.003,.081),ivory,(-3.,7.,.0))
            for z in [-.251,-.236,-.231]:
                m.box(S,(.088,-.081,z),(.033,.001,.0026),rust,(-3.,7.,.0))
def fabrics(m,j,w,rng,near,kind):
    pool(m,w,.646,S,'704a30' if kind==3 else '3b2923')
    if kind==3:
        m.tube(B,(-.449*w,.561,2.322),(.449*w,.561,2.322),.019,brass,10)
        for side in [-1.,1.]:m.tube(B,(side*.439*w,.561,2.304),(side*.439*w,.561,2.924),.009,brass,6)
        count=max(2,int(w/.708))
        for i in range(count):tee(m,vec((i-(count-1)/2.)*.988*w/count,.56,2.319),rng.choice(textile),rng,near)
    if kind==12:
        # Rolls of fabric are kept at the business end of the counter.
        for i in range(7):
            a=vec(.442*w-i*.162,.547,.654)
            b=a+vec(-.063,.12,rng.uniform(1.184,1.564))
            color=rng.choice(textile)
            m.tube(S,a,b,.079,rough(color,.912),12 if near else 7)
            m.tube(S,b-Z*.109,b-Z*.084,.081,tone(color,1.32),10)
            if near:
                m.tube(B,b,b+Z*.01,.023,rust,8)
                m.tube(S,a+Z*.29,a+Z*.303,.082,ivory,10)
    if kind==13:
        for z in [1.23,1.799]:
            m.box(S,(0,.562,z),(w,.455,.041),rust)
            for s in [-1.,1.]:m.box(B,(s*(w*.5-.026),.566,z-.279),(.031,.268,.566),brass)
            m.box(L,(.0,.361,z-.039),(w-.18,.02,.025),'ffdc9c91')
        for level in range(3):
            for j0,x in enumerate(np.linspace(-.433*w,.433*w,5)):
                t=vec(x,.526,.674+.572*level)
                color=['7b441f','47241a','3e251a','b06b2f','3a3935'][(j+level+j0)%5]
                if level==1:
                    m.ball(S,t+Z*.063,(.19,.064,.071),rough(color,.348),n=11,v=6,e=.714)
                    m.ball(S,t+vec(.106,0,.104),(.086,.066,.097),rough(color,.291),n=10,v=4,e=.682)
                    m.box(S,t+Z*.013,(.353,.122,.026),black)
                else:
                    m.lathe(S,t,[(0,.174,.059),(.055,.217,.082),(.199,.206,.081),(.26,.177,.059),(.28,.005,.006)],rough(color,.291),12 if near else 6,e=.652)
                    m.pipe(B,[t+vec(cos(a)*.098,-.007,.241+sin(a)*.148) for a in np.linspace(0.,pi,12)],.013,tone(color,.85),6)
                    m.box(B,t+vec(.0,-.087,.174),(.047,.012,.036),brass)
        return
    mins,maxs=-.438*w,(.433*w if kind==3 else .408*w-1.381)
    for x in np.linspace(mins+.122,maxs,max(2,int((maxs-mins)/.479))):
        z=.651
        for i in range(rng.randint(4,9)):
            h=rng.uniform(.044,.074)
            color=rng.choice(textile)
            if near:
                m.bevel(S,(x,.519,z+h*.5),(.419,.338,h),.019,rough(color,.84),rng.uniform(-5.,5.))
                m.box(S,(x,.344,z+h*.542),(.288,.012,.01),tone(color,.834))
            else:m.box(S,(x,.519,z+h*.5),(.419,.338,h),rough(color,.84))
            z+=h
    head(m,j,-.456*w,.655,near)
def music(m,j,w,rng,near,vinyl):
    pool(m,w,.846,S,'724626' if not vinyl else '392727')
    if vinyl:
        for s in [-1.,1.]:
            x=s*w*.371
            m.box(S,(x,.524,1.202),(.429,.511,.711),'352421')
            m.box(S,(x,.259,1.191),(.381,.033,.647),black)
            for z,r in [(1.073,.151),(1.398,.081)]:
                p=vec(x,.234,z)
                m.tube(B,p,p-Y*.031,r,'4c443d',20)
                m.tube(S,p-Y*.032,p-Y*.053,r*.804,'17171b',20,r*.653)
                m.ball(B,p-Y*.054,(r*.329,.022,r*.329),'665348',n=10,v=6)
        m.box(S,(0,.587,.961),(w*.501,.478,.224),'44302a')
        m.box(B,(0,.323,1.013),(w*.418,.107,.131),'b1a08e')
        p=vec(-.115,.57,1.076)
        m.tube(B,p,p+Z*.037,.189,chrome,28)
        m.tube(S,p+Z*.037,p+Z*.046,.171,black,28)
        m.disc(S,p+Z*.047,.052,'cc4834',Z,20)
        m.tube(B,(.174,.699,1.091),(.054,.509,1.159),.008,brass,6)
        if near:
            for i in range(9):
                p=vec((i-4)*.097,.26,1.011)
                m.tube(B,p,p-Y*.027,.019 if i!=8 else .048,chrome,10)
        for i in range(5):
            x=(i-2)*.493
            m.box(B,(x,.52,2.143),(.03,.27,.412),black)
            m.box(S,(x,.318,2.141),(.418,.149,.418),'221c17')
            m.rect('ArtPrint',(x,.236,2.141),.401,.401,W,window(i%4),right=-X)
        m.box(B,(0.,.751,2.14),(2.23,.251,.062),brass)
    else:
        # Persian setar, small- and large-bowled, and a pair of frame drums.
        for n in range(4):
            pos=vec((n-1.5)*w*.211,.477,.883)
            with m.at(pos,r=(0.,[-6.,9.,-8.,7.][n],-4.)):
                m.box(B,(0,.071,.162),(.049,.044,.389),black)
                shade=['9f612c','984621','b5763a','975b2c'][n]
                # Ring sections form the thin top and curved ribbed bowl.
                m.lathe(S,O,[(.0,.035,.018),(.042,.129,.034),(.155,.156,.06),(.257,.133,.048),(.383,.036,.022),(.397,.031,.016)],rough(shade,.289),n=20 if near else 10)
                m.box(S,(0.,0.,.644),(.054,.038,.653),'633622')
                m.box(S,(0.,-.021,.655),(.045,.011,.626),'45271b')
                m.box(S,(0.,-.055,.116),(.094,.019,.018),black)
                m.box(S,(.0,.0,1.007),(.073,.053,.139),rust,(0.,2.,4.))
                for k in [-1.,1.]:
                    for a in (.968,1.037):m.tube(B,(0,0,a),(k*.062,0,a),.012,'8d6a41',6)
                if near:
                    for k in range(13):
                        z=.392+.041*k
                        m.tube(B,(-.023,-.028,z),(.023,-.028,z),.0019,'c5b995',4)
                    for k in range(4):
                        x=(k-1.5)*.0071
                        m.tube(B,(x,-.071,.116),(x,-.03,.938),.00146,'d8c7a0',4)
                    for k in range(6):
                        m.disc(S,(.019*cos(k*1.047),-.059,.192+.019*sin(k*1.047)),.003,black,-Y,7)
        for a in [-1.,1.]:
            p=vec(a*.427*w,.264,1.042)
            m.tube(S,p,p+Y*.123,.189,ivory,23)
            m.hoop(B,p,.184,.009,brass,Y,23,5)
    head(m,j,-.177*w,.851,near)
def coffee(m,j,w,rng,near,category):
    pool(m,w,1.109,S,'63311e' if category!=7 else '432a2b')
    for x in np.linspace(-.5*w+.03,.5*w-.03,17):
        m.box(B,(x,.294,.68),(.015,.026,.781),brass if j==8 else rust)
    if category==8: # domed kettle, tap and burner
        for i in range(3):
            hue=[brass,chrome,'b97946'][i]
            with m.at(vec((i-1)*w*.236,.477,1.113)):
                m.lathe(B,O,[(.0,.167),(.054,.176),(.08,.105),(.207,.093),(.228,.145),(.29,.19),(.468,.216),(.565,.213),(.639,.162),(.672,.228),(.695,.196),(.711,.079),(.762,.082)],hue,24 if near else 12)
                m.lathe(S,(0.,.0,.763),[(0.,.087),(.114,.111),(.16,.079),(.174,.092),(.19,.041),(.214,.019)],rough(ivory,.182),14)
                m.pipe(B,[vec(0,-.141,.327),vec(0,-.29,.327),vec(0,-.29,.26)],.018,brass,7)
                for side in (-1,1):
                    m.pipe(B,[vec(.163*side,0,.42),vec(.281*side,0,.42),vec(.278*side,0,.612),vec(.143*side,0,.624)],.016,hue,6)
    elif category==6:
        for i,x in enumerate(np.linspace(-.376*w,.376*w,5)):
            p=vec(x,.622,1.113)
            m.lathe(B,p,[(0.,.144),(.02,.144),(.032,.071),(.221,.031),(.374,.191),(.411,.193)],brass,14)
            m.tube(S,p+Z*.41,p+Z*.781,.191,['412719','784c27','261915'][i%3],16)
            m.tube(B,p+Z*.776,p+Z*.83,.198,brass,16,.078)
            m.tube(B,p+Z*.198,p+Z*.198-Y*.192,.023,chrome,8)
            for dz in (.434,.742):m.hoop(B,p+Z*dz,.191,.009,chrome,Z,16,6)
    else:
        x=-.146*w
        m.box(S,(x,.569,1.356),(1.27,.579,.489),'2a2d31')
        m.box(B,(x,.271,1.523),(1.267,.117,.162),brass)
        m.box(B,(x,.242,1.156),(1.202,.204,.076),chrome)
        for n in range(3):
            p=vec(x+.351*(n-1),.214,1.461)
            m.tube(B,p,p-Z*.071,.081,chrome,11)
            m.tube(S,p-Z*.061,p+vec(.121,-.145,-.051),.017,black,6)
            m.box(L,p+Z*.054-Y*.006,(.082,.012,.029),'a7e2d5a2')
        m.box(B,(x,.588,1.618),(1.311,.596,.051),'b88e4f')
        for n in range(8):
            p=vec(x+(n-3.5)*.142,.433,1.645)
            m.tube(S,p,p+Z*.084,.053,rough(ivory,.23),10,.041)
    for s in [-1.,1.]:
        x=w*.286*s
        p=vec(x,.482,2.319)
        m.tube(B,p+Z*.597,p,.008,black,6)
        m.lathe(B,p,[(0.,.192),(.071,.184),(.104,.137),(.161,.049),(.228,.027)],'#243830' if category==8 else brass,18)
        m.disc(L,p,.164,'ffdfa4',-Z,16)
        m.ball(L,p,(.058,.052,.067),'ffedca',n=10,v=5)
    if near:
        for n in range(7):
            p=vec(.304*w+(n-3.)*.106,.344,1.114)
            m.tube(S,p,p+Z*.126,.045,rough('d99847' if category==8 else ivory,.216),10,.038)
    head(m,j,.127*w,1.114,near)
def pastry(m,j,w,rng,near):
    pool(m,w,.806,S,'4f2126')
    # Narrow uprights and projecting clear case over the tall stacks.
    for i,z in enumerate([.813,1.107,1.419,1.707]):
        m.box(B,(0.,.438,z),(w-.016,.526,.025),brass)
        m.box(L,(0.,.184,z+.017),(w-.042,.021,.009),'ffd8a9a9')
        if i==3:break
        n=max(5,int(w/.389))
        for k in range(n):
            x=(k+.5-.5*n)*(w-.123)/n
            if j==17 or j==29:
                for h in range(2 if k%3!=2 else 3):
                    p=vec(x,.434,z+.054+h*.089)
                    m.box(S,p,(.326,.316,.078),['8e2730','f0cfb1','226165','d0b089'][(i+k)%4])
                    if near:m.box(B,p,(.017,.32,.081),brass)
            else:
                p=vec(x,.413,z+.018);r=.141
                m.tube(S,p,p+Z*.143,r,rough(['743520','e6b366','eac99e','db9233','b95745'][(k+2*i)%5],.439),13 if near else 7)
                m.tube(S,p+Z*.139,p+Z*.159,.145,rough('fcddad',.517),15 if near else 7)
                if near:
                    for q in range(8):
                        angle=q*tau/8.
                        m.ball(S,p+polar(angle,.098,.167),(.022,.021,.021),rough('ad2426' if k%2 else 'ffeed5',.396),n=6,v=3)
    m.rect(G,(0.,.187,1.267),w-.046,.849,'ffffff24',right=-X)
    for x in [-w*.499,-.08,w*.499]:m.box(B,(x,.163,1.265),(.024,.025,.929),brass)
    for n,x in enumerate([-.33*w,.224*w,.36*w]):
        top=1.734
        for k in range([7,5,4][n]):
            if near:
                m.tube(S,(x,.419,top),(x,.419,top+.041),.149,rough(tone('d7903b',rng.uniform(.83,1.14)),.37),12,.141)
                m.hoop(S,(x,.419,top+.038),.132,.011,'db9c41',Z,12,4)
            else:m.tube(S,(x,.419,top),(x,.419,top+.043),.147,'c4813a',6)
            top+=.046
    head(m,j,-.142*w,1.726,near)
def craft(m,j,w,rng,near,camera):
    pool(m,w,.767,S,'49413d' if camera else '5e361c')
    for i in range(3):
        z=.797+i*.461
        m.box(S,(0.,.488,z),(w,.569,.044),ivory if camera else rust)
        for s in (-1.,1.):m.box(B,(s*(w*.5-.041),.626,z+.193),(.056,.294,.434),chrome if camera else brass)
        m.box(L,(0.,.234,z-.026),(w-.049,.028,.013),'fff1cfa9')
        n=max(4,int(w/.456))
        for k in range(n):
            x=(k+.5-n/2.)*(w-.16)/n
            p=vec(x,.51,z+.021)
            if camera:
                with m.at(p,r=(k%3-1)*14):
                    m.box(S,(0.,0.,.123),(.319,.166,.197),'212530')
                    m.box(B,(0.,0.,.191),(.316,.172,.059),chrome if k%3==0 else black)
                    m.box(B,(0.,0.,.234),(.094,.142,.081),'292b32')
                    m.tube(B,(0,-.08,.103),(0,-.192,.103),.076,black,12,.087)
                    m.disc(B,(0.,-.197,.103),.065,'17344a',-Y,14)
                    m.tube(B,(.09,.0,.203),(.09,.0,.242),.037,chrome,8)
            else:
                c=['226794','b67734','1c7390','3b7486','1a2860'][(k*3+i)%5]
                if i==1 and k%2==1:
                    m.tube(B,p+Z*.191,p+Z*.191+Y*.02,.183,brass,18)
                    m.rect('ArtPrint',p+Z*.191-Y*.017,.242,.241,W,window(k%4),right=-X)
                    m.tube(B,p-Z*.002,p+Z*.102,.046,brass,8)
                else:
                    m.lathe(S,p,[(0.,.071),(.031,.057),(.103,.119),(.178,.129),(.235,.096),(.274,.04),(.333,.05),(.341,.057)],rough(c,.216),14 if near else 7)
                    m.hoop(B,p+Z*.325,.051,.006,brass,Z,14,4)
                    if near:
                        for t in [.129,.151,.173]:m.hoop(B,p+Z*t,.127,.0055,brass,Z,14,4)
    head(m,j,-.511,1.742,near)
def fitout(m,j,category,start,end,near,fixed):
    rng=seed('wares'+str(j))
    w=end-start-.163
    with m.at(vec((end+start)*.5,0.,0.)):
        if category in (0,1,15):food(m,j,w,rng,near,category!=1,fixed)
        elif category in (2,10):books(m,j,w,rng,near,category==10)
        elif category in (3,12,13):fabrics(m,j,w,rng,near,category)
        elif category in (4,5):music(m,j,w,rng,near,category==5)
        elif category in (6,7,8):coffee(m,j,w,rng,near,category)
        elif category==9:pastry(m,j,w,rng,near)
        elif category in (11,14):craft(m,j,w,rng,near,category==11)
        else:raise ValueError(category)
