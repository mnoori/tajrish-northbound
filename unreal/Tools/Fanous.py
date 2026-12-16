"""Valiasr, 35 retail shells. Storefront interiors start at local Y=0.
The exterior has clear headroom and the stall fits within its party walls.
Stock moves out of detail in metres by projected size. All dimensions are
in metres. The visible threshold remains at the original site datum.
"""
from Form import *
from StreetLettering import *
from Letters import window
from Signsmith import script
import Levels
import sys
from embreex import rtcore_scene as rtc
from embreex.mesh_construction import TriangleMesh
from Display import fitout
S='Cabinet';B='Ledger';L='Light';G='ShopGlass';H='RangeLight'
shades=[
    '1e4e50','693827','273139','3f322c','e2942f','242823','6a4229','732e2b',
    '35221d','2d4040','505052','414a49','592220','715336','7f775d','313741',
    '274241','462b33','463934','703932','303130','693520','1c2430','513931',
    '284330','733331','4f504f','402d24','2f4d3a','68432a','6b5745','57312a',
    '546166','4b4342','2c4144']
gold='ceab67';iron='403b38';oak='825333'
# A separate projecting display on a portion of the frontage line.
blades={0,1,2,4,5,6,8,9,10,12,14,15,16,17,19,21,22,24,26,27,29,31,33}
canopies={0,1,2,4,5,6,8,10,12,13,14,16,17,18,20,21,23,24,25,28,29,32}
heavy={6,8,12,16,19,20,26,28,29,31}
def lamp(m,p,col='ffdb97',r=.064,hi=True):
    m.tube(B,p,p-Z*.043,r*1.34,iron,12 if hi else 6,r*1.172)
    m.disc(L,p-Z*.044,r,col,-Z,16 if hi else 6)
def disc(m,mat,p,right,r,uv,col=W,n=24):
    # Shop rects are drawn from the street, looking toward positive Y.
    # Use the same readable screen-right vector on a roundel.
    v=ring(n)[:-1,:2]
    q=p+(v[:,0:1]*right+v[:,1:2]*Z)*r
    a,b,w,h=uv
    f=np.column_stack([np.zeros(n-2),np.arange(1,n-1),np.arange(2,n)])
    m.raw(mat,q,f,col,unit(np.cross(right,Z)),(v*[.5,-.5]+.5)*[w,h]+[a,b])
def blade(m,j,near,far):
    # Double-sided steel lightbox/bracket. The two faces read correctly
    # whether you approach from uphill or downhill. Looking along -X
    # from the +X side means screen right is -Y in Unreal.
    h=3.204+.077*(j%5)
    side=1 if j%4 in [0,3] else -1
    x=2.473*side
    p=vec(x,-1.037,h)
    trim=gold if j%3==1 else iron
    ringcase=j%2==0
    if j in canopies:
        h+=.178;p[2]=h
    if not far:
        m.box(B,(x,-.301,h),(.11,.158,.627),trim)
        for a in [-.184,.184]:
            m.tube(B,(x,-.314,h+a),(x,-.857,h+a),.027,trim,7)
        if near:
            m.pipe(B,[vec(x-.016,-.34,h-.076),vec(x-.053,-.488,h-.149),vec(x-.044,-.718,h-.094)],.008,'1b1917',6)
            for a in [-.279,.279]:m.disc(B,(x,-.387,h+a),.018,'cbccc4',-Y,7)
    if ringcase:
        m.tube(B,p-X*.071,p+X*.071,.384,trim,32 if near else 14,caps=False)
        for k in (-1.,1.):
            disc(m,H,p+X*.073*k,-Y*k,.371,lozenge(j),opacity(W,.861),36 if near else 14)
            if near:m.hoop(B,p+X*.073*k,.375,.013,trim,X,36,6)
    else:
        m.box(B,p,(.156,.724,.724),trim)
        for k in (-1.,1.):
            m.rect(H,p+X*.079*k,.692,.692,opacity(W,.746),lozenge(j),right=-Y*k)
            if near:
                for a in (-.344,.344):
                    for b in (-.344,.344):
                        m.disc(B,p+X*(.082*k)+Y*a+Z*b,.009,'bdb9ae',X*k,6)
def marquee(m,j,rng,near,far):
    typ=facing[j]
    isBeam=j in heavy
    name,eng,back,ink,mark=records[j]
    metal=shades[j]
    cap=gold if j%5 in [0,3] else metal
    deep=.301 if isBeam else .196+.016*(j%5)
    h=3.61+.054*((j%3)-1)
    tall=1.028+.116*(j%2)
    m.box(B,(0,-.039,h),(5.609,(deep-.039)*2,tall),metal)
    # Trim catches grazing sun on the frame. Recessed light boxes sit
    # between brass rails on the older shopfronts.
    if isBeam:
        for i in range(7 if near else 1):
            n=7 if near else 1
            tint0=tone(metal,.88+.21*(.5+.5*sin(i*1.62+j))) if typ!=0 else tone('77432b',.9+.19*sin(i*1.52+j))
            m.box('Wood' if typ!=1 else S,(0,-deep-.041,h+(i+.5-n*.5)*tall/n),(5.596,.089,tall/n-.004),tint0)
        text=notes[j][0] if j in (6,8,26,29,31) else name
        callig=j in [6,12,16,19,29]
        front=vec(.0,-deep-.155,h+.025)
        letter=ink if j not in (19,26) else 'f5ddb1'
        script(m,text,front,4.17,.819,letter,right=-X,mat='Sign',depth=.052 if not far else .0,
               style='NotoNastaliqUrdu' if callig else 'Vazirmatn',weight=653 if callig else 822,
               detail=3 if near else 2,wall='603416')
        if near:
            for x in [-2.549,2.549]:
                for z in [-.399,.399]:m.disc(B,(x,-deep-.094,h+z),.014,cap,-Y,8)
    else:
        m.rect(H,(0,-deep-.019,h),5.534,tall-.075,opacity(W,.417 if j in [3,10,11,15,21,30] else .624),banner(j),right=-X)
    if not far:
        for dz in [-.5,.5]:
            m.box(B,(0,-deep-.027,h+dz*tall),(5.604,.071,.047),cap)
        if j%3==0:
            m.box(L,(0,-deep-.011,h-tall*.5-.029),(5.487,.031,.021),'ffd79e84')
        if j%5 in [1,2,4]:
            for x in (-1.811,0,1.811):
                p=vec(x,-.86,4.187)
                m.tube(B,(x,-.342,4.149),p,.021,iron,6)
                m.box(B,p,(.232,.116,.101),'282b2c',(0,0,-9))
                m.box(L,p-Z*.055,(.202,.086,.013),'ffefc4cc',(0,0,-9))
    if j in blades:blade(m,j,near,far)
def valance(m,j,rng,near,far):
    # Fixed deep eaves over bars, folding canvas over fruit and pastry shops.
    if j not in canopies:
        if far:return
        if j%4 in [2,3]:
            for i in range(4):
                m.box(B,(0,-.317,2.74+.071*i),(5.52,.557,.043),shades[j])
        else:
            m.box(S,(0,-.251,2.933),(5.513,.671,.111),shades[j])
            for x in [-1.885,-.637,.637,1.885]:lamp(m,vec(x,-.421,2.889),'ffdcade8',.069,near)
        return
    fixed=j in {5,6,8,13,16,19,20,21,29}
    x0=2.727
    hue=shades[j] if j%2 else records[j][2]
    if j in (0,12,24):hue=['903c35','b03427','5f3423'][j//12]
    if j==2:hue='1b4a4a'
    alt='dfcda3' if j in [1,4,10,14,17,18,23,25,28] else hue
    front=1.58-.097*(j%5) if not fixed else .83+.131*(j%4)
    H=2.945 if fixed else 2.51+.052*(j%4)
    count=(13+2*(j%4)) if not fixed else 7
    if fixed:
        m.box(S,(0,-front*.5,H),(5.536,front,.105),hue)
        m.box(B,(0,-front,H+.003),(5.571,.073,.141),iron)
        m.box(L,(0,.036-front,H-.066),(5.326,.064,.018),'ffdea1ac')
        if not far:
            for x in [-2.203,-1.125,0.,1.125,2.203]:
                lamp(m,vec(x,.31-front,H-.061),'fae3b8',.061,near)
    else:
        n=5 if near else 2
        for i in range(count):
            a,b=-x0+2*x0*i/count,-x0+2*x0*(i+1)/count
            shade=alt if i%2 else hue
            t,x=np.meshgrid(np.linspace(.0,1.,n+1),np.linspace(a,b,n+1),indexing='ij')
            y=-.201-(front-.201)*t; u=(x-a)/(b-a)
            z=3.074+(H-3.074)*t-.036*np.sin(pi*t)*(.533+.467*np.sin(pi*u))
            m.grid('Silk',np.stack([x,y,z],axis=2),tone(shade,.955+.041*np.sinh(.992*u)))
            drop=.118+.048*np.sin(pi*u[0])
            points=np.stack([x[0],y[-1],z[-1]],axis=-1)
            m.grid('Silk',[points,points-Z*drop[:,None]],tone(shade,.979))
            if near:
                m.pipe(B,points-Z*drop[:,None]-Y*.005,.0043,'c5ac82',4)
        if near:
            for side in (-1.,1.):
                m.pipe(B,[vec(side*2.663,-.17,2.642),vec(side*2.578,-.912,2.723),vec(side*2.629,.084-front,H-.002)],.022,iron,6)
    if far:return
    # Different lamps on a sagging cable. Neutrals and warm bulbs side by side.
    if not fixed:
        m.tube(B,(-x0,.043-front,H-.017),(x0,.043-front,H-.017),.024,'84725d',6)
        if j in {0,1,12,24,25,28}:
            cable=lambda x:vec(x,.211-front,H-.131+.0111*x*x)
            m.pipe(B,[cable(x) for x in np.linspace(-x0,x0,17)],.0072,'252b2b',5)
            for t,x in enumerate(np.linspace(-2.378,2.378,7)):
                p=cable(x)
                m.tube(B,p,p-Z*.067,.023,iron,6)
                m.ball(L,p-Z*.111,(.055,.055,.071),'fff8df' if t%3 else 'ffdfae',n=14 if near else 7,v=9 if near else 4)
def glazing(m,j,rng,near,far):
    typ=facing[j]; metal=shades[j]
    # Roller shutters allow the corner to stay occupied outside opening hours.
    if j>=32:
        tint1=['858a89','706c68','839690'][j-32]
        m.box('Shutter',(0,.082,1.61),(5.417,.091,2.737),tint1)
        for x in [-2.712,2.712]:m.box(B,(x,.021,1.623),(.096,.122,2.831),metal)
        m.box(B,(0,-.013,.328),(5.47,.102,.114),'80837b')
        if near:
            for x in [-2.213,2.213]:
                m.box(B,(x,-.037,.418),(.112,.064,.211),iron)
                m.hoop(B,(x,-.112,.383),.057,.012,'ceb697',Y,14,5)
                m.box(B,(x,-.116,.364),(.094,.042,.07),gold)
            for x in [-1.194,1.194]:
                m.pipe(B,[vec(x-.097,.02,.708),vec(x-.097,-.04,.681),vec(x+.097,-.04,.681),vec(x+.097,.02,.708)],.014,'d0cbc4',6)
            m.rect(H,(.046,.018,1.744),.63,.156,opacity(W,.06),ticket(j),right=-X)
        return
    category=interior[j]
    code='Vitrine%d'%(category//4)
    u,v,w,h=window(category%4)
    # Set the wall ahead of the narrowest adjacent apartment's solid base.
    # Small tangent offsets add physical return on the sides of the recess.
    m.box(S,(0,.031,3.057),(5.586,.121,.26),metal)
    m.box(S,(0,.671,2.982),(5.57,1.318,.124),'dbc5a6')
    m.box('Cement',(0,1.28,1.671),(5.556,.116,2.81),'514333')
    A=1.083+.038*(j%3)
    m.rect(code,(0,A,1.588),5.473,2.704,opacity(W,.79+.061*(j%4)),(u,v,w,h),right=-X)
    for side in [-1.,1.]:
        x=2.748*side
        m.box(S,(x,.534,1.61),(.071,1.23,2.75),['867459','652d20','826a51'][j%3])
        if not far:
            # Thin inset mirror strips beside the return carry the edge colors of the room.
            edge=u if side==1 else u+w
            m.rect(code,(side*2.703,.711,1.597),.92,2.624,opacity('c5b5a7',.43),(edge,v,side*.068,h),right=side*Y)
        m.box(B,(side*2.738,-.033,1.61),(.123,.191,2.811),metal)
    # A choice of offset doors, brass rails, open counter, or a full-width glazing head.
    direction=1 if j%3!=1 else -1
    center=(-1.38 if typ in [0,3] else -1.735 if typ==4 else -1.173)*direction
    width=[1.056,1.122,1.097,1.219,1.046][typ]
    lo,hi=center-.5*width,center+.5*width
    extent=2.683
    fixed=1 if j in [0,4,12,24,28] else 0
    retailSide=1 if center<0 else -1
    start=hi if center<0 else -extent
    end=extent if center<0 else lo
    mid=(end+start)*.5
    w0=end-start
    jamb=[-extent,lo,hi,extent]
    if typ==0:jamb+=[mid]
    if typ in (1,2):jamb+=[start+w0/3.,end-w0/3.]
    jamb=sorted(jamb)
    z0=.29 if typ in [0,2,4] else .476
    m.box(S,(0,.012,(z0+.217)*.5),(5.387,.13,z0-.189),metal)
    if z0>.305:
        m.box(B,(0,-.067,.352),(5.329,.074,.163),metal)
    if fixed:
        m.box(S,(mid,.096,.721),(w0,.367,.927),shades[j])
        m.box('PaleStone',(mid,-.007,1.213),(w0,.499,.076),'ebd9b6')
        if not far:
            for x in np.linspace(start+.058,end-.058,20):
                m.box(B,(x,-.098,.699),(.017,.026,.727),gold if j==4 else '825735')
    if near:
        for x in (-2.167,-1.067,.003,1.116,2.136):
            lamp(m,vec(x,.326,2.911),'ffe6bd',.067,near)
    if not far:
        m.box(L,(0,.104,2.865),(5.267,.051,.028),'ffd69daa')
    for x in jamb:
        m.box(B,(x,-.021,1.644),(.068,.097,2.72),metal)
        if near:m.box(B,(x-.027,-.073,1.63),(.012,.014,2.695),gold if j%3==0 else '928575')
    for z in [z0,2.574,2.923]:m.box(B,(0,-.012,z),(5.426,.133,.064),metal)
    if far:
        m.rect(G,(0,.015,1.598),5.393,2.592,opacity(W,.275),right=-X)
        return
    for l,h in zip(jamb,jamb[1:]):
        if l==lo:continue
        v0=1.248 if fixed and start-.001<l and end+.001>h else z0
        m.rect(G,((l+h)*.5,.017,(2.551+v0)*.5),h-l-.024,2.551-v0,opacity(W,.114 if fixed else .193+.067*(j%4)),right=-X)
    m.rect(G,(0,.032,2.748),5.328,.34,'ffffffc0',right=-X)
    m.rect(G,(center,-.021,1.383),width-.04,2.151,opacity(W,.372),right=-X)
    for x in [lo+.057,hi-.057]:m.box(B,(x,-.065,1.428),(.037,.076,2.323),gold if j%3==1 else metal)
    for z in [.37,2.471]:m.box(B,(center,-.071,z),(width-.091,.059,.129),metal)
    handle=center+(width*.5-.184)*direction
    hc=gold if j%3 else 'c6c2b5'
    m.tube(B,(handle,-.159,1.026),(handle,-.159,1.778),.023,hc,18 if near else 8)
    for z in (1.094,1.691):
        m.tube(B,(handle,-.166,z),(handle,-.038,z),.023,hc,7)
        m.tube(B,(handle,-.093,z),(handle,-.058,z),.047,hc,16 if near else 7)
    if near:
        # Flexible anti-slip mat on the landing. The pile is a millimetre above the brass nosing.
        m.box('Rubber',(center,-.319,.263),(width+.081,.451,.012),'383635')
        for x in np.linspace(lo+.008,hi-.008,19):m.box(S,(x,-.318,.269),(.026,.435,.003),'444047')
        for a in (1.,-1.):
            m.box(B,(center+a*(width*.5-.168),-.109,.359),(.024,.015,.03),iron)
    if j%3!=0 or fixed:
        with m.at(vec(center,-.039,2.093 if j%2==0 else 1.819),r=(0.,rng.uniform(-3.688,3.688),0.)):
            m.rect(H,O,.691,.172,opacity(W,.077),note(j),right=-X)
            if near:
                for side in (-1,1):m.rect(S,(side*.282,-.002,.079),.08,.021,'ebe7d6',right=-X)
    if near:
        # Modelled side plate and an imperfectly routed cable.
        x=2.545*(-1 if j%2==0 else 1)
        m.box(B,(x,-.073,2.682),(.249,.057,.139),'a7b1b1')
        m.rect(H,(x,-.103,2.682),.243,.128,opacity(W,.06),door(j),right=-X)
        m.pipe(B,[vec(x,-.114,2.949),vec(x*.891,-.121,2.921),vec(x*.861,-.113,2.801),vec(x*.864,-.102,2.57)],.007,'282724',5)
    fitout(m,j,category,start,end,near,fixed)
def access(pieces,quality=30):
    # Tangent-space hemisphere integration. The fixed sky fill would otherwise
    # illuminate the underside of shelves and the recessed base of every object.
    # Use short rays for local visibility, leave changes in sunlight to UE.
    solids=[(v,ix) for k,v,r,ix in pieces if k not in (H,G,L,'Glass','Light','Shadow','Sign') and not k.startswith('Vitrine')]
    if not solids:return
    sizes=[len(v) for v,ix in solids]
    offsets=np.cumsum([0]+sizes)[:-1]
    p=np.concatenate([v['p'] for v,ix in solids])
    n=unit(np.concatenate([v['n'] for v,ix in solids]))
    f=np.concatenate([ix.reshape(-1,3)+o for (v,ix),o in zip(solids,offsets)])
    scene=rtc.EmbreeScene()
    geo=TriangleMesh(scene,np.float32(p),np.int32(f))
    t=unit(np.cross(n,np.where(abs(n[:,2:3])<.83,Z,X)))
    b=unit(np.cross(n,t))
    origin=np.float32(p+.0019*n)
    occ=np.zeros(len(p))
    phase=np.remainder(p[:,0]*16.382+p[:,1]*6.78+p[:,2]*11.443,tau)[:,None]
    for i in range(quality):
        u=(i+.55)/quality
        a=phase+i*2.39996323
        ray=n*np.sqrt(1.-u)+(t*np.cos(a)+b*np.sin(a))*np.sqrt(u)
        hit=scene.run(origin,np.float32(ray),output=1)
        r=np.abs(hit['tfar'])
        occ+=np.where((hit['geomID']>=0)&(r<.721),np.exp(-r*5.78),0.)
    weight=np.clip(1.-.736*occ/quality,.462,1.)
    for (v,ix),o in zip(solids,offsets):
        v['c'][:,:3]=np.maximum(1.,np.rint(v['c'][:,:3].astype(float)*weight[o:o+len(v),None]**.592))
def store(j,level=0):
    name='Dokan%02d'%j
    m=Mesh(name)
    near=level==0;far=level==2
    rng=seed('Tehran'+str(j))
    # A shallow riser bridges sloping pavement and the level shop.
    m.box('Stone',(0,.117,.068),(5.61,1.52,.373),'d6cabc')
    m.box('Cement',(0,-.689,-.04),(5.59,.37,.41),'b4aba0')
    m.box('Pavers',(0,-.98,-.128),(5.577,.31,.385),'aaa894')
    m.box(B,(.0,-.585,.256),(5.609,.1,.014),'a39479')
    if near:
        for i in range(6):
            m.box(B,(0,-.767+i*.013,.167),(5.591,.006,.005),'73675e')
        for x in np.linspace(-2.611,2.555,8):
            m.disc(B,(x,-.577,.265),.006,'38302b',Z,7)
    glazing(m,j,rng,near,far)
    marquee(m,j,rng,near,far)
    valance(m,j,rng,near,far)
    return m
def assemble(j):
    name='Dokan%02d'%j
    assembly=[]
    for level in range(3):
        m=store(j,level)
        parts=[(key,v,None,f.ravel()) for key,v,f in m.flat()]
        if level<2:access(parts,32 if level==0 else 17)
        if level==0:
            # Write the authored input with the same vertex weights as LOD0.
            import struct
            b=bytearray(struct.pack('<II',0x34314a54,len(parts)))
            for k,v,r,f in parts:
                b+=struct.pack('<III',len(k),len(v),len(f))+k.encode('ascii')+v.tobytes()+f.tobytes()
            (cache/(name+'.tj')).write_bytes(b)
        assembly.append(parts)
    Levels.publish(name,assembly,[1.,.244,.071])
    return sum(len(ix)//3 for k,v,r,ix in assembly[0])
def kit(rows):
    return sum(assemble(j) for j in rows)
if __name__=='__main__':print('Total',kit(map(int,sys.argv[1:]) if len(sys.argv)>1 else range(35)))
