"""South garden / Tajrish. The lower course reuses the weir and bank solver.
Stream, stairs, car park and pedestrian areas in Iranian north/east metres.
"""
import JoubPlan as J
from JoubPlan import *
import Darband
from Signsmith import script
from shapely import affinity
from SouthSurvey import block
from scipy.spatial import cKDTree
from scipy.optimize import brentq
import MarketPlan
blue='0f575d';stone='cebfa8';gold='c4944b';iron='314543';ivory='eee6c7'
# Positive x is downhill on the mapped line of steps.
angle=degrees(atan2(axis0[1],axis0[0]))
R=rot(angle);X0=R[:,0];Y0=R[:,1]
def stairs(scene):
    assembly=Mesh('JoubStairs',scene)
    m=assembly
    h=2.1335
    for i,(a,b) in enumerate(zip(bounds,bounds[1:])):
        y=land((a+b)*.5)
        with m.at(y,angle):
            m.box('PaleStone',-Z*.121,(b-a,h*2,.244),stone)
            for j in range(9):
                v=(j-4)*.474
                m.box('Granite',(.0,v,.0021),(b-a-.003,.469,.006),tone(ivory,.878+.11*cos(i+j*1.7)))
                # Narrow anti-slip strips just behind each eased nosing.
                m.box('Cement',((b-a)*.5-.042,v,.005),(.063,.469,.009),'716248')
            for side in [-1,1]:
                v=side*(h-.106)
                m.box('PaleStone',(.0,v,-.146),(b-a,.204,.55),'c9b48f')
                m.box('PaleStone',(.0,v,.141),(b-a,.174,.045),ivory)
            if i!=10:
                k=(b-a)*.5+.004
                m.box('EnamelPaint',(k,0.,-.064),(.008,3.852,.123),blue)
                # Two offset lines of lapis glaze, not a painted shadow.
                for j in range(-15,16):
                    o=j*.123
                    m.box('EnamelPaint',(k+.006,o,-.061),(.006,.063,.063),gold if (i+j)%3 else ivory,(0.,0.,45.))
                    m.box('EnamelPaint',(k+.011,o,-.061),(.004,.038,.038),'116e83',(0,0,45.))
                m.box('PaleStone',(k+.001,0.,-.006),(.022,3.911,.031),ivory)
            # Short vertical faces close all gaps at the long parallel landings.
            if b-a>1.5:
                for c in np.arange(-(b-a)*.5+.714,(b-a)*.5,.765):
                    m.box('Cement',(c,.0,.005),(.004,h*1.84,.002),'8d836b')
    for side in [-1,1]:
        v=(h-.108)*side
        points=[]
        for k in [start+.026,7.467,9.708,11.244,14.318,17.821,20.84,22.802,25.52,28.73,32.887,34.413,37.029,39.43,stop-.021]:
            foot=land(k,v)
            m.tube('EnamelPaint',foot+Z*.104,foot+Z*.867,.042,blue,n=10)
            m.tube('Lustre',foot+Z*.151,foot+Z*.196,.066,gold,n=11)
            m.ball('Lustre',foot+Z*.873,(.052,.052,.052),gold,n=12,v=7)
            points.append(foot+.888*Z)
        for dz,r,c in [(.0,.037,'8b5532'),(-.061,.018,blue),(-.327,.017,blue),(-.578,.013,blue)]:
            m.pipe('Timber' if dz==0. else 'EnamelPaint',arr(points)+Z*dz,r,c,n=9,caps=True)
        scene.block(land((start+stop)*.5,v),((stop-start)*.5,.149),angle)
        for i,u in enumerate([start-.323,13.66,24.071,35.72,42.051]):
            p=land(u,v,.139)
            m.tube('Metal',p-Z*.3,p+Z*2.86,.062,blue,n=10)
            m.lathe('Lustre',p,[(2.812,.093),(2.878,.171),(2.91,.207),(2.994,.141)],gold,n=15)
            m.ball('Light',p+Z*3.103,(.145,.145,.219),'ffdb9f',n=13,v=9)
            m.tube('Lustre',p+Z*3.26,p+Z*3.292,.103,gold,n=10,r2=.017)
            scene.light(p+Z*2.742,'ffdb99',71.,5.37)
    m.bake(flags=2,maxD=157.)
    # Tactile paving at the top and bottom edges.
    m=Mesh('JoubLandings',scene)
    for u in [start+.428,stop-.484]:
        center=land(u,.0,.012)
        with m.at(center,angle):
            for i in range(11):
                m.box('Cement',(0.,(i-5)*.307,.0),(.469,.303,.013),'dfb148')
                for a in range(6):
                    for j in range(4):m.disc('Solid',vec((a-2.5)*.076,(i-5)*.307+(j-1.5)*.076,.009),.017,'ffd56b',n=7)
    m.bake(flags=3,maxD=48.)
def blacktop(scene,rng):
    m=Mesh('VanStand',scene)
    # Inner court from the old OSM outline, south of the new square.
    apron=parking()
    floorface(m,apron,'Tar',.137,'b9b6a2',3.8,chop=3.)
    for part in shapely.get_parts(apron):
        if part.area>3.:
            p=atgrade(arr(part.segmentize(1.06).exterior.coords),.15)
            for i,(a,b) in enumerate(zip(p,p[1:])):
                if dist(a-b)<.062 or a[0]>-62 and a[1]<24.:continue
                m.box('Cement',(a+b)*.5,(dist(a-b)-.006,.107,.137),blue if (i%4)<2 else ivory,degrees(atan2((b-a)[1],(b-a)[0])))
    fill=lot.buffer(-.5)
    count=0
    for edge0,side in [(-68.,180),(-75.,0),(-83.2,180),(-89.4,0)]:
        for i in range(16):
            x,y=edge0,-15.24+2.642*i
            test=box2(x-2.369,y-1.318,x+2.369,y+1.318)
            if not fill.contains(test):continue
            for h in [-1,1]:
                g=atgrade([[x-2.301,y+h*1.26],[x+2.301,y+h*1.26]],.146)
                a,b=g
                m.box('Stripe',(a+b)*.5,(4.593,.057,.003),'e5dfcc',r=(0.,degrees(atan2(b[2]-a[2],4.602)),0.))
            if rng.random()>.784 or 18.6<y<25.:continue
            # Wheel pairs rest on tangent planes from the same grade.
            h=rng.uniform(-.229,.229)
            p=atgrade([x+h,y+rng.uniform(-.104,.104)],.144)
            norm=rot(side+rng.uniform(-1.9,1.9))
            ang=[degrees(atan2(norm[1,0],norm[0,0]))]
            for sign,k in [(1.,0),(-1.,1)]:
                a,b=atgrade([p[:2]-norm[:2,k],p[:2]+norm[:2,k]],.144)
                ang.append(sign*degrees(atan2(b[2]-a[2],2.)))
            car=rng.choice(['Pearl','Slate','SkyBlue','Dena','Oxblood','Zard','Pearl','Dena'])
            scene.place(car,p,ang,maxD=124.);scene.block(p,(2.207,.946),ang[0]);count+=1
    print(count,'parking spaces occupied')
    for x,y in [(-65.02,-9.8),(-82.097,-14.14),(-78.,11.02),(-68.96,26.88)]:
        p=atgrade([x,y],.117)
        m.tube('Metal',p,p+Z*6.42,.074,iron,n=9)
        for d in [-1,1]:
            q=p+d*X*.611+Z*6.28
            m.tube('Metal',p+Z*6.426,q,.037,iron,n=8)
            m.box('Solid',q,(.867,.377,.12),blue)
            m.box('Light',q-.073*Z,(.822,.317,.018),'e6edc2')
        scene.block(p,(.09,.09));scene.light(p+Z*5.832,'eee4cc',344.,8.67)
    m.bake(flags=2,maxD=166.)
def grass(scene,rng):
    un=rng.uniform
    shape=landscaping()
    plots=shapely.get_parts(shape)
    m=Mesh('JoubLawns',scene)
    for p in plots:
        floorface(m,p,'Soil',.174,'9a995d',2.07,chop=3.21)
        boundary=atgrade(arr(p.segmentize(.82).exterior.coords),.159)
        m.pipe('Cement',boundary,.052,'dbd2bc',n=6)
    m.bake(flags=2,maxD=269.)
    # Exclusions include the old service buildings on the west bank.
    homes=unary_union([Polygon(p).buffer(1.69) for p,t in ways.values() if 'building' in t and len(p)>=4 and p[:,0].min()<-57.])
    clear=shape.buffer(-.36).difference(homes)
    shapely.prepare(clear)
    used=[]
    for j in range(7321):
        p=vec(un(-182.,-65.),un(-19.,82.))
        if not shapely.contains_xy(clear,*p):continue
        q=atgrade(p,.161)
        mass=wood.contains(Point(*p)) or p[0]<-122.
        spacing=un(4.1,7.3) if mass else un(4.69,8.91)
        if j<2132 and all(dist(pp-q)>spacing for pp in used):
            used.append(q)
            k=rng.choice(['Chenar','Chenar','Chenar','Chenar','Cedrus','Cypress','Afra'])
            name='Chenar%02d'%rng.randrange(8) if k=='Chenar' else k+str(rng.randrange(3))
            s=un(.68,1.156) if k=='Chenar' else un(.96,1.73)
            scene.place(name,q,un(0,360),[s,s,s*un(.91,1.137)],maxD=257.)
            scene.block(q,(.306,.306))
        elif j%4==0 and (mass or rng.random()<.542):
            name=rng.choice(['Shrub0','Shrub1','Shrub2','BoxRow2','BoxRow1','BoxRow5'])
            scene.place(name,q,un(-180,180),un(.76,1.572),maxD=85.)
        elif j%6==1:scene.place('Bahari%d'%rng.choice([1,0,1,2,3]),q,un(0,360),un(.856,1.58),maxD=73.)
    print('Gardens',len(plots),'trees',len(used),'lawn',round(shape.area))
    # Repeated pools of warm light at each path junction.
    for s in np.arange(5.,reach,13.2):
        for side in [-1,1]:
            p=deck(s,side*(width(s)+.63))
            scene.place('GardenPageLight',p,maxD=113.)
            scene.light(p+1.42*Z,'ffc57c',44.,4.266)
            scene.block(p,(.109,.109))
    for u in paths:
        q=LineString(u)
        for offset in np.arange(2.49,q.length,11.438):
            p=arr(q.interpolate(offset).coords[0]);d=unit(arr(q.interpolate(offset-1.).coords[0])-p)
            x=p+vec(-d[1],d[0])*1.631
            if channel_area(.991).distance(Point(*x))<2.7 or stair.distance(Point(*x))<.971:continue
            h=atgrade(x,.124)
            scene.place('GardenPageLight',h,maxD=108.)
            scene.light(h+1.32*Z,'ffb569',29.,4.23)
            scene.block(h,(.118,.118))
def serve(scene):
    # The downstream end of the playable reach continues under a short service crossing.
    m=Mesh('JoubCross',scene)
    t=0.
    w=width(t)
    p=deck(t)
    with m.at(p,degrees(atan2(*riverCurve(t,1)[::-1]))):
        m.box('Cement',(-1.939,.0,-.219),(3.936,w*2+1.541,.448),'b39c7b')
        m.box('Walk',(-1.946,.0,.018),(3.92,w*2+2.283,.028),'ccc2ad')
        for side in [-1,1]:
            for j in (range(-3,4) if side==1 else []):
                m.tube('Metal',(-3.843,j*1.068,.012),(-3.843,j*1.068,1.134),.061,blue,8)
            for h in ([.21,.45,.71,1.13] if side==1 else []):m.tube('Metal',(-3.843,-3.631,h),(-3.843,3.631,h),.047,blue,8)
            a=vec(-1.6,side*(w+1.12),.0)
            m.tube('PaleStone',a,a+Z*.46,.419,stone,10,r2=.511)
            scene.place('Shrub0',m.point(a+.457*Z),90*side,.711,maxD=61.)
            scene.block(m.point(a),(.447,.45))
    m.bake(flags=2,maxD=133.)
def view():
    shots=[((-42.,57.47,32.77),(-128.,25.,0.),89),
      ((-61.,59.,1.875),(-81.,43.,2.),76),
      ((-62.,22.,1.84),(-77.,6.94,1.46),71),
      (land(6.,0.,1.729),land(29.,.0,1.881),63),
      (land(23.947,.0,1.682),land(9.,.0,1.63),68),
      (land(38.,-.6,1.681),deck(73.,0.)-.451*Z,73)]
    for t,s in [(88.,1),(66.,-1),(26.,1),(46.,1),(46.,-1)]:
        shots.append((deck(t,s*(width(t)+1.47))+Z*1.745,deck(max(.1,t-8.117),0.)-1.261*Z,73))
    shots+= [(deck(36.,0.)+9.54*Z,deck(73.,0.)-.173*Z,76),
        (deck(84.,2.)+7.18*Z,deck(18.,0.)+Z*.741,76),
        (deck(47.,0.)-1.21*Z,deck(80.)-1.311*Z,59),
        (atgrade([-131.,49.],1.758),atgrade([-110.,37.],2.4),69),
        (atgrade([-126.,14.],1.748),atgrade([-115.,.0],2.54),66),
        ((-132.,17.39,124.),(-128.,19.,.0),76)]
    lines=[]
    for p,q,w in shots:
        d=arr(q)-arr(p)
        lines.append(fmt([*p,degrees(atan2(d[1],d[0])),degrees(atan2(d[2],dist(d[:2]))),w,0,'XYZ']))
    (data/'Joub.cameras').write_text('\n'.join(lines)+'\n')
def build():
    scene=Layout('Joub')
    rng=seed('South bank')
    Darband.stream(scene,rng,J,'Vein')
    Darband.fence(scene,J,'LowBanks')
    stairs(scene)
    blacktop(scene,rng)
    import Bearing
    t=Bearing.setdown(scene.lines)
    assert len(t)>64 and abs(t).max()<.005
    serve(scene)
    grass(scene,rng)
    view()
    scene.save()
    path=data/'districts.txt'
    ids=path.read_text(encoding='utf8').split()
    if scene.tag not in ids:path.write_text('\n'.join(ids+[scene.tag])+'\n',encoding='utf8')
if __name__=='__main__':build()
