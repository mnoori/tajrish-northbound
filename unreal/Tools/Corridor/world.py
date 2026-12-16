"""Shared scene utilities. Export only to the optional Survey layer."""
from __future__ import annotations
import json
import math
import re
import struct
import numpy as np
from scipy.spatial import cKDTree
from common import (ART, DRIVE, ROOT, RUNTIME, SELECTED, cumulative, dist,
                    encoded, filehash, load_source, rotate, unit, write, xy)
from survey import A_S, A_N, Survey, WORK, base, smooth, CROSS, TILE_LENGTH
from Form import (Mesh, Layout, fmt, cache, arr, vec, O, X, Y, Z, rot, seed,
                  tint, tone, mix, faces, tiles)
import Levels

INTERVALS=np.linspace(base.a,base.s1,44)
START=INTERVALS[19]
SKIP={'Crescent','SideStreet08','SideStreet09','Promenade09','Promenade10',
      'Promenade11',*('Valiasr%02d'%j for j in range(19,24))}
STACKS=('plan','obstacles','lights','residents')
NEW_WINDOW=('Alborz3','Alborz4','Shemiran04','Shemiran05')
ROAD_MATCH=re.compile(r'^(?:Valiasr\d+|ValiasrGuide0729|AtlasRoad\d+|AtlasSignal)$')
NORTH_BRT=(7026.,10636.)
MANDELA=(3480.,6557.)
FAST=(2431.,3444.)
WEST=(6630.,6876.)
FLAT_SPAN=(START,2361.,2403.,3440.,3480.,6557.,6630.,6876.,7026.,10636.,10698.)
PROFILE_OFFSETS=np.array([-.021,.15,.46,1.04,1.68,2.38,2.98,3.69,4.494])


def stations(a,b,maxstep=1.):
    return np.linspace(a,b,1+max(1,int(np.ceil((b-a)/maxstep))))


def average_tangent(a,b):
    d=np.asarray(b)-np.asarray(a)
    return float(np.degrees(np.arctan2(d[1],d[0])))


def color_field(colors,shape):
    if isinstance(colors,(tuple,list)):
        x=np.stack([tint(c) for c in colors])
        return np.broadcast_to(x[:,None,:],(*shape,4))
    return colors


def grid_args(s,ds,zs):
    s=np.asarray(s)
    d=np.stack([np.broadcast_to(t,s.shape) for t in ds])
    z=np.stack([np.broadcast_to(t,s.shape) for t in zs])
    return np.broadcast_to(s,d.shape),d,z


def band(road,m,key,s,ds,zs,colors,flat=True,flip=False,tex=1.,shift=0.):
    st,d,z=grid_args(s,ds,zs)
    p=road.pos(st,d,z,flat=flat)
    norm=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    uv=np.stack([(st-shift),-np.vstack([np.zeros(p.shape[1]),
                     np.cumsum(dist(np.diff(p,axis=0)),axis=0)])],axis=-1)
    m.grid(key,p,color_field(colors,st.shape),uv*tex/tiles.get(key,1.),
           -norm if flip else norm,flip)


def walk(road,s,d,z=0.):
    return road.pos(s,d,.111+z,True)


def edge(road,s,side):
    return road.outside(s) if side>0 else -road.inside(s)


def highway(s):
    return FAST[0]<=s<=FAST[1]


def separated(s):
    return next((mode for mode,region in zip(('brt','boulevard','express','west'),
                (NORTH_BRT,MANDELA,FAST,WEST)) if region[0]<=s<=region[1]),None)


def other_edge(s):
    """Leftmost edge of the contextual carriageway in the local game section."""
    t=np.asarray(s)
    return np.select([(t>=NORTH_BRT[0])&(t<=NORTH_BRT[1]),
                     (t>=FAST[0])&(t<=FAST[1]),
                     (t>=MANDELA[0])&(t<=MANDELA[1]),
                     (t>=WEST[0])&(t<=WEST[1])],
                    [-12.76,-20.65,-12.67-1.76*smooth((t-5780.)/224.),
                     -13.09],default=-4.497)


def keep_legacy(points):
    """Remove the old bulb and nearby props with one oblique cross-plane."""
    p=np.asarray(points)
    return ((p[...,:2]-base.center(START))@base.tangent(START))<-.18


def near_signal(road,s):
    return np.minimum(abs(np.asarray(s)-road.east),abs(np.asarray(s)-road.north))


def bands(a,b,cuts=()):
    starts=np.sort(np.unique(np.r_[a,b,list(cuts)]))
    starts=starts[(starts>=a)&(starts<=b)]
    return [(i,j) for i,j in zip(starts[:-1],starts[1:]) if j>i+.001]


class World:
    def __init__(self):
        self.r=Survey()
        self.a=START
        self.b=INTERVALS[24]+self.r.delta
        self.origin=self.r.pos(START)
        self.all_s=stations(0.,self.r.L,.61)[:-1]
        self.all=cKDTree(self.r.center(self.all_s))
        self.clip_s=stations(self.a,self.b,.84)
        self.clip=cKDTree(self.r.center(self.clip_s))
        self.meta=json.loads((ART/'streets.json').read_text(encoding='utf8'))
        self.offsets=json.loads((ART/'registration.json').read_text(encoding='utf8'))['offsets']
        self.scene=Layout('Survey')
        self.shared=Layout('Shared')
        self.source,self.ways=load_source()
        self.prepared_meshes={}
        self.report={}
        self.guides=[]
        self.shelters=[]
        self.openings=[]
        self.crossings=[]
        self.decks=[]
        self.blocks=[]
        self.interchanges=[]
        self.buffers=[]
        self.cuts=[self.r.east-CROSS,self.r.east+CROSS,self.r.north-CROSS,self.r.north+CROSS]
        self.sections=bands(self.a,self.b,[*self.cuts,*FLAT_SPAN,*FAST,*MANDELA,*WEST,*NORTH_BRT,
                        *np.arange(self.a+TILE_LENGTH,self.b-28.,TILE_LENGTH)])
        self.existing()
        self.locate_controls()

    def locate_controls(self):
        r=self.r
        for mark in self.meta['controls']:
            p=xy(mark['ll'])
            d,j=self.clip.query(p);s=self.clip_s[j]
            s+=float((p-r.center(s))@r.tangent(s))
            if d<3. and self.a+15.<s<self.b-15. and near_signal(r,s)>23. and not highway(s):
                self.crossings.append((s,mark['tags']['highway']=='traffic_signals'))
        self.crossings.extend([(r.east-11.02,True),(r.east+13.8,False),
                               (r.north-11.45,True),(r.north+11.3,False)])
        # Merge the two records of a signal and its painted zebra crossing.
        keep=[]
        for s,t in sorted(self.crossings,key=lambda p:(not p[1],p[0])):
            if abs(r.kappa(s))<.059 and all(abs(s-v)>12. for v,_ in keep):
                keep.append((float(s),t))
        self.crossings=sorted(keep)

    def bake(self,m,scene=None,**kw):
        assert m.name.startswith('Atlas') and m.name not in self.prepared_meshes,m.name
        tri=m.save()
        self.prepared_meshes[m.name]=tri
        if scene is not None:
            scene.tris+=tri
            scene.place(m.name,**kw)
        return tri

    def active(self,p,radius=6.7,include_old=True):
        return (self.all if include_old else self.clip).query(np.asarray(p)[...,:2])[0]<radius

    def project(self,p):
        a=np.asarray(p)[...,:2];r=self.r
        _,i=self.clip.query(a)
        s=self.clip_s[i]
        for _ in range(2):
            s+=np.sum((a-r.center(s))*r.tangent(s),axis=-1)
        d=np.sum((a-r.center(s))*r.right(s),axis=-1)
        return s,d

    def clear(self,s,side,margin=0.):
        if min(s-self.a,self.b-s)<margin or near_signal(self.r,s)<19.+margin:
            return False
        return not any(q==side and abs(s-a)<w*.5+margin for a,q,w,*_ in self.openings)

    def sky(self,name):
        """Carve the new valley through the old distant LOD, keeping the skyline."""
        m=Mesh('Atlas'+name)
        for key,v,_,f in Levels.read(name)[0]:
            p=v['p'].astype(float);tri=f.reshape(-1,3)
            d,j=self.clip.query(p[:,:2])
            normals=v['n'].astype(float)
            if name.startswith('Alborz'):
                q=self.r.pos(self.clip_s[j])
                mask=d<465.
                z=q[:,2]-23.-np.maximum(0.,d-97.)*.041
                p[:,2]-=np.maximum(p[:,2]-z,0.)*smooth((465.-d)/170.)
                # The lowest LOD is a sparse 160 m mesh. Vertices in the new
                # valley move together with a 170 m transition to the skyline.
                normals[mask]=Z
            else:
                remove=d<122.
                if not np.any(remove):
                    return name
                tri=tri[~np.any(remove[tri],axis=1)]
            ids,fs=np.unique(tri.ravel(),return_inverse=True)
            m.raw(key,p[ids],fs,v['c'][ids],normals[ids],v['uv'][ids])
        self.bake(m)
        return m.name

    def existing(self):
        for scene,name in [(self.shared,'Shared'),(self.scene,'DriveSouth')]:
            groups=(scene.lines,scene.blocks,scene.lamps,scene.actors)
            for ext,dst in zip(STACKS,groups):
                rows=(DRIVE/(name+'.'+ext)).read_text(encoding='utf8').splitlines()
                for line in rows:
                    if not line.strip():
                        continue
                    f=line.split()
                    key=f[0] if ext=='plan' else None
                    if name=='Shared':
                        if key in NEW_WINDOW:
                            line='\t'.join([self.sky(key)]+f[1:])
                        dst.append(line)
                        continue
                    if key in SKIP:
                        continue
                    if key=='LongDivider':
                        line='\t'.join([self.divider()]+f[1:])
                    else:
                        p=np.asarray((f[1:3] if key else f[:2]),dtype=float)
                        if p[0]<-850. and not keep_legacy(p):
                            continue
                    dst.append(line)
        assert any(l.startswith('ValiasrGuide0729\t') for l in self.scene.lines)

    def divider(self):
        """Clip the exact existing island at the new seam, preserving the U opening."""
        m=Mesh('AtlasDivider')
        for key,v,_,f in Levels.read('LongDivider')[0]:
            p=v['p'].astype(float)
            area=(p[:,:2]-base.center(START))@base.tangent(START)
            tri=f.reshape(-1,3)
            gate=area[tri]
            keep=tri[(gate<=0.).all(axis=1)]
            ids,fs=np.unique(keep.ravel(),return_inverse=True)
            m.raw(key,p[ids],fs,v['c'][ids],v['n'][ids],v['uv'][ids])
            for t in tri[(gate.min(1)<=0.)&(gate.max(1)>0.)]:
                points=[]
                for a,b in zip(t,np.roll(t,-1)):
                    if area[a]<=0.:
                        points.append(p[a])
                    if (area[a]<=0.)!=(area[b]<=0.):
                        points.append(p[a]+(p[b]-p[a])*(area[a]/(area[a]-area[b])))
                q=np.asarray(points)
                if len(q)>=3:
                    m.raw(key,q,[(0,i,i+1) for i in range(1,len(q)-1)],v['c'][t[0]],Z,q[:,:2]/2.4)
        self.bake(m)
        return m.name

    def export(self):
        contact=[]
        lines=self.shared.lines+self.scene.lines
        names=sorted(set(q.split()[0] for q in lines))
        for name in names:
            if name.startswith('Atlas'):
                assert name in self.prepared_meshes,name
            assert (cache/(name+'.tj')).exists(),name
            if ROAD_MATCH.fullmatch(name):
                for key,v,_,f in Levels.read(name)[0]:
                    if key!='Road':
                        continue
                    q=v['p'][f.reshape(-1,3)]
                    tri=q[:,1]-q[:,0];other=q[:,2]-q[:,0]
                    area=np.cross(tri,other)[:,2]
                    contact.append(q[abs(area)>1.e-8])
        q=np.concatenate(contact).astype('<f4')
        assert np.isfinite(q).all()
        write(RUNTIME/'Survey.road',struct.pack('<II',0x31475254,len(q))+q.tobytes())
        for target in (self.shared,self.scene):
            for ext,rows in zip(STACKS,(target.lines,target.blocks,target.lamps,target.actors)):
                write(RUNTIME/(target.tag+'.'+ext),'\n'.join(rows)+'\n')
        jobs=','.join('obj_'+key for key in self.prepared_meshes)
        assert not set(self.prepared_meshes).difference(names)
        for directory in [WORK,RUNTIME]:
            write(directory/'Bake.txt',jobs+'\n')
        report={'stationRange':[self.a,self.b],'contactTriangles':len(q),
                'contactSHA256':filehash(RUNTIME/'Survey.road'),
                'surveyInstances':len(self.scene.lines),'sharedInstances':len(self.shared.lines),
                'newMeshes':self.prepared_meshes,'triangles':sum(self.prepared_meshes.values()),
                'newMeshBytes':sum((cache/(n+'.tj')).stat().st_size for n in self.prepared_meshes),
                'crossings':len(self.crossings),'facadeGaps':len(self.openings),**self.report}
        write(ART/'scene.json',encoded(report,True))
        print('Survey input',len(self.prepared_meshes),'new meshes,',report['triangles'],
              'new triangles,',len(q),'road triangles,',len(self.scene.lines),
              'placements,',round(report['newMeshBytes']/(1<<20),1),'MiB.',flush=True)
        print('Bake jobs at',WORK/'Bake.txt',flush=True)
        return q
