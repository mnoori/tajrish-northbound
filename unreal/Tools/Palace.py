"""Exterior of Bagh-e Ferdows. All positions in metres.
The pitched seam roof, blind pediment, triple fanlights, a pair of turned
stairs and vine columns are built as separate structural and decorative parts.
Dimensions estimated from public photographs, not a surveyed plan.
"""
from OrchardSpace import *
from Ornaments import floret,arch,detail,soft,alabaster,cream
from Ornaments import plinth
from Ornaments import tiles
pale='e6dfd9'
polish='cbc0b0'
wall='f6f1ed'
cap='efe7e0'
def baluster(m,p):
    m.lathe('Limewash',p,[(.0,.086),(.033,.095),(.066,.095),(.091,.066),(.136,.057),(.187,.062),(.24,.088),(.286,.096),(.332,.081),(.372,.047),(.421,.051),(.459,.072),(.486,.063),(.521,.055),(.583,.072),(.598,.092),(.638,.079)],'d3c7ba',n=12)
def between(m,p,q,w,t,offset,mat,col):
    delta=q-p
    yaw=degrees(atan2(delta[1],delta[0]));tilt=degrees(asin(delta[2]/dist(delta)))
    m.bevel(mat,(p+q)*.5+Z*offset,(dist(delta)+.089,w,t),.019,col,(yaw,tilt,.0))
def rail(m,p,q,lo=True,hi=True,clear=.268):
    length=dist((q-p)[:2])
    between(m,p,q,.247,.126,.068,'Stone','d2c8b9')
    between(m,p,q,.242,.107,.816,'Stone','e5dfd7')
    between(m,p,q,.324,.072,.891,'Granite','ece7e2')
    for i in range(1,round(length/clear)):
        baluster(m,lerp(p,q,i/round(length/clear))+Z*.137)
    for center,enabled in [(p,lo),(q,hi)]:
        if not enabled:continue
        m.bevel('Limewash',center+Z*.43,(.322,.326,.881),.014,cap)
        for h,w in [(.126,.39),(.781,.365),(.917,.396)]:
            m.bevel('Stone',center+Z*h,(w,w,.116),.021,pale)
def riser(m,origin,travel,width,rise,beginZ,endZ,index,count):
    heading=degrees(atan2(travel[1],travel[0]))
    step=dist(travel)/count
    upper=beginZ+(endZ-beginZ)*(index+1)/count
    c=origin+travel*((index+.5)/count)
    with m.at(c,heading):
        m.box('Limewash',vec(0.,0.,upper*.5-.099),(step+.0002,width,upper+.198),alabaster,omit=(5,))
        m.box('Stone',vec(-step*.5002,0.,upper-rise*.644),(.029,width-.062,.77*rise),'cfc1b4')
        m.bevel('Granite',Z*(upper-.024)-X*.019,(step+.059,width+.104,.071),.014,'ccc0ad')
        m.box('Timber',Z*(upper-.045)-X*(.049+step*.5),(.014,width-.05,.015),'544939')
def staircase(scene,m):
    # All the stairs share the analytic ramp used by the player. Each return
    # turns inward at the intermediate landing before the top four central steps.
    m.box('Limewash',vec((second+landing)*.5,0.,porchZ*.5-.194),(second-landing,2*cross_stop+.034,porchZ+.132),wall)
    m.box('Granite',vec((second+landing)*.5,.0,porchZ-.067),(second-landing+.046,2*cross_stop+.027,.134),polish)
    m.box('Stone',vec(landing-.022,0.,.201),(.087,2*cross_start,.401),'ecdccc')
    m.box('Stone',vec(landing-.064,.0,porchZ-.132),(.168,2*cross_stop,.213),'d6cbbd')
    for k in range(upper_count):
        riser(m,O+X*upper_start,X*(second-upper_start),2*cross_stop,rise,porchZ,terraceZ,k,upper_count)
    rail(m,vec(landing,-cross_stop,porchZ),vec(landing,cross_stop,porchZ),False,False)
    def item(label,x,y,z=0.,heading=.0,scale=1.,maxD=175.):
        move(scene,label,facade+x,y,z,heading,scale,maxD=maxD)
    # The lower door and two lower windows. The body is finished in white plaster.
    item('FrontDoors',landing-.051,.0,.049)
    for s in (-1.,1.):
        item('EastLight',landing-.037,s*3.175,.197,.0,(1.,.654,.873))
        m.box('Metal',vec(landing-.081,s*1.511,1.642),(.057,.674,.413),'775932')
        m.box('Metal',vec(landing-.117,s*1.511,1.643),(.024,.635,.369),'bb925f')
        script(m,'باغ فردوس' if s>0 else 'موزهٔ سینما',vec(landing-.134,s*1.511,1.669),.553,.209,'4d3125',Y,Z,'Solid',depth=.003,style='Vazirmatn',detail=4,weight=727)
        script(m,'۱۳۸۱' if s<0 else 'تهران',vec(landing-.134,s*1.511,1.524),.198,.068,'4b3024',Y,Z,'Solid',style='Vazirmatn',detail=3)
        c=(cross_start+half)*.5
        lower=vec(stair_start,c*s,.0)
        for k in range(lower_count):
            riser(m,lower,X*(landing-stair_start),half-cross_start,rise,0.,landZ,k,lower_count)
        for y in (cross_start,half):
            d1=vec(stair_start,y*s,.0);d2=vec(landing,y*s,landZ)
            rail(m,d1+.077*Z,d2,True,True,.299)
        m.box('Limewash',vec((landing+second)*.5,c*s,landZ/2-.082),(second-landing,half-cross_start,landZ),wall)
        m.box('Granite',vec((landing+second)*.5,c*s,landZ-.044),(second-landing,half-cross_start,.088),polish)
        rail(m,vec(landing,half*s,landZ),vec(second,half*s,landZ),False,True)
        rail(m,vec(landing,s*cross_start,landZ),vec(landing,s*cross_stop,porchZ),False,True)
        rail(m,vec(second,s*half,terraceZ),vec(second,s*cross_stop,terraceZ),True,True)
        rail(m,vec(second,s*half,terraceZ),vec(5.68,s*half,terraceZ),False,True)
        for k in range(turn_count):
            riser(m,vec((landing+second)*.5,cross_start*s,.0),-Y*s*(cross_start-cross_stop),second-landing,rise,landZ,porchZ,k,turn_count)
    m.box('Limewash',vec(4.29,0.,terraceZ*.5-.074),(3.606,half*2,terraceZ-.072),wall)
    m.box('Granite',vec(4.26,0.,terraceZ-.06),(3.64,half*2+.117,.12),polish)
    # Stone at the contact points keeps the wider plinths grounded.
    for i,y in enumerate((-4.978,-1.631,1.631,4.978)):
        item(('Reeds','VineA','VineB','Reeds')[i],3.051,y,terraceZ,maxD=229.)
        physical(scene,facade+3.051,y,.473,.473)
    # The larger fanlights and full-size doors into the exhibition rooms.
    for y in (-3.275,.0,3.275):item('ShahNeshin',5.618,y,4.776,maxD=205.)
    for s in (-1.,1.):
        for j,y in enumerate([6.85,8.731,10.853]):
            item('FerdowsSash',5.632,y*s,terraceZ+.101 if j==0 else terraceZ+.379,scale=(1.,1.,1.08 if j==0 else .941))
        for j,y in enumerate([10.48,12.531]):
            item('EastLight',5.617,y*s,1.027,scale=(1.,.944,1.021))
        x=5.392
        rail(m,vec(x-.352,s*9.583,4.281),vec(x-.352,s*11.839,4.281),True,True,.213)
        m.bevel('Stone',(x-.027,s*10.718,4.18),(.947,2.53,.254),.035,soft)
        for y in [9.94,11.37]:m.box('Gach',vec(x-.095,y*s,3.838),(.548,.316,.566),cream)
        item('FerdowsSash',5.636,s*12.804,4.821,scale=(1.,.94,.904))
def highwalls(scene,m):
    m.box('Limewash',vec(15.877,0.,4.199),(20.425,27.981,11.74),wall)
    m.box('Limewash',vec(15.929,0.,-1.819),(20.311,27.617,5.551),alabaster)
    m.box('Gach',vec(5.609,0.,7.113),(.141,10.94,5.781),alabaster,uvs=.636)
    m.box('Gach',vec(5.566,0.,4.319),(.123,11.917,.626),alabaster)
    for sign in [-1.,1.]:
        for y in [5.661,9.598,13.748]:
            m.box('Limewash',(5.564,sign*y,5.871),(.395,.368,8.079),pale)
            for z in [.507,4.183,9.833]:m.bevel('Stone',(5.478,sign*y,z),(.599,.54,.264),.034,cream)
        for j in range(6):
            x=7.115+j*3.335
            for label,h in [('EastLight',1.027),('FerdowsSash',4.897)]:
                move(scene,label,facade+x,sign*13.958,h,-90.*sign,1.,167.)
            m.box('Limewash',(x+1.639,sign*13.989,5.05),(.479,.373,9.431),soft)
        for z,w in [(.67,.45),(3.974,.315),(4.24,.201),(9.719,.217),(9.944,.229)]:
            m.box('Stone',(15.965,sign*13.934,z),(20.431,.503,w),pale)
            m.box('Stone',(5.613,sign*11.97,z),(.493,4.773,w),pale)
    # Long decorative friezes over the shafts and across the soffit.
    for z,h,mat,w in [(10.112,.093,'Limewash',.11),(10.209,.109,'Gach',.147),(10.27,.058,'Limewash',.196),(10.311,.039,'Stone',.254),(10.375,.09,'Gach',.217),(10.437,.057,'Limewash',.246),(10.48,.041,'Stone',.269)]:
        m.box(mat,(3.396,0,z),(4.179+w,28.064+w*2.,h),cream)
    m.box('Limewash',(3.879,0.,10.187),(4.353,28.205,.224),soft)
    m.box('Gach',(3.053,.0,10.134),(1.316,15.944,.158),detail)
    for j in range(5):
        p=vec(3.053,(j-2)*3.279,10.023)
        with m.at(p,(0.,90.,.0)):
            floret(m,O,.306,17)
    # Dentils turned vertically under the edge.
    for y in np.arange(-13.94,14.071,.23):
        m.box('Limewash',vec(1.268,y,10.103),(.184,.117,.093),alabaster)
    # Warm lighting under the porch. Each pendant aligns with the fixture.
    for y in [-6.82,-3.251,.0,3.251,6.82]:
        p=vec(4.392,y,9.392)
        m.tube('Metal',p,p+Z*.71,.017,'554c33',n=6)
        m.lathe('Lustre',p,[(.0,.192),(.032,.175),(.086,.126),(.165,.066),(.192,.039)],'997143',n=18)
        m.ball('Light',p-.076*Z,(.165,.165,.167),'ffd492',n=16)
        scene.light(pt(facade+p[0],y,p[2]-.134),'ffdbac',84.,4.33)
def overhang(m):
    # Long zinc standing seams. Two dark blue-grey sheets over a recessed tympanum.
    width=14.372
    run=26.602
    plane=1.094
    base=10.493
    height=4.733
    peak=height+base
    slope=height/width
    def upper(y):return vec(plane,y,peak-abs(y)*slope)
    m.box('Metal',(plane,.0,base+.085),(.142,width*2+.208,.171),'627283')
    rng=seed('Folded metal')
    for sign in [-1.,1.]:
        # A recessed plaster triangle inside the folded metal.
        inner=8.544
        l=upper(sign*inner)
        left=vec(plane+.156,.0,base+.047)
        low=vec(plane+.156,sign*inner,base+.047)
        center=left+Z*slope*inner
        m.raw('Limewash',[left,center,low],[(0,1,2)],wall,n=-X,uv=arr([left,center,low])[:,1:3]*.75,flip=sign<0)
        a=upper(0.);b=upper(sign*width)
        m.quad('Metal',arr([a,a+X*run,b+X*run,b]),'7e8c95',flip=sign<0)
        # Separate panels collect a different highlight on the folded edge.
        cuts=np.linspace(0.,width,26)
        for j,(c,d) in enumerate(zip(cuts[:-1],cuts[1:])):
            p=upper(sign*c);q=upper(sign*d)
            lowp=vec(plane,sign*c,base+.067+max(.0,(inner-c)*slope))
            lowq=vec(plane,sign*d,base+.067+max(.0,(inner-d)*slope))
            if lowq[2]>q[2]:lowq[2]=q[2]
            col=tone('677d92',rng.uniform(.913,1.053))
            m.quad('Metal',[lowp,p,q,lowq],col,flip=sign<0)
            m.tube('Metal',lowp,p,.019,'617584',n=6,caps=False)
        for x in np.arange(plane+.063,plane+run,.64):m.tube('Metal',a+X*(x-plane),b+X*(x-plane),.024,'58656f',n=5)
        m.tube('Metal',a-X*.022,b-X*.022,.095,'536775',n=9)
        m.tube('Metal',b,b+X*run,.14,'485969',n=12)
        e=vec(plane,.0,base+inner*slope)
        f=vec(plane,sign*inner,base)
        m.tube('Stone',e,f,.117,pale,n=8)
        m.tube('Metal',e-X*.071+Z*.094,f-X*.071+Z*.094,.049,'536571',n=7)
        m.tube('Stone',e-X*.018-Z*.195,f-X*.018-Z*.195,.07,soft,n=7)
        with m.at((1.179,sign*3.356,10.761)):
            m.box('Gach',O,(.171,6.897,.348),detail)
            for z in [-.193,.193]:m.box('Limewash',Z*z,(.228,6.967,.069),soft)
    # Seal above the centre of the portico.
    q=vec(1.161,0.,11.561)
    m.box('Gach',q,(.17,.91,.682),alabaster)
    arch(m,vec(1.193,.0,11.183),.891,1.161,.124,.042,'Limewash','c5b697')
    floret(m,vec(1.031,.0,11.771),.343,12)
    m.tube('Metal',(plane,.0,peak),(plane+run,.0,peak),.088,'576674',n=11)
    # Fascia at the rear and a plinth around the wings.
    m.raw('Limewash',[(26.1,-14.,9.933),(26.1,14.,9.933),(26.1,0.,peak)],[(0,1,2)],pale,n=X,uv=arr([[-9.,1.],[9.,1.],[0.,-3.3]]))
def photographs():
    writecams('Emarat',[
        (144.,.032,1.631,.0,6.,44.2),(163.51,-1.684,1.574,3.24,10.,62.),(171.2,-.24,1.82,.5,13.,75.),
        (176.1,8.949,1.626,-25.5,10.,73.),(178.8,-4.246,1.474,12.3,20.3,68.),
        (185.2,1.349,1.703,-11.7,2.6,63.),(189.6,7.953,3.21,-7.,11.,76.),
        (190.1,.0,5.34,.0,23.,72.),(192.5,1.16,5.36,12.,42.,52.),
        (195.08,-2.82,6.026,70.,14.,66.),(194.87,-.662,6.05,179.,-4.3,71.),
        (186.1,-13.03,2.916,51.6,14.,68.),
        (163.17,.0,2.077,179.,-.5,62.)])
def build():
    scene=Layout('Steps')
    for tag,fn in [('GardenStairs',staircase),('FerdowsHouse',highwalls),('FerdowsEave',lambda sc,m:overhang(m))]:
        m=Mesh(tag,scene)
        with m.at(pt(facade,0),yaw0):fn(scene,m)
        m.bake(flags=2,maxD=281.)
    scene.save()
    photographs()
if __name__=='__main__':build()
