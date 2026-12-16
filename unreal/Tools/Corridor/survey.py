"""FValiasr and physical-boundary adapter for the optional desktop survey."""
from __future__ import annotations
import json
import struct
from pathlib import Path
import numpy as np
from scipy.interpolate import CubicHermiteSpline
from common import ROOT, DRIVE, ART, RUNTIME, dist, unit, rotate, write, encoded
from alignment import A_S, A_N, base, Median, distances, terrain_profile, vertical
from network import compile_graph, solve

WORK = ROOT/'_work'/'Corridor'
MIDDLE = ('down','crossEast','east','entry','north','crossNorth','up')
TILE_LENGTH = 215.
CROSS = 7.20
CROSS_FADE = 17.
GRADE_HEADER = struct.Struct('<iifff')


def smooth(t):
    v=np.clip(t,0.,1.)
    return v*v*(3.-2.*v)


def table(rows,prec=6):
    return ''.join('\t'.join(f'{x:.{prec}f}'.rstrip('0').rstrip('.') if not isinstance(x,str) else x
                             for x in row)+'\n' for row in rows)


def grade_grid(field):
    x0,y0,step=-5800.,-2100.,4.
    nx,ny=1221,476
    x=x0+step*np.arange(nx);y=y0+step*np.arange(ny)
    z=np.empty((nx,ny),dtype='<f4')
    for i in range(0,nx,48):
        p=np.stack(np.meshgrid(x[i:i+48],y,indexing='ij'),axis=-1)
        z[i:i+48]=vertical(p.reshape(-1,2),field).reshape(p.shape[:2])
    return GRADE_HEADER.pack(nx,ny,x0,y0,step)+z.tobytes()


def roadway_widths(s,station):
    """Two traffic lanes, with an outside lane where supported by the street.

    The central reference is the primary through lane. A second traffic lane
    at d=-2.94 keeps continuity with the original traffic simulation. Actual
    OSM counts, including missing data, remain in the source graph.
    """
    s=np.asarray(s)
    west=station['crossEast']; east=station['east']
    vanak=station['entry'];north=station['north']; back=station['crossNorth']
    def band(lo,hi,transition=39.):
        return smooth((s-lo+transition/2)/transition)*smooth((hi+transition/2-s)/transition)
    # Taper before merges and leave the east-west and north-south approaches
    # equally wide at the signal. No abrupt lane additions at minor tag splits.
    third=np.maximum.reduce([smooth((west-88.-s)/46.),
        band(east+312.,east+950.,55.),band(east+3571.,east+4184.,56.),
        band(vanak-90.,north+63.,39.),band(north+551.,north+656.,38.),
        smooth((s-back-32.)/46.)])
    outside=1.86+(4.82-1.86)*third
    return outside,np.full_like(outside,4.497)


def export_alignment(edges):
    offsets={}; q=A_S
    for key in MIDDLE:
        offsets[key]=q
        q+=edges[key].alignment.length
    offsets['resume']=q
    delta=q-A_N
    length=base.L+delta
    step=length/round(length/base.step)
    s=np.linspace(0.,length,round(length/step)+1)
    old=np.where(s>=q,s-delta,s)
    p=base.center(old); k=base.kappa(old)
    outside=base.width(old); inside=base.inner(old)
    for key in MIDDLE:
        t=edges[key].alignment
        a=offsets[key]
        valid=(s>=a)&(s<a+t.length)
        ds=s[valid]-a
        p[valid]=CubicHermiteSpline(t.s,t.p[:,:2],t.t)(ds)
        k[valid]=np.interp(ds,t.s,t.k)
        outside[valid],inside[valid]=roadway_widths(s[valid],offsets)
    p[-1]=p[0]
    rows=np.column_stack([s,p,k,outside,inside])
    markers=[length,step,offsets['entry']-15.,offsets['north']+20.,
             base.Bstart+delta,base.Bend+delta,base.a,base.b,base.offset+delta,
             base.museum_gate+delta,delta,offsets['east'],offsets['crossNorth'],offsets['entry']]
    return rows,np.array(markers),offsets


class Survey:
    """Replicate FValiasr's periodic cubic positions and linear tangent lookup."""
    def __init__(self, rows=None, markers=None, terrain=None):
        if rows is None:
            rows=np.loadtxt(RUNTIME/'Survey.tsv')
            markers=np.loadtxt(RUNTIME/'Survey.txt')
            terrain=(RUNTIME/'Grade.bin').read_bytes()
        self.rows=rows
        self.markers=markers
        self.L=markers[0]
        self.step=self.L/(len(rows)-1)
        self.delta=markers[10]
        self.east=markers[11]
        self.north=markers[12]
        self.vanak=markers[13]
        self.resume=A_N+self.delta
        self.u_n=Median.NB+self.delta
        self.nx,self.ny,self.x0,self.y0,self.gs=GRADE_HEADER.unpack_from(terrain)
        self.z=np.frombuffer(terrain,dtype='<f4',offset=GRADE_HEADER.size).reshape(self.nx,self.ny)
        p=rows[:-1,1:3]
        f=unit(np.roll(p,-1,axis=0)-np.roll(p,1,axis=0))
        self.tan=np.vstack([f,f[0]])
        self.s=np.linspace(0.,self.L,len(rows))
        self.path=CubicHermiteSpline(self.s,rows[:,1:3],self.tan,extrapolate='periodic')

    def center(self,s):
        return self.path(s)

    def tangent(self,s):
        s=np.asarray(s)%self.L
        return unit(np.stack([np.interp(s,self.s,d) for d in self.tan.T],axis=-1))

    def right(self,s):
        return rotate(self.tangent(s))

    def az(self,s):
        f=self.tangent(s)
        return np.degrees(np.arctan2(f[...,1],f[...,0]))

    def kappa(self,s):
        return np.interp(np.asarray(s)%self.L,self.s,self.rows[:,3])

    def outside(self,s):
        return np.interp(np.asarray(s)%self.L,self.s,self.rows[:,4])

    def inside(self,s):
        return np.interp(np.asarray(s)%self.L,self.s,self.rows[:,5])

    def grade(self,xy):
        q=np.asarray(xy)
        x=(q[...,0]-self.x0)/self.gs
        y=(q[...,1]-self.y0)/self.gs
        valid=(x>=0.)&(y>=0.)&(x<self.nx-1)&(y<self.ny-1)&(q[...,0]<-960.)
        i=np.clip(np.floor(x).astype(int),0,self.nx-2)
        j=np.clip(np.floor(y).astype(int),0,self.ny-2)
        u=x-i;v=y-j
        z=((1.-u)*((1.-v)*self.z[i,j]+v*self.z[i,j+1])
          +u*((1.-v)*self.z[i+1,j]+v*self.z[i+1,j+1]))
        return np.where(valid,z,base.height(q[...,0],q[...,1]))

    def flatness(self,s):
        d=np.minimum(abs(np.asarray(s)-self.east),abs(np.asarray(s)-self.north))
        return smooth((d-CROSS)/(CROSS_FADE-CROSS))

    def xy(self,s,d=0.):
        return self.center(s)+self.right(s)*np.asarray(d)[...,None]

    def pos(self,s,d=0.,z=0.,flat=False):
        q=self.xy(s,d)
        h=self.grade(q)+z
        if not flat:
            h+=self.flatness(s)*base.camber(d)
        return np.concatenate([q,h[...,None]],axis=-1)

    def pitch(self,s,d=0.):
        v=self.pos(np.asarray(s)+.15,d)-self.pos(np.asarray(s)-.15,d)
        return np.degrees(np.arctan2(v[...,2],dist(v[...,:2])))


def wall_pieces(road):
    """Periodic curb solver with the exact median frame and the signal cut."""
    out=[]
    s=np.linspace(0.,road.L,1+int(np.ceil(road.L/1.26)))
    # Explicit boundary stations prevent very small but collidable stubs.
    def clear(x):
        return np.minimum(abs(x-road.east),abs(x-road.north))<CROSS
    ends=np.array([v+off for v in (road.east,road.north) for off in (-CROSS,CROSS)])
    s=np.unique(np.r_[s,ends])
    mid=(s[:-1]+s[1:])*.5
    for side in [-1.,1.]:
        d=-road.inside(s) if side==-1 else road.outside(s)
        q=road.xy(s,d)
        a,b=q[:-1].copy(),q[1:].copy()
        keep=~clear(mid)
        if side<0:
            gate=(abs(mid-Median.SB)<22.)|(abs(mid-road.u_n)<22.)
            u,v=Median.forward(a),Median.forward(b)
            inside_a=abs(u)<Median.GAP
            inside_b=abs(v)<Median.GAP
            keep&=~(gate&inside_a&inside_b)
            edge=gate&(inside_a^inside_b)
            z0=np.sign(np.where(inside_a,v,u))*Median.GAP
            frac=(z0[edge]-u[edge])/(v[edge]-u[edge])
            cut=a[edge]+frac[:,None]*(b[edge]-a[edge])
            a[edge&inside_a]=cut[inside_a[edge]]
            b[edge&inside_b]=cut[inside_b[edge]]
        keep&=dist(a-b)>.009
        out.append(np.c_[a[keep],b[keep],np.full(keep.sum(),side)])
    # Match the actual 0.537 m radius half-round noses exactly.
    _,left,right=Median._edges()
    for sign in [-1.,1.]:
        u=sign*Median.CUT
        v=np.interp(u,Median.forward((left+right)*.5),Median.side((left+right)*.5))
        origin=Median.MID+u*Median.T+v*Median.R
        angle=np.linspace(-np.pi/2,np.pi/2,13)
        radial=-sign*np.cos(angle)[:,None]*Median.T+np.sin(angle)[:,None]*Median.R
        q=origin+Median.RADIUS*radial
        out.append(np.c_[q[:-1],q[1:],np.full(len(q)-1,-sign)])
    return np.vstack(out)


def legacy_bays(road):
    bays=np.loadtxt(DRIVE/'Bays.tsv')
    bays=bays[(bays<A_S-11.)|(bays>A_N+11.)]
    return np.where(bays>A_N,bays+road.delta,bays)


def produce():
    graph,profiles,info,checks,edges,field=solve()
    rows,m,o=export_alignment(edges)
    terrain=grade_grid(field)
    road=Survey(rows,m,terrain)
    walls=wall_pieces(road)
    # Check preserved geometry and the two independent signal ports at runtime
    # sampling density. The signal ports share location, not a graph transition.
    a=np.r_[np.arange(0.,A_S,.25),np.arange(road.resume,road.L,.25)]
    expected=base.pos(np.where(a>=road.resume,a-road.delta,a))
    error=dist(expected-road.pos(a))
    assert error.max()<.002,error.max()
    shared=dist(road.pos(road.east)-road.pos(road.north))
    assert shared<.002,shared
    assert abs(road.L-graph['routes']['vanak']['lengthM'])<.01
    print('Survey',np.round(m,6),'walls',len(walls),'legacy max m',error.max(),'junction m',shared)
    write(RUNTIME/'Survey.tsv',table(rows))
    write(RUNTIME/'Survey.txt',table([m]))
    write(RUNTIME/'Grade.bin',terrain)
    write(RUNTIME/'Curbs.tsv',table(walls))
    write(RUNTIME/'Bays.tsv',table(legacy_bays(road)[:,None]))
    meta={'offsets':o,'surveyMarkers':m.tolist(),'legacyMaxM':float(error.max()),
          'crossingDatumErrorM':float(shared),'wallSegments':len(walls),
          'openingSB':Median.SB,'openingNB':float(road.u_n),
          'gradeGrid':{'x0':road.x0,'y0':road.y0,'step':road.gs,'nx':road.nx,'ny':road.ny}}
    write(ART/'registration.json',encoded(meta,True))
    return road


if __name__=='__main__':
    produce()
