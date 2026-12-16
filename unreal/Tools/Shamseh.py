"""Laleh's fitted saffron jacket, shoulder inset and brocade.
All positions are in the rest frame in metres. At runtime the brocade
follows barycentric skin weights on the same cloth as the sleeve head.
"""
from Dressmaker import *
from scipy.interpolate import PchipInterpolator
from scipy.sparse.csgraph import connected_components
from scipy.sparse import csr_matrix

def main_panel(stage):
    # The lapels, teeth of the zipper, pockets and hand-rolled edges are
    # already separate geometry. Split out only the large, sewn shell.
    _,v,r,f=stage
    t=f.reshape(-1,3)
    idx=np.unique(v['p'],axis=0,return_inverse=True)[1].ravel()
    s=idx[t]
    cc=connected_components(csr_matrix((np.ones(s.size),(s.ravel(),np.roll(s,-1,axis=1).ravel())),
        shape=(idx.max()+1,)*2),directed=False)[1][idx]
    main=cc==np.argmax(np.bincount(cc))
    assert np.all(main[t[:,0]]==main[t[:,1]])
    def part(mask):
        ids,tt=np.unique(t[mask],return_inverse=True)
        return ('Jacket',v[ids].copy(),r[ids].copy(),tt.astype(np.int32).ravel())
    return part(main[t[:,0]]),part(~main[t[:,0]])

def drape(shell,rest):
    _,v,r,f=shell
    tri=f.reshape(-1,3)
    labels,metric=blocks('sunrise',v,tri)
    v,r,t,_,uv=refine(v,r,tri,labels,metric,2)
    idx=np.unique(v['p'],axis=0,return_inverse=True)[1].ravel()
    ease_corners(v,t)
    p=np.float64(v['p']);x,y,z=p.T.copy()
    u=abs(y);s=np.sign(y+.000015)
    n=unit(arr(v['n']))
    arm=smooth((r[:,0]-.023)/.747)
    turns=np.arctan2(n[:,1]*s,n[:,0])
    # The sleeve crown turns at an angle to the grain, and is gathered
    # into a slightly shorter shoulder. Small ridges fan from the seam ends.
    dd=1.421-z
    swing=turns+.177*s-.61*dd+.13*np.cos(17.*dd+s)
    upper=gauss((dd-.041)/.117)*smooth((u-.097)/.088)
    pucker=.00226*np.sin(8.*swing+.92*s)+.00128*np.cos(14.*swing+dd*13.)
    # Sleeve compression is greatest above and below the fold of the elbow.
    elbow=z-1.141
    tucks=elbow+.016*np.cos(2.*turns+.72)+.012*np.sin(3.*turns+1.6*s)+.077*x
    fold=.00316*np.sin(126.*tucks+1.33*s)+.00152*np.sin(214.*tucks-.313*s)
    roll=.00265*np.sin(7.*swing-.34*s)+.00197*np.cos(4.*swing-.46*s)
    belt=z-1.014+.041*x+u*.157+.018*np.sin(13.*x-8.6*u+s)
    flex=.681*gauss((z-1.177)/.201)+.212*gauss((z-1.345)/.074)
    soft=.00172*np.sin(103.*belt+1.57*s)+.00115*np.sin(146.*belt)
    seam=u-.146-.012*smooth((z-1.365)/.102)
    stamp=gauss((z-1.384)/.126)*(.67+.33*smooth((z-1.394)/.074))
    tuck=.00344*gauss((seam+.011)/.0079)-.00361*gauss((seam-.0004)/.0067)
    # Slip folds under the seam, running obliquely across the upper chest.
    trace=dd+.034*np.cos(18.7*u+.07*s)+.047*u
    draw=.00231*gauss((trace-.012)/.014)-.00271*gauss((trace-.032)/.014)
    pleat=.00411*gauss((trace-.106)/.019)-.00391*gauss((trace-.089)/.017)
    field=upper*pucker+arm*(fold*gauss((elbow+.007)/.111)+roll*gauss((z-1.205)/.239))+.00068*arm
    field+=tuck*stamp+upper*(draw+pleat)*(.387+.613*smooth((x+.071)/.121))
    field+=flex*soft*(1.-.88*arm)
    field*=smooth((z-.887)/.082)*smooth((u-.078)/.052)
    # Preserve pocket fit. Leave the zipper and inner facings undisturbed.
    field*=1.-.936*smooth((x-.091)/.049)*(1.-arm)*smooth((1.302-z)/.093)
    moved=p+n*field[:,None]
    reps=np.maximum(1,np.bincount(idx))
    for j in range(3):p[:,j]=(np.bincount(idx,weights=moved[:,j])/reps)[idx]
    v['p']=p
    new=normals3(p,t)
    keep=smooth((abs((new*n).sum(1))-.274)/.447)
    new*=np.sign((new*n).sum(1)+.00001)[:,None]
    v['n']=unit(lerp(n,new,(keep*.92)[:,None]))
    # The woven scan uses real-world metres, in contrast to the atlas
    # coordinates of the original garment. A minimal warm dye.
    v['uv']=uv*.861
    top=('Thread_Summer',v,r,t.ravel())
    shade=access(top,rest,34)
    rim=(1.-.17*gauss(seam/.006)*stamp)*(1.-.165*smooth((.972-z)/.065)*arm)
    shade=(.12+.88*shade)*rim
    shade*=1.+np.clip(19.*field,-.14,.088)
    grain=(.013*np.sin(237.*z-81.*u)+.011*np.sin(528.*u-311.*z)+.01*np.sin(738.*x+278.*z))
    v['c']=tone('e79943',shade*(1.+grain),20)
    print('Shell',len(t),'triangles,',round(np.min(shade),3),round(np.max(shade),3),'light',flush=True)
    return top

class Loom:
    def __init__(self,shell):
        _,self.v,self.r,f=shell
        self.t=f.reshape(-1,3)
        self.model=rtc.EmbreeScene()
        self.mesh=TriangleMesh(self.model,np.array(self.v['p'],dtype='f4',order='C'),np.ascontiguousarray(self.t,dtype='i4'))
        self.parts=[];self.gaps=0;self.cover=0
    def cast(self,p,w):
        w=np.broadcast_to(unit(w),p.shape)
        src=np.ascontiguousarray(p,dtype='f4')
        hits=self.model.run(src,np.array(w,dtype='f4',order='C'),output=1)
        found=hits['geomID']>=0
        self.gaps+=np.sum(~found);self.cover+=len(found)
        ids=self.t[np.maximum(0,hits['primID'])]
        weight=np.stack((1.-hits['u']-hits['v'],hits['u'],hits['v']),axis=1)
        weight[~found]=[1,0,0]
        def projected(field):return np.einsum('ij,ijk->ik',weight,field[ids])
        vertex=projected(self.v['p'])
        normal=unit(projected(self.v['n']))
        side=np.where((normal*w).sum(1)>0.,-1.,1.)
        normal*=side[:,None]
        rig=projected(self.r)
        # Bending centres are constant over a sleeve, never interpolate with the torso.
        pivot=np.argmax(self.r[ids,0]+weight*.0001,axis=1)
        idx=ids[np.arange(len(p)),pivot]
        rig[:,6:]=self.r[idx,6:]
        return vertex,normal,rig,found
    def satin(self,origins,direction,thread,rad,stand=None,spacing=0.,sides=6,key='Tailor'):
        p,n,r,ok=self.cast(origins,direction)
        h=rad*.76 if stand is None else stand
        top=p+n*np.asarray(h).reshape(-1,1)
        tangent=unit(np.gradient(top,axis=0))
        binormal=unit(np.cross(n,tangent))
        normal=unit(np.cross(tangent,binormal))
        a=(np.arange(sides)*2.*pi/sides)[None,:,None]
        face=normal[:,None]*np.cos(a)+binormal[:,None]*np.sin(a)
        v=np.empty((len(p),sides),dtype=dt)
        v['p']=top[:,None]+face*np.broadcast_to(np.asarray(rad),(len(p),))[:,None,None]
        v['n']=face
        shade=(.942+.068*np.cos(a[:,:,0]+.12))*(.974+.026*np.cos(np.arange(len(p))*.73))[:,None]
        v['c']=tone(thread,shade)
        span=np.r_[0.,np.cumsum(dist(np.diff(top,axis=0)))]
        v['uv']=texgrid(np.arange(sides)*.001,span)
        idx=np.arange(v.size).reshape(v.shape)
        o=np.roll(idx,-1,axis=1)
        tris=np.stack([idx[:-1],idx[1:],o[:-1],o[:-1],idx[1:],o[1:]],-1)
        together=ok[1:] & ok[:-1] & (np.diff(span)<.012)
        if spacing:together&=(np.mod(span[:-1],spacing)<.693*spacing)
        f=tris[together].ravel().astype('i4')
        if len(f):self.parts.append((key,v.ravel(),np.repeat(r,sides,axis=0),f))
    def shoulders(self):
        for s in [-1,1]:
            a=np.linspace(-.878,pi+.806,496)
            outward=np.column_stack((np.cos(a),0.*a,np.sin(a)))
            for d,tone0,mm,depth,gap in [(.0,'a55a24',1.26,.4,0.),(-.0025,'ffbb5c',1.08,.46,0.),
                                           (-.0063,'ffda94',.43,.31,.0049),(.0052,'bd6029',.49,.23,.0052)]:
                line=vec(.0041,s*(.146+d),1.335)+.264*outward
                line[:,1]+=s*(.0136*smooth((np.sin(a)-.51)*2.04)+.004*np.cos(2.*a+.34)
                               +.024*smooth((-np.sin(a)-.086)/.75))
                # Curve around the lower armhole and gradually bury each thread.
                under=smooth((-.497-np.sin(a))/.211)
                self.satin(line,-outward,tone0,mm*.001*(1.-.791*under),depth*.001*(1.-2.31*under),gap)
            for d,color,rad,gap in [(0.,'a95125',.00104,0.),(.005,'ffbf64',.00053,.005)]:
                t=np.linspace(.091,.155,78)
                line=np.column_stack([-.011+np.sin(14.86*t)*.023+d,s*t,t*.0+1.554])
                self.satin(line,-Z,color,rad,.00047,gap)
    def rosette(self):
        # The two birds cross a double sun in a six-centimetre sleeve motif.
        # Build in the plane tangent to the upper sleeve, then drape every
        # individual element on the raised warp. No image decal.
        outward=unit(vec(.738,-.676,.083))
        right=unit(np.cross(outward,Z));up=unit(np.cross(right,outward))
        origin=vec(.047,-.195,1.353)+outward*.143
        indigo='17424c';teal='176e72';light='81ceba';ivory='ffe3a1'
        rose='ad3e20';copper='a35b27';gold='fbca67'
        def strand(uv,col,r,h=1.2,metal=False):
            axis=origin+(uv*.001)@arr([right,up])
            self.satin(axis,-outward,col,np.asarray(r)*.001,h*.001,key='Earring' if metal else 'Tailor')
        def line(points,col,w,h=1.2,tip=.5):
            by=np.linspace(.0,1.,len(points))
            ts=np.linspace(.0,1.,19)
            path=PchipInterpolator(by,arr(points))(ts)
            strand(path,col,w*(tip+(1.-tip)*np.sin(ts*pi)**.74),h)
        def arc(c,rad,color,w,h=1.2,cut=(0.,2*pi),metal=False):
            a=np.linspace(*cut,55)
            strand(arr(c)+rad*np.stack([np.cos(a),np.sin(a)],-1),color,w,h,metal)
        for c,rad in [([-4.76,5.92],6.99),([8.,10.],3.42)]:
            for r0 in np.arange(.48,rad,.92):arc(c,r0,rose,.691,.787)
            arc(c,rad,indigo,.588,1.12)
            arc(c,rad-.916,ivory,.349,1.186,metal=True)
            for phi in np.arange(12)*pi/6.:
                dr=arr([cos(phi),sin(phi)])
                uv=c+np.linspace(rad+1.69,rad+4.31,6)[:,None]*dr
                strand(uv,copper,.467,.84)
        # Nested barbs around a stylised pair of Persian swifts.
        for dx,dy,mag in [(0.,-1.,1.),(3.,19.,.54)]:
            t=np.linspace(.0,1.,20)
            for s in (-1.,1.):
                base=arr([[0.,.0],[3.4,2.7],[8.8,4.7],[14.9,4.7],[21.,2.1]])
                for j in range(4):
                    q=base.copy()
                    q[:,1]-=j*arr([.62,.81,.848,.546,.081])
                    q[:,0]*=s;q[:,1]+=q[:,0]*.184
                    q=q*mag+arr([dx,dy])
                    line(q,[indigo,teal,indigo,light][j],(.93 if j<3 else .391)*mag,1.76+j*.053,.15)
            line([[dx+mag*1.31,dy+mag*1.247],[dx,dy],[dx-mag*2.,dy-mag*4.1]],
                  indigo,1.591*mag,2.09,.23)
        for j,col in enumerate([teal,indigo,light,teal,ivory]):
            line([[-19.,-6.-j*.833],[-11.,-5.2-j*1.181],[-3.,-7.-j*1.307],
                  [9.,-10.34-j*1.202],[16.,-8.74-j*.636],[21.,-7.-j*.27]],col,.792,1.21+j*.046,.068)
        for s in [-1.,1.]:
            line([[0.,-23.],[6.*s,-22.2],[14.*s,-19.],[20.*s,-13.],[23.*s,-4.],[23.*s,.51]],teal,.718)
            for j in range(5):
                phi=j*.279+.181
                a=np.linspace(0.,1.,10)
                foot=arr([s*23*sin(phi),-23*cos(phi)])
                outward1=arr([s*sin(phi),-cos(phi)])
                tangent=arr([s*cos(phi),sin(phi)])
                leaf=foot+3.165*outward1*a[:,None]+5.*tangent*a[:,None]
                strand(leaf,[indigo,ivory,teal,rose,indigo][j],.097+1.10*np.sin(pi*a),1.125)
        arc([0,-22.9],1.291,rose,.88)
        arc([0,-22.9],.556,gold,.62,1.719,metal=True)
        arc([.0,.0],26.35,copper,.417,.931,(-.28,pi+.3))
        arc([.0,.0],27.45,ivory,.412,1.,(.26,pi-.23))
    def result(self):
        self.shoulders();self.rosette()
        print('Embroidered stitches:',self.cover,'rays,',self.gaps,'seam misses.')
        assert not self.gaps
        return self.parts

def underlayer(parts):
    # A warm off-white jersey with a narrow, folded binding, visible between
    # the pressed lapels. Preserve the V at the clavicle and the belt tuck.
    from scipy.ndimage import gaussian_filter1d
    key,v,r,f=next(item for item in parts if item[0]=='Woven')
    body=[item for item in parts if item[0]!='Woven']
    n=64*41
    t=f.reshape(-1,3)
    front=t[t[:,0]<n]
    assert len(front)==2*63*40 and np.max(front)==n-1
    trim=t[t[:,0]>=n]
    assert trim.min()>=n
    body.append((key,v[n:].copy(),r[n:].copy(),(trim-n).ravel()))
    raw=v[:n].copy();q=np.float64(raw['p']).reshape(64,41,3)
    base=q[:,:,0].copy()
    gentle=gaussian_filter1d(gaussian_filter1d(base,2.54,axis=1),2.06,axis=0)
    # Remove the rigid horizontal break across the garment. Tension comes
    # from the trouser waistband and from the tapered sides of the opening.
    q[:,:,0]=lerp(base,gentle,.731)
    q[-1,:,0]=base[-1];q[0,:,0]=base[0]
    raw['p']=q.reshape(-1,3)
    knit,rig,tri,_,uv=refine(raw,r[:n],front,np.zeros(n,int),raw['uv'],1)
    x,y,z=np.float64(knit['p']).T.copy()
    h=z-1.008
    under=1.34+abs(y)*1.006-z
    field=.00273*np.sin(103.*(h+.29*y-.234*y*y)+.481)*gauss((h-.098)/.07)
    # A few small, interrupted diagonal folds break up as they approach
    # the neckline. The free section between them has very low curvature.
    def crease(path,depth,length=1.,w=.011):
        return depth*length*(gauss((path-.006)/w)-.794*gauss((path+.004)/w))
    field+=crease(h-.192-.337*y-.009*np.sin(y*61.),.00426,gauss((y+.012)/.073),.016)
    field+=crease(h-.146+.171*y+.007*np.sin(27.*y),.00214,gauss((y-.043)/.047))
    field+=crease(y+.039+.131*h-.0057*np.cos(33.*h),.00194,gauss((h-.213)/.115),.009)
    field+=crease(y-.037+.007*np.sin(h*18.),.0021,gauss((h-.293)/.164),.018)
    field+=crease(y+.061+.007*np.sin(h*26.),.00222,gauss((h-.238)/.176),.014)
    field+=crease(y-.023+.118*h+.004*np.cos(h*37.),.00183,gauss((h-.21)/.08),.026)
    field+=.00214*np.sin(y*55.+h*63.)*gauss((h-.041)/.072)
    field*=smooth((.097-abs(y))/.079)*smooth((under-.007)/.063)*smooth((h+.022)/.033)
    # Binding pressed into the shirt under the stitch line.
    field+=.00096*gauss((under-.005)/.0028)-.00089*gauss((under-.011)/.0022)
    knit['p'][:,0]+=field
    knit['uv']=uv*.76
    knit['n']=normals3(knit['p'],tri)
    assert np.median(knit['n'][:,0])>.54
    top=('Thread_Jersey',knit,rig,tri.ravel())
    occlusion=access(top,body,56)
    # Add the broad shadow of the two lapel turns. Keep jersey ivory even
    # under the amber shop lights.
    shade=.51+.49*occlusion
    shade*=1.-.136*smooth((abs(y)-.017)/.071)
    shade*=1.-.193*gauss((under-.0091)/.002)-.071*gauss((under-.003)/.002)
    shade*=1.+field*19.
    knit['c']=tone('efe7d6',shade,202)
    print('Jersey',len(tri),'triangles, front mean',round(shade.mean(),3))
    body.append(top)
    return body

def tailor(sections):
    jacket=next(q for q in sections if q[0]=='Jacket')
    if not any(q[0]=='Thread_Summer' for q in sections):
        body=[q for q in sections if q[0]!='Jacket']
        raw,facings=main_panel(jacket)
        body.append(facings)
        shell=drape(raw,body)
        body.append(shell)
        body+=Loom(shell).result()
        body=underlayer(body)
        return Levels.united(body)
    return sections
def fit():
    import Dressmaker as d
    file=output/'Laleh.tj'
    trial=output.parent/'Couture'
    trial.mkdir(exist_ok=True)
    raw,stacks=unpack(file)
    digest=hashlib.sha256(raw).hexdigest()
    stacks[0]=tailor(stacks[0])
    d.output=trial
    d.finish('Laleh',raw,stacks,digest)
    print('Triangles',sum(q[3].size//3 for q in stacks[0]))
if __name__=='__main__':fit()
