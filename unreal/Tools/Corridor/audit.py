"""Validate the exact export triangles and swept car footprint on both lanes."""
from __future__ import annotations
import argparse
import json
import math
import struct
import numpy as np
from scipy.spatial import cKDTree
from common import ART, DRIVE, RUNTIME, filehash, write, encoded, dist
from survey import Survey, Median, base
from world import START,INTERVALS,stations,near_signal,STACKS

TRACK=.743
WHEELBASE=2.654
HALF_WIDTH=.941
TAIL=-.938
NOSE=3.592
LANES=(-2.94,.13)


def read_road(path):
    raw=path.read_bytes()
    magic,n=struct.unpack_from('<II',raw)
    assert magic==0x31475254 and len(raw)==8+36*n
    return np.frombuffer(raw,'<f4',offset=8).reshape(n,3,3)


class Contacts:
    def __init__(self,triangles):
        self.q=triangles
        self.nodes=cKDTree(triangles[:,:,:2].astype(float).mean(1))
        self.max_radius=float(np.max(dist(triangles[:,:,:2]-self.nodes.data[:,None])))

    def heights(self,p):
        out=np.full(len(p),np.nan)
        for i in range(0,len(p),2400):
            points=p[i:i+2400,:2].astype(float)
            need=np.arange(len(points))
            for n in (12,72,384):
                if not len(need):
                    break
                d,j=self.nodes.query(points[need],k=n)
                a,b,c=self.q[j].astype(float).transpose(2,0,1,3)
                x,y=(points[need,None]-a[:,:,:2]).transpose(2,0,1)
                u,v=(b-a)[:,:,:2].transpose(2,0,1)
                s,t=(c-a)[:,:,:2].transpose(2,0,1)
                det=u*t-s*v
                beta=(x*t-y*s)/det
                gamma=(y*u-x*v)/det
                eps=.00001
                valid=(beta>=-eps)&(gamma>=-eps)&(beta+gamma<1.+eps)
                z=a[:,:,2]+(b[:,:,2]-a[:,:,2])*beta+(c[:,:,2]-a[:,:,2])*gamma
                best=np.where(valid,z,-np.inf).max(1)
                out[i+need]=best
                need=need[~np.isfinite(best)]
        return out


class Boundaries:
    def __init__(self,segments):
        self.a=segments[:,:2];self.b=segments[:,2:4]
        self.tree=cKDTree((self.a+self.b)*.5)
        self.v=self.b-self.a
        self.l=np.sum(self.v**2,axis=-1)

    def clearance(self,p):
        d,j=self.tree.query(p,k=9)
        h=p[:,None,:]-self.a[j]
        t=np.clip(np.sum(h*self.v[j],axis=2)/self.l[j],0.,1.)
        return dist(h-t[...,None]*self.v[j]).min(1)


def test_one_lane(r,s,d,contact,curbs):
    rear=r.xy(s,d);t=r.tangent(s);n=r.right(s)
    k=r.kappa(s)/(1.-d*r.kappa(s))
    radius=1./np.max(abs(k))
    assert radius>5.034
    report={'offset':d,'rearRadiusM':round(radius,5),
            'peakSteerDeg':round(float(np.degrees(np.arctan(WHEELBASE/radius))),4),
            'stationM':round(s[np.argmax(abs(k))],4)}
    wheel_probes=0
    gaps=[]
    for x in (0.,WHEELBASE):
        for y in (-TRACK,TRACK):
            points=rear+x*t+y*n
            z=contact.heights(points)
            misses=~np.isfinite(z)
            if misses.any():
                print('Missed contacts',d,x,y,int(misses.sum()),s[misses][:15],flush=True)
            wheel_probes+=len(z)
            gaps.append(int(misses.sum()))
    report['wheels']=wheel_probes
    report['misses']=sum(gaps)
    clearance=[]
    for x in (TAIL,0.,1.21,WHEELBASE,NOSE):
        for y in (-HALF_WIDTH,HALF_WIDTH):
            points=rear+x*t+y*n
            margin=curbs.clearance(points)
            i=margin.argmin()
            clearance.append((margin[i],s[i],x,y))
    margin,st,x,y=min(clearance)
    report['bodyToCurbM']=round(margin,5)
    report['closestBodyM']=round(st,4)
    report['bodyProbes']=len(s)*10
    return report


def verify(fast=False):
    r=Survey()
    meta=json.loads((ART/'scene.json').read_text(encoding='utf8'))
    assert filehash(RUNTIME/'Survey.road')==meta['contactSHA256']
    raw=read_road(RUNTIME/'Survey.road')
    shared=read_road(DRIVE/'Shared.road')
    assert len(raw)==meta['contactTriangles']
    contact=Contacts(np.concatenate([raw,shared]))
    print('Surface indexed',len(raw),len(shared),'triangles',flush=True)
    curbs=Boundaries(np.loadtxt(RUNTIME/'Curbs.tsv'))
    # Independently include seams, overlay crossing, and the tight tangent blends.
    a=START;b=INTERVALS[24]+r.delta
    seams=np.r_[a,b,r.north-7.2,r.north+7.2,r.east-7.2,r.east+7.2]
    st=np.unique(np.r_[stations(a,b,1.58 if fast else .42),
                       *(q+np.arange(-.062,.063,.008) for q in seams),
                       stations(2280.,2380.,.074),stations(6880.,7022.,.074)])
    lanes=[test_one_lane(r,st,d,contact,curbs) for d in LANES]
    for d in lanes:
        print('Lane',d,flush=True)
    original=Median.validate(raw)
    original['legacyNorth']=original['north']
    original['north']=float(r.u_n)
    full=np.arange(.12,r.L,.37 if not fast else 1.27)
    center=r.pos(full)
    z=contact.heights(center)
    misses=~np.isfinite(z)
    delta=abs(z-center[:,2])
    result={'roadSHA256':meta['contactSHA256'],'stationCount':len(full),
            'missingCenter':int(misses.sum()),'lanes':lanes,
            'maxCenterErrorM':round(float(np.max(delta[~misses])),6),
            'p99CenterErrorM':round(float(np.percentile(delta[~misses],99)),6),
            'opening':original}
    print('Center misses',misses.sum(),full[misses][:15],'worst m',result['maxCenterErrorM'],
          full[np.nanargmax(np.where(misses,np.nan,delta))],flush=True)
    if not fast:
        write(ART/'drive-checks.json',encoded(result,True))
    assert sum(d['misses'] for d in lanes)==0,lanes
    assert min(d['bodyToCurbM'] for d in lanes)>.06,lanes
    assert not result['missingCenter']
    assert result['maxCenterErrorM']<.018,result
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fast',action='store_true')
    verify(**vars(parser.parse_args()))
