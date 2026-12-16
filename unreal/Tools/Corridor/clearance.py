"""Static geometry audit against the linked Survey scene and Unreal material set."""
from __future__ import annotations
import json
from collections import Counter
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from world import *


class Audit:
    def __init__(self):
        self.r=Survey()
        self.s=stations(START,INTERVALS[24]+self.r.delta,.36)
        self.net=cKDTree(self.r.center(self.s))
        self.issues=[]
        self.point_samples=0
        self.onroad=[]
        self.disappear=[]
        self.materials=set()
        self.mat_root=ROOT/'Content'/'Tehran'/'Materials'
        self.asset_root=ROOT/'Content'/'Tehran'/'Objects'
        self.extents=[]

    def closest(self,p):
        points=np.asarray(p)[...,:2]
        d,i=self.net.query(points)
        s=self.s[i]
        s+=np.sum((points-self.r.center(s))*self.r.tangent(s),axis=-1)
        q=points-self.r.center(s)
        side=np.sum(q*self.r.right(s),axis=-1)
        return d,s,side

    def intrusion(self,name,points,low=.051,high=2.24):
        self.point_samples+=len(points)
        near=self.net.query(points[:,:2],distance_upper_bound=4.41)[0]<4.41
        if not near.any():
            return
        p=points[near]
        distance,s,d=self.closest(p)
        z=p[:,2]-self.r.grade(p[:,:2])
        safe=(s>self.s[0]+1.)&(s<self.s[-1]-1.)
        mask=safe&(d> -4.147)&(d<1.291)&(z>low)&(z<high)
        if mask.any():
            self.issues.append([name,int(mask.sum()),float(s[mask].min()),
                                float(s[mask].max()),float(z[mask].min()),float(z[mask].max())])

    def inspect(self,name,maxD):
        parts=Levels.read(name)[0]
        bounds=[]
        for k,v,_,f in parts:
            self.materials.add(k)
            assert np.isfinite(v['p']).all() and np.isfinite(v['n']).all(),name
            if not len(f):
                continue
            p=v['p'].astype(float)
            bounds.extend([p.min(0),p.max(0)])
            if not name.startswith(('AtlasRoad','AtlasAlborz','AtlasShemiran','AtlasValley')):
                self.intrusion(name+'/'+k,p[np.unique(f)])
            if name.startswith(('AtlasFoot','AtlasMirdamad','AtlasParkway','AtlasGuide')):
                # Include the centers of long members, in addition to vertices.
                tri=p[f.reshape(-1,3)]
                self.intrusion(name+'/'+k+' mid',tri.mean(1),high=4.38)
            if name.startswith(('AtlasAlborz','AtlasValley')):
                tri=p[f.reshape(-1,3)]
                probe=tri.mean(1)
                self.intrusion(name+'/'+k,probe,-.16,650.)
        bounds=np.stack(bounds)
        radius=float(dist(np.ptp(bounds[:,:2],axis=0))*.5)
        self.extents.append((name,round(radius,3),maxD))
        if maxD and radius+50.>maxD:
            self.disappear.append((name,int(round(radius)),maxD))

    def props(self,rows):
        # A conservative world-space mask over the vehicle envelope. Ignore
        # painted overlays, drain covers and discarded leaves below the tires.
        pos=[];selected=[]
        for row in rows:
            name=row[0]
            if float(row[1])>-910. or int(row[12])&2 or name in {'Cover','Drain','SycamoreLitter'}:
                continue
            pos.append(np.asarray(row[1:4],dtype=float))
            selected.append(row)
        p=np.asarray(pos)
        distance,s,d=self.closest(p)
        mask=(distance<16.)& (s>START+1.)&(s<self.s[-1]-1.)
        shapes={}
        handled=0
        for i in np.flatnonzero(mask):
            row=selected[i];key=row[0]
            if key.startswith(('AtlasStop','TreeBase','AtlasReflector','Dokan')):
                continue
            if key not in shapes:
                data=Levels.read(key)[0]
                points=np.vstack([v['p'] for k,v,_,f in data])
                low=points[(points[:,2]>.015)&(points[:,2]<2.75)]
                shapes[key]=np.unique(low,axis=0)
            q=shapes[key]
            if not len(q):
                continue
            # Restrict to the convex support in the direction of the road.
            tr=rot(*map(float,row[4:7]))*np.array(row[7:10],dtype=float)
            right=self.r.right(s[i])@tr[:2]
            value=q@right+d[i]
            candidate=(value>-4.205)&(value<1.346)
            if candidate.any():
                self.intrusion(key,q[candidate]@tr.T+p[i])
            handled+=1
        return handled

    def shapes(self):
        blocks=np.loadtxt(RUNTIME/'Survey.obstacles')
        x,y,dx,dy,yaw=blocks.T
        distance,s,d=self.closest(blocks[:,:2])
        a=np.radians(yaw-self.r.az(s))
        support=dx*abs(np.sin(a))+dy*abs(np.cos(a))
        margin=np.where(d<0.,-4.12-d-support,d-support-1.29)
        mask=(distance<8.)&(s>self.s[0]+2.)&(s<self.s[-1]-2.)&(dx<1.1)&(dy<1.1)
        j=mask&(margin<0.)
        collisions=[[float(u),float(y),float(m)] for u,y,m in zip(s[j],d[j],margin[j])]
        return collisions,int(mask.sum())

    def check(self):
        report=json.loads((ART/'scene.json').read_text(encoding='utf8'))
        manifest=sorted(name.strip()[4:] for name in (RUNTIME/'Bake.txt').read_text().split(','))
        assert manifest==sorted(report['newMeshes'])
        rows=[line.split() for tag in ('Shared','Survey') for line in
              (RUNTIME/(tag+'.plan')).read_text(encoding='utf8').splitlines() if line.strip()]
        assert all(len(row)==13 for row in rows)
        names=set(row[0] for row in rows)
        missing=sorted(n for n in names if n not in manifest and not (self.asset_root/(n+'.uasset')).is_file())
        print('Meshes',len(manifest),'references',len(names),'rows',len(rows),'missing',missing,flush=True)
        static={row[0]:float(row[10]) for row in rows if row[0].startswith('Atlas') and int(row[12])&2}
        for key in manifest:
            if key in static:
                self.inspect(key,static[key])
            else:
                self.materials.update(k for k,*_ in Levels.read(key)[0])
        print('Visibility',self.disappear,'static',self.issues[:25],flush=True)
        actors=self.props(rows)
        collisions,hits=self.shapes()
        materials=sorted(k for k in self.materials if not (self.mat_root/('M_'+k+'.uasset')).exists())
        result={'surveySHA256':filehash(RUNTIME/'Survey.plan'),'manifestSHA256':filehash(RUNTIME/'Bake.txt'),
                'allMeshes':len(names),'newMeshes':len(manifest),'sourceRows':len(rows),
                'missingOriginalAssets':missing,'absentMaterialKeys':materials,'materials':sorted(self.materials),
                'nearRoadProps':actors,'clearanceSamples':self.point_samples,
                'possibleVehicleIntrusions':self.issues,'smallObstaclesNearRoad':hits,
                'possibleObstacleIntrusions':collisions,'shortVisibilityDistances':self.disappear}
        write(ART/'scene-checks.json',encoded(result,True))
        print('Near props',actors,'obstacles',hits,collisions[:12],'materials',materials,
              'intrusions',len(self.issues),self.issues[-10:],flush=True)
        assert not missing and not materials
        assert not self.issues and not collisions
        assert not self.disappear


if __name__=='__main__':
    Audit().check()
