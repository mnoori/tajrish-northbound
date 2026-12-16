"""Check decoded mobile mesh vertices against the shipped driving tables."""
from __future__ import annotations
from collections import Counter
import json
import math
import re
import zipfile
import numpy as np
from mobile import unpack,OUT,STAGE,WEB
from mobile_roads import tiles_for
from common import ART, RUNTIME, filehash, encoded, write, dist, unit, rotate
from survey import Survey,Median
from audit import Contacts,Boundaries


def read_geometry(header,blob):
    nv,ni=header[1:3]
    low=np.asarray(header[4:7]);size=np.asarray(header[7:10])
    q=np.frombuffer(blob,dtype='<u2',count=3*nv).reshape(3,nv).T
    p=(low+q.astype(float)*(size/65535)).astype('<f4')
    ids=np.frombuffer(blob,dtype='u1',count=nv,offset=9*nv)
    f=np.frombuffer(blob,dtype='<u2' if nv<65536 else '<u4',count=ni,offset=17*nv).reshape(-1,3)
    assert int(f.max())<nv and np.isfinite(p).all()
    return p,ids,f


def triangles():
    q=[];covered=[]
    prior={h[0]:body for h,body,_ in unpack(WEB/'city.tjz') if h[0] in
           ('Valiasr05','Valiasr36','Valiasr37','ValiasrGuide0729')}
    for header,blob,positions in unpack(OUT/'city.tjz'):
        name=header[0]
        if name in prior:
            assert prior[name]==blob,name
        if not re.fullmatch(r'(Pavement|Valiasr)\d+|ValiasrGuide0729',name):
            continue
        assert len(positions)==1 and np.allclose(positions[0,:9],[0.,0.,0.,0.,0.,0.,1.,1.,1.])
        p,ids,faces=read_geometry(header,blob)
        f=faces[(ids[faces]==1).all(1)]
        if not len(f):
            continue
        pts=p[f]
        area=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])[:,2]
        q.append(pts[np.abs(area)>1.e-9])
        covered.append(name)
    assert set(prior).issubset(covered)
    return np.concatenate(q)


class MobileRoad:
    def __init__(self):
        self.meta=json.loads((OUT/'meta.json').read_text(encoding='utf8'))
        self.L=self.meta['length']
        self.path=np.fromfile(OUT/'route.bin','<f4').reshape(-1,6).astype(float)
        self.n=len(self.path)-1
        self.edges=np.fromfile(OUT/'edges.bin','<u2').reshape(-1,2)*.001
        self.walk=np.fromfile(OUT/'walk.bin','<f4')
        self.cross=np.fromfile(OUT/'cross.bin','<i2').reshape(-1,2)/[100000.,10000.]
        self.kerbs=np.fromfile(OUT/'curbs.bin','<f4').reshape(-1,5).astype(float)
        self.walls=Boundaries(np.loadtxt(RUNTIME/'Curbs.tsv'))
        assert len(self.path)==len(self.edges)==len(self.walk)==len(self.cross)==self.meta['samples']
        assert len(self.kerbs)==self.meta['contactWalls']
        assert np.array_equal(self.path[0],self.path[-1])
        assert np.array_equal(self.cross[0],self.cross[-1])
        for name,digest in self.meta['sha256'].items():
            assert filehash(OUT/name)==digest,name

    def sample(self,s,d=0.):
        u=(s%self.L)*(self.n/self.L)
        i=np.floor(u).astype(int)
        t=(u-i)[...,None]
        p=self.path[i]*(1.-t)+self.path[i+1]*t
        g=self.cross[i]*(1.-t)+self.cross[i+1]*t
        q=p[:,:3].copy()
        q[:,0]-=d*p[:,5];q[:,1]+=d*p[:,4]
        q[:,2]+=d*g[:,0]-.012*(np.sqrt(d*d+.36)-.6)*g[:,1]
        return q,unit(p[:,4:6]),p[:,3]

    def verify_wall_encoding(self):
        raw=np.loadtxt(RUNTIME/'Curbs.tsv')
        p=self.kerbs[:,:2];angle=self.kerbs[:,2]
        length=self.kerbs[:,3]-.022
        t=np.stack([np.cos(angle),np.sin(angle)],axis=-1)
        c=p-rotate(t)*(.132*raw[:,4:5])
        a=c-.5*length[:,None]*t
        b=c+.5*length[:,None]*t
        error=max(dist(a-raw[:,:2]).max(),dist(b-raw[:,2:4]).max())
        assert error<.00032
        return round(float(error),7)


def contacts(r,pc,pool,s):
    records=[]
    for lane in [-2.94,.13]:
        center,t,k=r.sample(s,lane)
        N=rotate(t)
        probes=0;misses=[];margin=100.
        for longitudinal in (-1.48,1.15):
            for side in [-.743,.743]:
                wheel=center[:,:2]+longitudinal*t+side*N
                z=pool.heights(wheel)
                probes+=len(s)
                if not np.isfinite(z).all():
                    misses.extend(s[~np.isfinite(z)].tolist())
        for longitudinal in [-2.23,0.,2.23]:
            for side in [-.904,.904]:
                corner=center[:,:2]+longitudinal*t+side*N
                margin=min(margin,r.walls.clearance(corner).min())
        heights=pool.heights(center[:,:2])
        dz=abs(heights-center[:,2])
        count=int((~np.isfinite(dz)).sum())
        if count:
            misses.extend(s[~np.isfinite(dz)].tolist())
        diff=dist(pc.pos(s,lane)-center)
        finite=dz[np.isfinite(dz)]
        info={'lane':lane,'wheelSamples':probes,'centerSamples':len(s),
              'missing':len(misses),'failureStations':np.round(misses[:12],6).tolist(),
              'minimumCarMarginM':round(float(margin),6),
              'alignmentDeviationMaxM':round(float(diff.max()),6),
              'surfaceDeviation99M':round(float(np.percentile(finite,99.)),6),
              'surfaceDeviationMaxM':round(float(finite.max()),6),
              'radiusM':round(float(1./np.max(abs(k/(1.-k*lane)))),4)}
        print('Mobile',info,flush=True)
        records.append(info)
    return records


def verify():
    p=triangles()
    m=MobileRoad();pc=Survey()
    pool=Contacts(p)
    # Include every new tile seam and its immediate neighbourhood. OBB
    # collision reads curbs.bin, while this check looks at actual road meshes.
    seam=np.unique(np.asarray(tiles_for(pc)).ravel())
    s=np.unique(np.r_[np.arange(1527.58,11520.69,.612),
                  *[u+np.array([-.013,-.002,0.,.002,.013]) for u in seam],
                  np.arange(2320.,2374.,.083),np.arange(6900.,7000.,.083)])
    s=s[(s>1527.5)&(s<11520.75)]
    print('Checking',len(p),'decoded triangles,',len(seam),'seams',flush=True)
    lanes=contacts(m,pc,pool,s)
    t=np.arange(.22,m.L,.614)
    center,_,_=m.sample(t)
    contact=pool.heights(center[:,:2])
    gaps=t[~np.isfinite(contact)]
    deviation=abs(center[:,2]-contact)
    finite=deviation[np.isfinite(deviation)]
    print('Center',len(gaps),'gaps',gaps[:8],np.percentile(finite,[99.,100.]),flush=True)
    walls=m.verify_wall_encoding()
    opening=Median.validate(p)
    opening['legacyNorth']=opening['north']
    opening['north']=m.meta['north']
    with zipfile.ZipFile(OUT/'geography.zip') as z:
        assert z.testzip() is None and 'Corridor/tehran.osm.json.gz' in z.namelist()
        assert z.read('Mobile/curbs.bin')==(OUT/'curbs.bin').read_bytes()
    findings={'package':filehash(OUT/'city.tjz'),'samples':len(m.path),'decodedRoadTriangles':len(p),
        'kerbBodyCount':len(m.kerbs),'edgeDecodeErrorM':walls,'centerProbes':len(t),
        'centerMisses':len(gaps),'peakCenterHeightErrorM':round(float(finite.max()),6),
        'tileBoundaries':len(seam),'lanes':lanes,'opening':opening}
    write(STAGE/'checks.json',encoded(findings,True))
    assert not len(gaps)
    assert all(not q['missing'] for q in lanes)
    assert min(q['minimumCarMarginM'] for q in lanes)>.111
    assert all(q['surfaceDeviationMaxM']<.029 for q in lanes)
    return findings


if __name__=='__main__':
    verify()
