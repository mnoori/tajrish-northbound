"""Compile the directed game graph and a separately attributable street survey."""
from __future__ import annotations
import argparse
from dataclasses import dataclass
import json
import math
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
from shapely.geometry import LineString, Point

from alignment import (A_S, A_N, Trace, base, crossover, expansion, legacy, terrain_profile,
                       source_chain, vertical, distances, at, project)
from common import (ART, DRIVE, RUNTIME, SOURCE, DEM_META, ORIGIN, ORIGIN_ID, OSM,
                    SOUTH, LINK, EAST, RING, NORTH, DECK, SELECTED,
                    cumulative, dist, unit, rotate, filehash, xy, latlon, load_source,
                    write, encoded)

COLUMNS=['sM','northM','eastM','upM','tangentNorth','tangentEast','curvaturePerM',
         'gradeRatio','roadLeftM','roadRightM','crossfallRatio','designSpeedMps']

@dataclass
class Edge:
    key: str
    source: str
    target: str
    alignment: Trace
    ways: tuple
    status: str
    label: tuple
    old: tuple | None = None


def build_edges(ways,field):
    a,d,turn_s=crossover(1)
    c,b,turn_n=crossover(-1)
    assert a<b<A_S<A_N<c<d<base.Bstart
    graph={}
    def add(key,start,end,trace,ids,status,en,fa,old=None):
        graph[key]=Edge(key,start,end,trace,ids,status,(en,fa),old)
    def existing(key,start,end,s0,s1,ids,en,fa):
        add(key,start,end,legacy(s0,s1),ids,'existing',en,fa,(s0,s1))
    existing('start','tajrish','south-in',0.,a,SOUTH[:2],'Tajrish Square','میدان تجریش')
    existing('thru-s','south-in','south-out',a,b,(SOUTH[1],),'Valiasr south','ولیعصر به جنوب')
    existing('gardens','south-out','homayouni-s',b,A_S,SOUTH[1:5],'Ferdows Garden','باغ فردوس')
    existing('crescent','homayouni-s','homayouni-n',A_S,A_N,(),'Crescent return','دوربرگردان هلال')
    existing('museum','homayouni-n','north-in',A_N,c,NORTH[16:21],'Cinema Museum','موزه سینما')
    existing('thru-n','north-in','north-out',c,d,(NORTH[20],),'Valiasr north','ولیعصر به شمال')
    existing('home','north-out','tajrish-in',d,base.Bstart,NORTH[20:],'Tajrish approach','ورودی تجریش')
    existing('square','tajrish-in','tajrish',base.Bstart,base.L,(),'Tajrish roundabout','گردش در میدان تجریش')
    add('early-return','south-in','north-out',turn_s,(),'opening','Return to Tajrish','بازگشت به تجریش')
    add('turn-south','north-in','south-out',turn_n,(),'opening','Return to Ferdows','بازگشت به باغ فردوس')
    study=expansion(ways,field)
    def road(key,start,end,ids,en,fa):
        add(key,start,end,study[key],ids,'study',en,fa)
    road('down','homayouni-s','parkway-fork',SOUTH[4:]+LINK,'Mahmoudiyeh to Parkway','محمودیه تا پارک‌وی')
    road('return','parkway-fork','parkway-merge',LINK+NORTH[13:15],'Parkway return','بازگشت از پارک‌وی')
    road('up','parkway-merge','homayouni-n',NORTH[14:17],'Mahmoudiyeh north','محمودیه به شمال')
    # Two co-located ports at one signal keep EAST and NORTH movements
    # independent. A path can only switch at the authored turn or merge.
    road('crossEast','parkway-fork','signal-east',LINK,'Eastbound connector','کنارگذر شرقی')
    road('east','signal-east','vanak-in',EAST,'Modarres · Jordan · Haghani','مدرس، جردن، حقانی')
    road('entry','vanak-in','vanak-exit',RING[:1],'Vanak Square','میدان ونک')
    road('orbit','vanak-exit','vanak-in',RING[1:],'Vanak circle','گردش در میدان ونک')
    road('north','vanak-exit','signal-north',NORTH[:13],'Valiasr · Mellat Park','ولیعصر، پارک ملت')
    road('crossNorth','signal-north','parkway-merge',NORTH[13:15],'Parkway north','پارک‌وی به شمال')
    return graph


TO_SOUTH=['start','thru-s','gardens']
TO_NORTH=['museum','thru-n','home','square']
TO_VANAK=['down','crossEast','east','entry']
FROM_VANAK=['north','crossNorth','up']
ROUTES={
    'avenue':TO_SOUTH+['crescent']+TO_NORTH,
    'opening':['start','early-return','home','square'],
    'parkway':TO_SOUTH+['down','return','up']+TO_NORTH,
    'vanak':TO_SOUTH+TO_VANAK+FROM_VANAK+TO_NORTH,
    'circle':TO_SOUTH+TO_VANAK+['orbit','entry']+FROM_VANAK+TO_NORTH,
    'ferdows':['gardens','crescent','museum','turn-south'],
}
# Existing and planned south-end layouts are mutually exclusive.
EXISTING={'existing','opening'}


def verify_directions(src,ways):
    """Reject forbidden via-way, via-node and access movements on chosen paths."""
    approaches={'parkway':SOUTH+LINK+NORTH[13:],
                'vanak':SOUTH+LINK+EAST+RING[:1]+NORTH,
                'circle':SOUTH+LINK+EAST+RING+RING[:1]+NORTH}
    selected=set().union(*map(set,approaches.values()))
    ref=[rel for rel in src['restrictions']
         if any(k=='w' and i in selected for role,k,i in rel['members'])]
    for i in selected:
        tags=ways[i]['tags']
        access=next((tags[k] for k in ('motorcar','motor_vehicle','vehicle','access') if k in tags),'yes')
        assert access in ('yes','permissive','designated') and tags['highway']!='busway',i
        assert tags.get('oneway')=='yes' or tags.get('junction')=='roundabout',i
        assert not any(k.endswith(':conditional') for k in tags),('Review conditional access',i)
    for key,seq in approaches.items():
        # An exit halfway down a way (Modarres) is just as valid as an endpoint.
        for u,v in zip(seq,seq[1:]):
            assert ways[v]['nodes'][0] in ways[u]['nodes'],(key,u,v)
        for rel in ref:
            t=rel['tags']
            if set(t.get('except','').split(';'))&{'motorcar','motor_vehicle'}:
                continue
            rule=t.get('restriction:motorcar',t.get('restriction:motor_vehicle',t.get('restriction')))
            assert rule and rule.startswith(('no_','only_')),rel
            via=[i for role,k,i in rel['members'] if role=='via' and k=='w']
            node=[i for role,k,i in rel['members'] if role=='via' and k=='n']
            for j,(u,v) in enumerate(zip(seq,seq[1:])):
                if not any(role=='from' and k=='w' and i==u for role,k,i in rel['members']):
                    continue
                if node and ways[v]['nodes'][0] not in node:
                    continue
                if tuple(via)!=seq[j+1:j+1+len(via)] or j+1+len(via)>=len(seq):
                    continue
                next_way=seq[j+1+len(via)]
                target=any(role=='to' and k=='w' and i==next_way for role,k,i in rel['members'])
                if target==rule.startswith('no_'):
                    raise ValueError(f'Blocked {key} movement at OSM relation {rel["id"]}')
    return ref


def way_ranges(edge, ways):
    """Project source boundaries in travel order. Missing lane counts stay null."""
    if not edge.ways:
        return []
    track=LineString(edge.alignment.p[:,:2])
    d=[0.]
    for i in edge.ways[1:]:
        boundary=Point(xy(ways[i]['ll'][0]))
        d.append(track.project(boundary))
    d.append(edge.alignment.length)
    if np.any(np.diff(d)<-.01):
        raise ValueError('Reversed source span '+edge.key)
    spans=[]
    for i,s0,s1 in zip(edge.ways,d,d[1:]):
        if s1-s0<.05:
            continue
        tags=ways[i]['tags']
        lanes=tags.get('lanes','')
        speed=tags.get('maxspeed','')
        spans.append({'way':i,'fromM':round(s0,4),'toM':round(s1,4),
                      'lanes':int(lanes) if lanes.isdigit() else None,
                      'maxspeedKph':int(speed) if speed.isdigit() else None,
                      'class':tags['highway']})
    return spans


def profile(edge,spans):
    t=edge.alignment
    if edge.old:
        a,b=edge.old
        sample=np.linspace(a,b,len(t.s))
        left=base.inner(sample)
        right=base.width(sample)
        speed=np.full_like(t.s,50.)
        fall=.012
    elif edge.status=='opening':
        # Clear route envelope within the throat, not another parallel lane.
        left=np.full_like(t.s,1.94)
        right=np.full_like(t.s,2.42)
        speed=np.full_like(t.s,15.)
        fall=0.
    else:
        # A design envelope is needed even with no lane survey. Leave the real
        # count nullable in the source span and never infer a traffic rule.
        half=np.full_like(t.s,3.35)
        speed=np.full_like(t.s,45.)
        for part in spans:
            select=(t.s>=part['fromM']-.02)&(t.s<=part['toM']+.02)
            n=part['lanes']
            if n is None:
                n=1 if part['class'].endswith('_link') else 2
            half[select]=max(2.32,1.55*n+.14)
            if part['maxspeedKph']:
                speed[select]=min(50.,part['maxspeedKph'])
        if edge.key in ('entry','orbit'):
            half[:]=4.74
        if edge.key in ('crossEast','crossNorth','return'):
            speed[:]=25.
        if edge.key in ('down','up'):
            # Build around the travelled centre. The inside shoulder follows
            # the existing district's asymmetric 4.497/4.82 cross section.
            half=np.minimum(half,4.82)
        half=gaussian_filter1d(half,12/(t.length/(len(t.s)-1)),mode='nearest')
        left=half.copy()
        if edge.key in ('down','up'):
            left=np.minimum(left,4.497)
        right=half.copy()
        fall=.012
    # Local design cap only. Route-specific braking is solved by reader.py.
    cap=np.minimum(speed/3.6,np.sqrt(2.08/np.maximum(abs(t.k),1.e-5)))
    return np.column_stack([t.s,t.p,t.t,t.k,t.grade,left,right,
                            np.full_like(t.s,fall),cap]).astype('<f4')


def compile_graph(edges,ways,source):
    blocks=[]
    nodes={}; rows={}; idx=0
    for key,edge in edges.items():
        trace=edge.alignment
        for port,index,group in ((edge.source,0,'out'),(edge.target,-1,'in')):
            xyz=trace.p[index]
            if port not in nodes:
                nodes[port]={'xyz':xyz.round(6).tolist(),'in':[],'out':[]}
            assert dist(xyz-nodes[port]['xyz'])<.001
            nodes[port][group].append(key)
        spans=way_ranges(edge,ways)
        matrix=profile(edge,spans)
        blocks.append(matrix.tobytes())
        rows[key]={'from':edge.source,'to':edge.target,'names':edge.label,
                   'status':edge.status,'startRow':idx,'rows':len(matrix),
                   'lengthM':round(trace.length,5),
                   'climbM':round(float(np.maximum(0.,np.diff(trace.p[:,2])).sum()),4),
                   'elevationRangeM':round(float(np.ptp(trace.p[:,2])),4),
                   'minRadiusM':round(1/float(np.max(abs(trace.k))),4) if max(abs(trace.k))>1.e-6 else None,
                   'peakGradePct':round(float(max(abs(trace.grade)))*100,4),
                   'legacyStationsM':None if not edge.old else [round(v,6) for v in edge.old],
                   'sourceSpans':spans}
        idx+=len(matrix)
    axes={'originOSM':ORIGIN_ID,'originWGS84':ORIGIN,'units':'metres',
          'x':'north','y':'east','z':'up from Tajrish game origin',
          'azimuth':'clockwise from north','station':'planar arc length',
          'projection':'WGS84 to local ECEF tangent at ellipsoidal height zero'}
    routes={k:{'path':v,'lengthM':round(sum(edges[i].alignment.length for i in v),3),
               'status':'study' if any(edges[i].status=='study' for i in v)
                        else 'opening' if any(edges[i].status=='opening' for i in v) else 'existing'}
            for k,v in ROUTES.items()}
    return {'format':'tajrish.corridor.v1','runtimeEnabled':False,'frame':axes,
            'runtimeAdapter':{'layer':'Survey','route':'vanak','path':'Survey.tsv',
                              'markers':'Survey.txt','grade':'Grade.bin','boundaries':'Curbs.tsv',
                              'road':'Survey.road','note':'Offline graph. The game loads the fitted loop and contact mesh.'},
            'sampleFile':'profiles.bin','dtype':'float32 little endian','columns':COLUMNS,'rows':idx,
            'nodes':nodes,'edges':rows,'routes':routes,
            'portConflicts':[{'id':'parkway-east','ports':['signal-east','signal-north'],
                              'sourceNode':1659643591,'control':'traffic_signals','phases':None}],
            'variants':{'existing':{'exclude':[k for k,e in edges.items() if e.status=='study']},
                        'study':{'exclude':['crescent']}},
            'attribution':OSM,'survey':source['meta']['replicationUTC'],
            'terrain':DEM_META['credit'],'sourceSHA256':filehash(SOURCE)},b''.join(blocks)


def science(src,ways,field,edges):
    """Keep the observed traffic and map details distinct from fitted surfaces."""
    restrictions=verify_directions(src,ways)
    p0=edges['down'].alignment.p[0,:2]
    p1=edges['up'].alignment.p[-1,:2]
    route_ways=set(SOUTH+LINK+EAST+RING+NORTH)
    used={}
    for ids in [SOUTH,LINK,EAST,RING,NORTH]:
        for j,i in enumerate(ids):
            n=ways[i]['nodes']
            if j<len(ids)-1:
                n=n[:n.index(ways[ids[j+1]]['nodes'][0])+1]
            for k in n:
                used.setdefault(k,[]).append(i)
    geometries={key:LineString(e.alignment.p[:,:2]) for key,e in edges.items()
                if e.status=='study'}
    structures=[];junctions=[];stops=[]
    for i,w in ways.items():
        tag=w['tags']; h=tag.get('highway')
        if not h or i in route_ways:
            continue
        shared=[k for k in w['nodes'] if k in used]
        if shared and h not in ('path','footway','crossing','steps','cycleway','pedestrian'):
            for k in sorted(set(shared)):
                pos=w['nodes'].index(k)
                point=xy(w['ll'][pos])
                junctions.append({'node':k,'way':i,'joins':used[k],'xy':point.round(4).tolist(),
                                  'class':h,'names':[tag.get('name:en'),tag.get('name')],
                                  'direction':tag.get('oneway'),'access':tag.get('access'),
                                  'motor_vehicle':tag.get('motor_vehicle'),'turn:lanes':tag.get('turn:lanes')})
        if not (tag.get('bridge') not in (None,'no') or tag.get('tunnel') not in (None,'no') or tag.get('layer','0')!='0'):
            continue
        q=LineString(xy(w['ll']))
        for key,g in geometries.items():
            if not g.intersects(q):
                continue
            cut=g.intersection(q)
            if cut.geom_type!='Point':
                continue
            p=np.array(cut.coords[0])
            layer=int(tag.get('layer',-1 if 'tunnel' in tag else 1))
            kind='tunnel' if layer<0 else 'footbridge' if h in ('footway','steps','path') else 'bridge'
            deck_delta={'tunnel':-8.2,'footbridge':6.1,'bridge':7.2}[kind]
            z=vertical(p[None],field)[0]
            structures.append({'way':i,'key':key,'edgeStationM':round(g.project(cut),3),
                'atXY':p.round(4).tolist(),'kind':kind,'layer':layer,
                'name':tag.get('name:en',tag.get('name')),'surfaceZ':round(float(z),4),
                'designOffsetM':deck_delta,'crossingPortal':False})
    for observed in src['nodes']:
        tag=observed['tags']
        if tag.get('public_transport') not in ('platform','stop_position','station') and tag.get('highway')!='bus_stop':
            continue
        p=xy(observed['ll'])
        q=Point(p)
        k=min(geometries,key=lambda key:geometries[key].distance(q))
        g=geometries[k]
        if g.distance(q)<45.:
            stops.append({'node':observed['id'],'names':[tag.get('name:en'),tag.get('name')],
                          'atXY':p.round(4).tolist(),'kind':tag.get('public_transport',tag.get('highway')),
                          'edge':k,'atM':round(g.project(q),3),'offsetM':round(g.distance(q),2)})
    controls=[n for n in src['nodes'] if n['id'] in used and
              (n['tags'].get('highway') in ('traffic_signals','crossing','give_way','stop') or 'barrier' in n['tags'])]
    axes={}
    for name,ids in [('south',SOUTH),('link',LINK),('east',EAST),('ring',RING),('north',NORTH)]:
        q,r,s=source_chain(ways,ids)
        axes[name]={'from':r[0],'to':r[-1],'lengthM':round(s[-1][2],4),
                    'ranges':[[i,round(a,4),round(b,4)] for i,a,b in s]}
    return {'map':src['meta'],'ways':{str(i):ways[i]['tags'] for i in sorted(SELECTED)},
            'axes':axes,'turnRestrictions':restrictions,'controls':controls,
            'intersections':junctions,'gradeSeparation':structures,'busStops':stops,
            'assumptions':['Lane counts, widths, speed limits and permitted turn details may be missing.',
                           'Null means no usable source tag. Route choices and modelled widths are design decisions.',
                           'Bridge heights and tunnel offsets are illustrative. The level of the source way is retained.',
                           'A mapped street intersection does not introduce a playable side road.',
                           'BRT stops mark observations, not a verified current timetable.']}


def metrics(edges,graph,ways,observations):
    s=0.;max_gap=0.;max_angle=0.;max_grade=0.
    for p,port in graph['nodes'].items():
        assert port['in'] and port['out'],('Dead end',p)
        for ka in port['in']:
            for kb in port['out']:
                a,b=edges[ka].alignment,edges[kb].alignment
                max_gap=max(max_gap,float(dist(a.p[-1]-b.p[0])))
                max_angle=max(max_angle,float(np.degrees(np.arccos(np.clip(a.t[-1]@b.t[0],-1.,1.)))))
                max_grade=max(max_grade,float(abs(a.grade[-1]-b.grade[0])))
                s+=1
    assert max_gap<.001 and max_angle<.01 and max_grade<.006,(max_gap,max_angle,max_grade)
    for route in ROUTES.values():
        for i,j in zip(route,route[1:]+route[:1]):
            assert edges[i].target==edges[j].source,(i,j)
    study=[e.alignment for e in edges.values() if e.status=='study']
    grade=max(float(max(abs(t.grade))) for t in study)
    radius=1./max(float(max(abs(t.k))) for t in study)
    assert grade<.081 and radius>9.28
    a,b=edges['down'].alignment,edges['up'].alignment
    separation=float(cKDTree(a.p[:,:2]).query(b.p[:,:2])[0].min())
    assert separation>10.
    for k,e in edges.items():
        assert LineString(e.alignment.p[:,:2]).is_simple,k
        assert np.max(abs(np.linalg.norm(e.alignment.t,axis=1)-1.))<1e-6
    # Fit residuals to input vertices. No claims about geodetic survey accuracy.
    residual=[]
    for ids,keys in [(EAST,['east']),(RING,['entry','orbit']),(NORTH[:13],['north']),
                     (SOUTH[4:]+LINK,['down','crossEast']), (NORTH[13:17],['crossNorth','up'])]:
        ref,_,_=source_chain(ways,ids)
        fitted=LineString(np.vstack([edges[k].alignment.p[:,:2] for k in keys]))
        residual.extend(fitted.distance(Point(p)) for p in ref if 0.01<fitted.project(Point(p))<fitted.length-.01)
    data={'directedEdges':len(edges),'ports':len(graph['nodes']),'edgeTransitions':int(s),
          'maxJoinGapM':round(max_gap,7),'maxJoinHeadingDegrees':round(max_angle,7),
          'maxJoinGradeDelta':round(max_grade,7),'minApproachSeparationM':round(separation,4),
          'maxStudyGradePct':round(100*grade,4),'minStudyRadiusM':round(radius,4),
          'requiredPeakBicycleSteerDeg':round(float(np.degrees(np.arctan(2.654/radius))),3),
          'fittedSourceNodes':len(residual),'rmsInputOffsetM':round(float(np.mean(np.square(residual))**.5),3),
          'maxInputOffsetM':round(float(max(residual)),3),
          'mappedGradeCrossings':len(observations['gradeSeparation']),
          'mappedRestrictionsReviewed':len(observations['turnRestrictions']),
          'sourceWays':len(observations['ways']),
          'laneCountKnownWays':sum('lanes' in w for w in observations['ways'].values()),
          'coordinateRoundTripM':round(float(max(np.max(dist(xy(latlon(t.p[:,:2]))-t.p[:,:2])) for t in study)),9)}
    return data


def solve():
    src,ways=load_source()
    field=terrain_profile()
    edges=build_edges(ways,field)
    graph,profiles=compile_graph(edges,ways,src)
    info=science(src,ways,field,edges)
    checks=metrics(edges,graph,ways,info)
    return graph,profiles,info,checks,edges,field


def main():
    import hashlib
    graph,profiles,info,checks,_,_=solve()
    graph['profilesSHA256']=hashlib.sha256(profiles).hexdigest()
    write(RUNTIME/'profiles.bin',profiles)
    write(RUNTIME/'graph.json',encoded(graph,True))
    write(ART/'streets.json',encoded(info,True))
    write(ART/'checks.json',encoded(checks,True))
    print(encoded(checks,True))


if __name__=='__main__':
    main()
