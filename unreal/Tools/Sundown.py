"""Furniture and woven lights at the west exit, the ring and the avenue."""
from Route import *
from Civil import crossings,bays,gap
from Letters import label
from Signsmith import script
sea='186e6b'; azure='297899';blue='1383b9';brass='dea658';pearl='d6dedb'
grey='808586';dark='252a29';bronze='594c3b';gold='ffad44';amber='ffc16c'
def halo(m,p,r,c,w=1):
    for R in [X,Y]:
        m.rect('Pool',p,r,r,opacity(c,w),right=R,up=Z)
def lamp(paired):
    m=Mesh('AvenuePole' if paired else 'RingLamp')
    m.box('Cement',(0,0,.09),(.397,.397,.18),'c4c2af')
    m.lathe('Metal',O,[(.18,.184),(.23,.184),(.246,.15),(.38,.13),(.39,.128),(1.43,.117),(1.50,.101),(7.5,.062),(7.615,.04)],'617174',n=14)
    for h,r in [(.25,.159),(1.4,.123),(5.5,.084),(7.12,.086),(7.52,.074)]:
        m.tube('Metal',Z*h,Z*(h+.041),r,brass,n=14)
    for dx in [-1,1]:
        for dy in [-1,1]:m.tube('Metal',(.145*dx,.145*dy,.18),(.145*dx,.145*dy,.25),.021,'999d97',n=6)
    m.ball('Metal',Z*7.675,(.088,.088,.14),'edb85a')
    for sg in [1,-1] if paired else [-1]:
        a=arr([[0,.00,6.82],[0,.23,7.025],[0,.50,7.28],[0,.65,7.39],[0,.82,7.48],[0,1.01,7.56],[0,1.37,7.68],[0,1.78,7.76],[0,2.75,7.89]])*vec(1,sg,1)
        b=arr([[0,0,6.32],[0,.31,6.64],[0,.61,6.92],[0,.855,7.105],[0,1.39,7.35],[0,2.75,7.87]])*vec(1,sg,1)
        m.pipe('Metal',a,np.linspace(.065,.044,len(a)),'83898c')
        m.pipe('Metal',b,.027,brass)
        m.tube('Metal',(0,sg*1.35,7.32),(0,sg*1.35,7.68),.018,brass,n=6)
        p=vec(0,sg*2.94,7.88)
        m.ball('Metal',p,(.19,.476,.096),'afb3b2',n=15,e=.68)
        m.ball('Fire',p-Z*.059,(.134,.377,.043),'ffd393',n=10,e=.65)
        halo(m,p-Z*.117,1.63,'ffd998',.71)
    return m
def lightbox(m,p,green=True,small=False):
    with m.at(p,s=.68 if small else 1):
        m.bevel('Metal',O,(.208,.41,1.078),.043,'171b17')
        m.bevel('Metal',(.11,0,.02),(.09,.22,.6),.024,'282d2c')
        for i,z in enumerate([.332,0.,-.332]):
            with m.at(vec(-.119,0,z)):
                m.tube('Rubber',(.017,0,0),(-.042,0,0),.15,'121915',n=18)
                m.hoop('Metal',(-.046,0,0),.127,.011,'434d43',X,n=18,sides=4)
                if i==(1 if green=='amber' else 2 if green else 0):
                    color='ffb52b' if green=='amber' else '2affbf' if green else 'ff3f20'
                    m.disc('Fire',(-.047,0,0),.118,color,-X,20)
                    halo(m,vec(-.14,0,.0),.97,color,.67)
                else:m.disc('DarkGlass',(-.049,0,0),.119,['6b2219','684720','1d503c'][i],-X,17)
                # Curved sun hood
                a=np.linspace(-.12,pi+.12,15)
                xx=np.linspace(0.,1.,3)[:,None]*np.ones(15)
                q=np.stack([-.025-xx*(.05+.124*np.sin(a)),(.151+xx*.012)*np.cos(a),(.151+xx*.012)*np.sin(a)],axis=2)
                m.grid('Solid',q,'272f29')
def signal(state=True,key='AvenueSignal'):
    m=Mesh(key)
    m.box('Cement',(0,0,.13),(.4,.39,.26),'c2c1b5')
    m.tube('Metal',O,(0,0,5.39),.089,'7f898c',n=12,r2=.061)
    m.pipe('Metal',arr([[0,0,5.38],[0,-.057,5.73],[0,-.175,5.96],[0,-.38,6.13],[0,-.61,6.22],[0,-1.08,6.31],[0,-5.44,6.62]]),.061,'8d9b9d',n=10)
    m.pipe('Metal',arr([[0,0,5.01],[0,-.64,5.85],[0,-4.89,6.55]]),.022,'9ea7a3',n=6)
    for y in [-.326,-1.91,-3.28,-4.21]:m.tube('Metal',(0,y,6.21-.069*y),(0,y,5.81-.146*y),.018,'9fa5a0',n=6)
    for z in [.6,.85,1.5,1.62,1.74,2.42]:m.tube('Solid',Z*z,Z*(z+.062),.091-(.004*z),'fabd4d',n=8)
    lightbox(m,vec(-.08,-5.19,6.35),state)
    lightbox(m,vec(-.085,0,3.12),state,True)
    return m
def guide(j):
    # Reading face aims upstream, with screen right in the road's positive lateral direction.
    m=Mesh('Guide%02d'%j)
    c='899596'
    m.box('Cement',Z*.127,(.43,.43,.254),'ccc8bc')
    m.tube('Metal',O,Z*6.315,.092,c,n=12,r2=.074)
    m.tube('Metal',Z*.27,Z*.63,.125,brass,n=10)
    m.tube('Metal',Z*.65,Z*1.6,.092,sea,n=12)
    for z in [5.34,6.06]:
        m.tube('Metal',(0,0,z),(0,-5.53,z),.047,c,n=10)
    for i in range(9):
        m.tube('Metal',(0,-.605*i,5.34+.72*(i%2)),(0,-.605*(i+1),5.34+.72*(1-i%2)),.021,'6f8083',n=6)
    p=vec(-.127,-3.13,5.72)
    m.bevel('Metal',p,(.13,5.08,1.365),.044,'c5cfd3')
    label(m,j,p-X*.07,5.02,1.3,Y,backlit=False)
    for y in [-5.02,-3.16,-1.23]:
        a=vec(0,y,6.4)
        m.pipe('Metal',[a-Z*.24,a+Z*.05,a-X*.423+Z*.16],.023,c,n=6)
        m.box('Metal',a+vec(-.427,0,.142),(.128,.46,.099),grey)
        m.box('Light',a+vec(-.427,0,.087),(.12,.39,.024),'ffecce')
    return m
def on_stop():
    m=Mesh('BusTotem')
    m.bevel('Cement',Z*.092,(.341,.424,.184),.024,'939586')
    m.bevel('Metal',Z*1.44,(.105,.18,2.88),.022,'465c66')
    m.bevel('EnamelPaint',Z*.419,(.141,.214,.517),.024,'164848')
    for y in [-.136,.136]:
        for x in [-.112,.112]:
            m.tube('Metal',(x,y,.164),(x,y,.211),.018,'848991',n=6)
    # Private art direction for the game's route, based on the historic line.
    m.bevel('Metal',Z*2.664,(.129,.602,.754),.042,'617478')
    m.bevel('Metal',Z*1.551,(.132,.582,1.32),.018,'b7c0bd')
    for face0 in (0.,180.):
        with m.at(O,face0):
            m.bevel('EnamelPaint',(.068,0,2.675),(.022,.568,.703),.01,'085b86')
            m.bevel('White',(.084,0,2.754),(.021,.419,.388),.009,'f3f2df')
            m.bevel('Solid',(.099,0,2.789),(.023,.359,.213),.009,'13364b')
            m.box('White',(.116,0,2.796),(.012,.01,.19),'fdfbee')
            for y in [-.134,.134]:
                m.disc('Solid',(.104,y,2.619),.028,'ec944c',X,12)
                m.box('Metal',(.094,y,2.53),(.021,.062,.082),dark)
            script(m,'BRT',(.097,0,2.402),.349,.088,'ffffff',-Y,Z,'White',style='Vazirmatn',weight=842,detail=3)
            m.box('Solid',(.072,0,1.548),(.017,.547,1.26),'efe9d2')
            m.box('EnamelPaint',(.089,0,2.049),(.013,.549,.256),'07574f')
            script(m,'ولیعصر',(.103,0.,2.089),.477,.133,'fff5df',-Y,Z,'White',detail=3,weight=713)
            script(m,'VALIASR',(.103,.0,1.966),.336,.041,'fff5df',-Y,Z,'White',style='Vazirmatn',detail=3,weight=742)
            m.box('Solid',(.092,-.179,1.5),(.014,.027,.662),'18655a')
            for j,name in enumerate(('تجریش','کاظمی','باغ فردوس','پسیان','همایونی','محمودیه','پارک‌وی')):
                z=1.827-.108*j
                m.disc('Solid',(.102,-.179,z),.035,'07574d',X,12)
                m.disc('White',(.103,-.179,z),.021,'f1ddb8',X,12)
                script(m,name,vec(.104,.034,z),.308,.057,'183d47',-Y,Z,'Solid',style='Vazirmatn',weight=693,detail=3)
            m.box('EnamelPaint',(.089,.0,1.014),(.014,.547,.131),'195541')
            script(m,'۱۰۷',(.105,.0,1.014),.215,.071,'fff8ed',-Y,Z,'White',style='Vazirmatn',detail=3,weight=766)
    return m
def rail():
    m=Mesh('GreenRailing')
    for x in [-.792,.792]:
        p=vec(x,0,0)
        m.tube('Metal',p,p+Z*1.01,.039,sea,n=8)
        m.tube('Metal',p,p+Z*.16,.053,'5e6b64',n=8)
        m.ball('Metal',p+Z*1.04,(.059,.059,.077),brass,n=8)
    for z in [.223,.875,.939]:m.tube('Metal',(-.80,0,z),(.80,0,z),.021,sea,n=6)
    for x in np.linspace(-.646,.646,7):
        m.tube('Metal',(x,0,.22),(x,0,.87),.015,sea,n=5)
        m.tube('Metal',(x,0,.46),(x,0,.625),.017,brass,n=5)
    return m
def awning(scene,start,end,name):
    m=Mesh(name)
    A=np.linspace(start,end,1+round((end-start)*4.))
    V=np.linspace(-1,1,23)
    def point(s,v,shift=0.):
        phase=(s-start)*tau/8.2
        w=7.61+2.54*v
        h=3.45+(.255*np.cos(phase))+.432*(1.-v*v)+.21*v+shift
        return walk(s,w,h)
    S,U=np.meshgrid(A,V)
    p=point(S,U)
    c=mix('137da8','228fc4',.99*(np.arange(len(A))%2))[None,:,:]*np.ones((len(V),1,1))
    m.grid('Silk',p,c)
    for v in [-1.,-.93,0.,.945,1.]:
        m.pipe('Metal',point(A,v,-.014),.074 if abs(v)==1. else .036,'bdd8d8' if abs(v)>.98 else '418bb1',n=8)
    m.pipe('Light',point(A,-1.,-.081),.023,'6fe7ff',n=6)
    m.pipe('Light',point(A,.98,-.087),.021,'ffcf8c',n=6)
    for j,s in enumerate(np.linspace(start,end,1+round((end-start)/1.36))):
        m.pipe('Metal',point(s,V,-.04),.041,'b9d4df',n=7)
        if name=='BlueCanopy':
            if j not in (0,4,8):continue
        elif j%3:continue
        site=walk(s,9.79)
        m.tube('Metal',site,point(s,.85,-.043),.066,'bcdde3',n=11)
        m.tube('Metal',site+Z*2.38,point(s,-.54,-.054),.05,'afc7cd',n=8)
        m.tube('Metal',site+Z*2.92,point(s,.18,-.054),.042,sea,n=8)
        m.tube('Metal',site,site+Z*.63,.103,sea,n=8)
        scene.block(site,(.095,.092),az(s))
        if j%6==0:
            site=point(s,0,-.19)
            m.box('Light',site,(.092,2.41,.091),'ffe6bb',r=angle(s))
            scene.light(site,'ffe5bf',84,4.5)
    for s,id in [(start+2.18,37),(end-3.19,57)]:
        x=point(s,-1.,-.11)
        R=rot(az(s))
        with m.at(x,az(s)):
            m.bevel('Metal',O,(3.211,.152,.908),.031,'243b47')
            # Identical enamel faces toward passengers and approaching traffic.
            for side in (0.,180.):
                with m.at(O,side):
                    if id==37:
                        m.bevel('EnamelPaint',(0,-.079,0),(3.176,.034,.871),.016,'125b80')
                        m.bevel('White',(0,-.099,0),(3.113,.018,.817),.008,'e5f4f2')
                        m.bevel('EnamelPaint',(0,-.11,0),(3.083,.02,.78),.009,'085882')
                        m.disc('White',(-1.117,-.126,0),.292,'ffffeb',-Y,36)
                        m.disc('EnamelPaint',(-1.117,-.131,0),.264,'046352',-Y,36)
                        script(m,'۷',(-1.117,-.139,-.009),.291,.306,'fff9e8',-X,Z,'White',style='Vazirmatn',weight=857,detail=3)
                        script(m,'پایانهٔ تجریش',(.314,-.129,.132),1.967,.341,'fff8e6',-X,Z,'White',style='Vazirmatn',weight=834,detail=5)
                        script(m,'TAJRISH    BRT',(.314,-.129,-.199),1.864,.134,'ffffdf',-X,Z,'White',style='Vazirmatn',weight=729,detail=4)
                        for c in [-1.,1.]:
                            for d in [-1.,1.]:
                                m.ball('Metal',(c*1.492,-.139,d*.337),.015,'c4c4c3',n=6)
                    else:label(m,id,-Y*.087,3.17,.848,-X)
    m.bake(scene,maxD=230.,flags=2)
def festoon(m,p,q,sag,rng,pennants=False):
    # Flexible cable in static equilibrium. Solve x = a cosh(span/2a) - a for a.
    span=dist((q-p)[:2]);k=span**2/(8.*sag)
    for _ in range(5):
        t=span/(2.*k);k-=((cosh(t)-1)*k-sag)/((cosh(t)-1)-t*sinh(t))
    def locus(t):
        return p+arr(t)[...,None]*(q-p)+arr(k*(np.cosh((arr(t)-.5)*span/k)-cosh(span*.5/k)))[...,None]*Z
    m.pipe('Metal',locus(np.linspace(0,1,29)),.009,'38372b',n=5)
    direction=unit(q-p)
    step=.58 if pennants else .42
    for j,x in enumerate(np.linspace(.021,.979,int(span/step))):
        a=locus(x)
        if pennants and j%2:
            color=rng.choice(['1c9d8d','e79f36','d65b4e','f69b69','f4e5a7','309fbd'])
            A=locus(x-.145/span);B=locus(x+.145/span)
            C=a-Z*rng.uniform(.29,.435)+vec(.104,.036,-.03)
            D=(A+B+C)*.3333+vec(.027,.026,0.)
            m.raw('Silk',[A,B,C,D],[[0,1,3],[1,2,3],[2,0,3]],color)
            continue
        d=rng.uniform(.065,.16)
        m.tube('Metal',a,a-Z*d,.014,'302f26',n=5)
        col=rng.choice(['ffac43','ffc768','ffac43','ffdf90','ffe19d'])
        key=a-Z*(d+.023)
        m.ball('Fire',key,(.041,.041,.057),col,n=6,v=4)
        halo(m,key,.47,col,.43)
def wires(scene,a,b,side=1):
    rng=seed('festival'+str(a))
    m=Mesh('Fair%04d'%a)
    xx=np.linspace(a,b,max(3,round((b-a)/8.35)+1))
    P=[]
    for i,s in enumerate(xx):
        p=walk(s,6.84)
        # Cantilevers anchored on the shop wall or their own posts.
        q=walk(s,10.23,4.87)
        r=p+Z*(4.64+rng.uniform(-.08,.15))
        m.tube('Metal',q,r,.03,bronze,n=6)
        m.tube('Metal',q+Z*.55,r+unit(q-r)*.48,.013,'383430',n=4)
        if s>=1038 or s<26:
            m.tube('Metal',q-Z*5.12,q+Z*.64,.062,sea,n=7)
            scene.block(q,(.059,.059))
        P.append(r)
        if i:festoon(m,P[-2],r,.24+rng.uniform(.1,.42),rng,i%3>0)
    m.bake(scene,maxD=100.,flags=3)
def build():
    from Crossroads import clear
    scene=Layout('Sundown')
    rng=seed('Fete')
    for m in [lamp(True),lamp(False),signal(),rail(),on_stop()]+[guide(k) for k in (32,33,34,35,38,40)]:
        scene.tris+=m.save()
    for s in list(np.arange(24.,503.,25.5)):
        p=pos(s,-inner(s)-.542,.09,flat=True)
        scene.place('AvenuePole',p,az(s),maxD=235.)
        scene.block(p,(.205,.205),az(s))
        for y in [-1.,1.]:scene.light(p+rot(az(s))[:,1]*y*2.92+Z*7.65,'ffd18b',357,9.)
    for s in [511,527,539,554,569,609,653,750,865,945,1049,1085,1105,1127,1149,1166,1180,1196,1217,1230,1248,1263,1289]:
        if not clear(s,.42):continue
        p=walk(s,5.15)
        scene.place('RingLamp',p,az(s),maxD=219.)
        scene.block(p,(.214,.215),az(s));scene.light(p-rot(az(s))[:,1]*2.94+Z*7.65,'ffd18b',357,9.)
    for s in crossings:
        p=walk(s+2.06,5.18)
        scene.place('AvenueSignal',p,az(s+.25),maxD=167.)
        scene.block(p,(.226,.22),az(s))
    for s,j in [(26.,32),(146.,34),(458.,34),(758.,33),(1000.,35),(1076.,33),(1142.,38),(1222.,40),(1287.,32)]:
        p=walk(s,5.274)
        scene.place('Guide%02d'%j,p,az(s-1.),maxD=181.)
        scene.block(p,(.221,.22),az(s))
    for s in (9.88,102.5,441.5,638.,1031.,1100.7,1252.):
        p=walk(s,5.411 if s<10. else 5.213)
        scene.place('BusTotem',p,az(s),maxD=102.)
        scene.block(p,(.129,.317),az(s))
    for a,b in [(28,49),(64,90),(175,218),(469,494),(830,872),(963,1026),(1056,1126),(1216,1241),(1250,1296)]:
        for s in np.arange(a,b,1.661):
            if gap(s)<1.11 or not clear(s,1.):continue
            p=walk(s,5.859)
            scene.place('GreenRailing',p,r=angle(s,5.859),maxD=74.)
            scene.block(p,(.83,.046),az(s))
    awning(scene,5.43,15.932,'BlueCanopy')
    awning(scene,1078.,1115.1,'SouthStop')
    for a,b in [(15,67),(68,107),(146,188),(201,241),(301,344),(401,437),(664,712),(783,815),(1011,1042),(1101,1152),(1194,1205),(1222,1234),(1246,1257)]:
        wires(scene,a,b)
    for a in [18.,73.,149.,211.,383.,621.,765.,867.,1002.,1049.]:
        m=Mesh('Cord%04d'%a)
        for k in [0.,.12,.63]:
            p=walk(a+k,10.94,7.29+k)
            other=nearest(xy_at(a,-10.))
            q=walk(other-k,11.11,7.51+k)
            if dist(p-q)>47.:continue
            T=np.linspace(0,1,25)
            m.pipe('Rubber',lerp(p,q,T[:,None])-Z*(np.sin(T*pi)[:,None]*(.52+.25*k)),.012,'121619',n=4)
        if m.sections:m.bake(scene,maxD=118.,flags=3)
    scene.save()
    # Once the facades are placed, solve the overhead lines to their lintels.
    if (data/'Pishtaz.plan').exists():
        from Span import run
        run()
if __name__=='__main__':build()
