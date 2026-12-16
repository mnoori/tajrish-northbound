"""Pack a separate phone city using the Northbound decoder and an isolated work area.

The primary phone package is a read-only source of already optimized original
objects. New geometry comes from Survey's own meshes and measured sections.
"""
from __future__ import annotations
import argparse
from collections import Counter,defaultdict
import gzip
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import numpy as np
from scipy.spatial import cKDTree
from common import ART, ROOT, RUNTIME, HERE, filehash, encoded, write, dist
from survey import Survey
from world import keep_legacy, SKIP, Levels, cache
from mobile_data import OUT, WEB, STAGE, MAP_ARCHIVE, build as build_tables
from mobile_roads import tiles_for, compact_road, valley

SLIM=ROOT/'Tools'/'Pocket'/'slim.mjs'
TOOLS=Path(os.environ['LOCALAPPDATA'])/'Tajrish'/'Work'/'PocketTools'
JOB=STAGE/'job'
MATERIALS={
    'Stone':0,'White':0,'Solid':0,'Granite':0,'Road':1,'Tar':1,'Stripe':2,'Walk':3,
    'Pavers':3,'Sign':7,'RangeLight':7,'InteriorGlass':8,'Vitrine0':9,'Vitrine1':10,
    'Vitrine2':11,'Vitrine3':12,'Ink':13,'Signs':14,'DarkGlass':15,'Spandrel':15,
    'Metal':16,'Car':17,'Windscreen':18,'TaxiDoor':19,'Chrome':20,'StopStrip':21,
    'Light':22,'Glow':22,'Mountain':23,'Water':24,'Soil':25,'Facade':26,
    'Rubber':28,'Paint':30,'TurnStrip':31,'Uplands':32,'Thicket':32,
    'Wall':34,'Cement':34,'Brick':34,'Stucco':34,'Far':34,'Timber':34,'Thin':35}
SKIP_MATERIAL={'Glass','ShopGlass','Shadow','Pool','Rain','DustScreen','Dust','Haze','Mask',
               'Scrim','Silhouette','Glimmer','GlowVolume','Sunbeam','Fog','Halo','Pour',
               'Drop','Cone','SoftGlass','WaterFall','Crystal','LampGlass'}
VEHICLE={'Zard':'Aftab','Dena':'Pearl','Citrus':'Aftab','Slate':'SkyBlue','Lime':'Pearl'}
CARS={'Pearl','SkyBlue','Oxblood','Cedar','Aftab',*VEHICLE}
REDUCED={'Chenar':4,'CourtyardTree':2,'Shrub':2,'Cypress':2}
OMIT_ORIGINAL=SKIP|{'LongDivider','Alborz3','Alborz4'}
IDENTITY=[0.,0.,0.,0.,0.,0.,1.,1.,1.,174.]


def group(n):
    return re.sub(r'[0-9]+$','',n)


def alias(name):
    key=group(name)
    if name in CARS:
        return VEHICLE.get(name,name)+'Traffic'
    if key in REDUCED:
        suffix=name[len(key):]
        return key+str(int(suffix)%REDUCED[key]).zfill(len(suffix))
    if name in ('ShemiBus','ShahrBus'):
        return 'SurveyBus'
    if key=='AtlasRoad':
        return 'Valiasr8'+name[-2:]
    if key=='AtlasBlock':
        return 'BacklotSurvey'+name[-2:]
    if key=='AtlasDistant':
        return 'MahalleSurvey'+name[-2:]
    if key=='AtlasAlborz':
        return 'AlborzSurvey'+name[-1]
    return {'AtlasDivider':'LongDividerNorth','AtlasIsland':'LongDividerParkway',
            'AtlasSignal':'Valiasr870','AtlasReflector':'DrainReflector'}.get(name,name)


def unpack(path):
    """Return the existing model payload and instance stream without re-encoding."""
    raw=gzip.decompress(path.read_bytes())
    n=struct.unpack_from('<I',raw)[0]
    manifest=json.loads(raw[4:4+n]);off=4+n
    for header in manifest:
        name,nv,ni,count=header[:4]
        size=17*nv+ni*(2 if nv<65536 else 4)
        geometry=raw[off:off+size];off+=size
        locations=np.frombuffer(raw,'<f4',count=count*10,offset=off).reshape(count,10)
        off+=40*count
        yield header,geometry,locations
    assert off==len(raw)


def reduction(name,k,count):
    """Preserve silhouettes and lock survey boundaries. Errors in local metres."""
    key=group(name)
    if not count or k in SKIP_MATERIAL:
        return (0.,0.,0)
    if key=='AtlasRoad':
        return (.22,.009,0) if k=='Stripe' else (1.,0.,0)
    if key in ('AtlasSignal','AtlasDivider','AtlasReflector','AtlasStop','BacklotGround'):
        return (1.,0.,0)
    if key=='AtlasIsland':
        return (.22,.04,1)
    if key=='AtlasAlborz':
        return (.008,20.,1)
    if key in ('AtlasDistant','AtlasBlock'):
        return (.38,1.19,2)
    if key=='AtlasGuide':
        return (1.,0.,0) if k in ('White','Solid') else (.22,.034,2)
    if key in ('AtlasShop','AtlasOffice'):
        if k in ('White','InteriorGlass','Light'):
            return (1.,0.,0)
        return (.25,.113,2)
    if key=='AtlasSide':
        return (1.,0.,0) if k=='White' else (.34,.056,2)
    if key=='AtlasMellat':
        return (1.,0.,0) if k=='White' else (.22,.091,2)
    if key=='Hayat':
        return (.29,.085,2)
    if key=='ShemiBus':
        return (.28,.046,2) if k in ('Windscreen','DarkGlass','Car','AutoGlass') else (.082,.084,2)
    if k in ('White','Light','Stripe','Water'):
        return (1.,0.,0)
    if key in ('AtlasVanak','AtlasVanakArcade'):
        return (.41,.073,0)
    if key.startswith(('AtlasFoot','AtlasParkway','AtlasMirdamad')):
        return (.36,.063,2)
    return (.29,.092,2)


def encode(name,arrays):
    vertices=[];faces=[];mats=[];n=0
    for k,v,f in arrays:
        if not len(f):
            continue
        assert len(v)>0 and f.max()<len(v)
        vertices.append(v)
        faces.append(f.reshape(-1,3).astype('i4')+n)
        mats.append(np.full(len(v),MATERIALS.get(k,0),dtype='u1'))
        n+=len(v)
    assert n,name
    v=np.concatenate(vertices);f=np.concatenate(faces);ids=np.concatenate(mats)
    points=v['p'].astype(float)
    low=np.round(points.min(0),6)
    extent=np.round(np.maximum(1.e-5,points.max(0)-low),6)
    q=np.rint(np.clip((points-low)/extent,0.,1.)*65535).astype('<u2')
    normal=np.rint(np.clip(v['n'],-1.,1.)*127).astype('i1')
    color=v['c'][:,:3]&252
    uv=v['uv'].astype(float)
    for i in np.unique(ids):
        mask=ids==i
        if i in (1,3,6,34):
            uv[mask]-=np.floor(uv[mask].mean(axis=0))
        elif i not in (4,5,7,8,9,10,11,12,13,14,19,20,22,23,26,29,37,40,41,42,43):
            uv[mask]=0.
    uv=np.clip(np.nan_to_num(uv),-2048.,2048.).astype('<f2')
    body=b''.join([q.T.tobytes(),normal.T.tobytes(),ids.tobytes(),color.T.tobytes(),
                   uv.T.tobytes(),f.astype('<u2' if n<65536 else '<u4').tobytes()])
    assert len(body)==n*17+f.size*(2 if n<65536 else 4)
    return [alias(name),n,int(f.size),0,*low.tolist(),*extent.tolist()],body


class Phone:
    def __init__(self,web):
        self.web=Path(web)
        self.r=Survey()
        self.tiles=tiles_for(self.r)
        self.scan=cKDTree(self.r.center(self.r.s[::5]))
        self.parts={}
        self.instances=defaultdict(list)
        self.source=set()
        self.absent=set()
        self.stats=Counter()
        self.materials=Counter()
        self.actions=[]
        self.legacy()
        self.occupancy()

    def legacy(self):
        for header,blob,positions in unpack(self.web/'city.tjz'):
            name=header[0]
            if name in OMIT_ORIGINAL:
                continue
            # Keep every authored northern site and every mobile-specific
            # Chenar Row panel. Only discard the original southern bulb.
            self.parts[name]=(list(header),blob)
            mask=(positions[:,0]>-850.) | keep_legacy(positions[:,:2])
            self.instances[name].extend(positions[mask].tolist())
        assert 'ValiasrGuide0729' in self.parts
        for i in (5,36,37):
            assert 'Valiasr%02d'%i in self.parts
        self.stats['retainedModels']=len(self.parts)
        self.stats['retainedInstances']=sum(map(len,self.instances.values()))

    def occupancy(self):
        survey=[line.split() for line in (RUNTIME/'Survey.plan').read_text(encoding='utf8').splitlines()
                if line.strip()]
        shared=[line.split() for line in (RUNTIME/'Shared.plan').read_text(encoding='utf8').splitlines()
                if line.strip()]
        first=next(i for i,row in enumerate(survey) if row[0].startswith('AtlasValley'))
        rows=[q for q in shared+survey[:first] if q[0].startswith('Atlas')]+survey[first:]
        positions=np.array([[float(row[k]) for k in (1,2)] for row in rows])
        distance=self.scan.query(positions)[0]
        counts=Counter()
        for idx,row in enumerate(rows):
            name=row[0];key=group(name);label=alias(name)
            if name in ('SycamoreLitter','AtlasShemiran04') or key=='AtlasValley':
                continue
            values=list(map(float,row[1:11]))
            counts[key]+=1
            if key in ('CourtyardTree','Chenar','Cypress') and distance[idx]>92.:
                continue
            if key=='Shrub' and (distance[idx]>36. or (counts[key]%4==1 and distance[idx]<8.)):
                continue
            if key in ('TreeBase','Drain') and counts[key]%2:
                continue
            if name in CARS and distance[idx]<4.45 and values[2]<self.r.grade(positions[idx])+4.:
                continue
            if key=='Dokan':
                values[-1]=91.
            if key in ('AtlasShop','AtlasStop','AtlasReflector'):
                values[-1]=92.
            if key in ('Shrub','TreeBase','Drain','Cover'):
                values[-1]=46.
            if key in ('CourtyardTree','Cypress'):
                values[-1]=103.
            if key in ('Chenar','Hayat'):
                values[-1]=121.
            if name in CARS:
                values[-1]=102.
            if key in ('AtlasOffice','Imarat'):
                values[-1]=171.
            values[-1]=min(205.,max(35.,values[-1] or 205.))
            if label not in self.parts:
                if key=='AtlasRoad' or name.startswith('Atlas') or key=='Hayat' or label=='SurveyBus':
                    self.source.add('ShemiBus' if label=='SurveyBus' else name)
                else:
                    self.absent.add(name)
                    continue
            self.instances[label].append(values)
        assert not self.absent,sorted(self.absent)
        print('Plan',sum(map(len,self.instances.values())),'placements including',
              self.stats['retainedInstances'],'retained,',len(self.source),'source models',flush=True)

    def collect(self):
        for name in sorted(self.source):
            if group(name)=='AtlasRoad':
                index=int(name[-2:])
                yield name,compact_road(self.r,name,*self.tiles[index])
            else:
                yield name,[(k,v,f.reshape(-1,3)) for k,v,_,f in Levels.read(name)[0]]
        # Smaller terrain blocks bound the number of simultaneously visible
        # triangles on phones, independently of the desktop culling radius.
        for name,parts in valley(self.r):
            self.instances[name].append(IDENTITY[:])
            yield name,parts

    def prepare(self):
        JOB.mkdir(parents=True,exist_ok=True)
        with (JOB/'simplify.in').open('wb') as job:
            for name,parts in self.collect():
                actions=[]
                for k,v,f in parts:
                    if k not in MATERIALS:
                        self.materials[k]+=len(f)
                    ratio,error,flags=reduction(name,k,len(f))
                    if ratio<=0. or not len(f):
                        continue
                    target=max(6,round(len(f)*ratio))
                    reduce=target<len(f) and len(f)>24
                    if reduce:
                        job.write(struct.pack('<IIIIf',len(v),int(f.size),target*3,flags,error))
                        job.write(v['p'].astype('<f4').tobytes())
                        job.write(f.astype('<u4').tobytes())
                        self.stats['passes']+=1
                    actions.append((k,v,f,reduce))
                assert actions,name
                self.actions.append((name,actions))
        print('Simplifying',self.stats['passes'],'batches,',round((JOB/'simplify.in').stat().st_size/1048576,2),
              'MiB in isolated staging',flush=True)
        subprocess.run(['node',str(SLIM),str(TOOLS),str(JOB)],cwd=JOB,check=True)

    def shrink(self):
        with (JOB/'slim.out').open('rb') as result:
            for name,surfaces in self.actions:
                parts=[]
                for k,v,f,reduced in surfaces:
                    if reduced:
                        n=struct.unpack('<I',result.read(4))[0]
                        f=np.fromfile(result,'<u4',n).reshape(-1,3)
                        if not len(f):
                            continue
                    ids,idx=np.unique(f.ravel(),return_inverse=True)
                    parts.append((k,v[ids],idx.reshape(-1,3)))
                label=alias(name)
                assert label not in self.parts
                self.parts[label]=encode(name,parts)
            assert result.read(1)==b''
        self.actions.clear()

    def write(self):
        header=[];chunks=[]
        triangle=Counter();size=Counter();instances=Counter()
        for name in sorted(self.parts):
            h,body=self.parts[name]
            occupancy=np.asarray(self.instances[name],dtype='<f4').reshape(-1,10)
            assert np.isfinite(occupancy).all()
            h[3]=len(occupancy)
            header.append(h)
            encoded_instance=occupancy.tobytes()
            chunks.extend((body,encoded_instance))
            triangle[group(name)]+=int(h[2]//3)
            instances[group(name)]+=len(occupancy)
            size[group(name)]+=len(body)+len(encoded_instance)
        assert not set(self.instances).difference(self.parts)
        blob=json.dumps(header,separators=(',',':'),ensure_ascii=True).encode('utf8')
        raw=struct.pack('<I',len(blob))+blob+b''.join(chunks)
        body=gzip.compress(raw,compresslevel=8,mtime=0)
        write(OUT/'city.tjz',body)
        write(STAGE/'ledger.json',encoded(header))
        record={'format':'Northbound city.tjz','models':len(header),'sourceHash':filehash(self.web/'city.tjz'),
                'placements':sum(instances.values()),'triangles':sum(triangle.values()),
                'peakVertices':max(h[1] for h in header),'rawBytes':len(raw),'compressedBytes':len(body),
                'sha256':filehash(OUT/'city.tjz'),'modelTotals':dict(triangle),
                'instanceTotals':dict(instances),'bytesByGroup':dict(size),
                'fallbackMaterials':dict(self.materials),**dict(self.stats)}
        write(STAGE/'geometry.json',encoded(record,True))
        print('city.tjz',len(header),'models,',sum(instances.values()),'placements,',
              sum(triangle.values()),'unique triangles,',round(len(raw)/1048576,2),'MiB decoded,',
              round(len(body)/1048576,2),'MiB on disk',flush=True)
        print('Largest groups',size.most_common(11),'fallback',self.materials.most_common(9),flush=True)
        return record


def build(web=WEB,archive=MAP_ARCHIVE,geometry_only=False):
    if not geometry_only:
        build_tables(web,archive)
    phone=Phone(web)
    phone.prepare()
    phone.shrink()
    return phone.write()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--web',type=Path,default=WEB)
    parser.add_argument('--archive',type=Path,default=MAP_ARCHIVE)
    parser.add_argument('--geometry-only',action='store_true')
    build(**vars(parser.parse_args()))
