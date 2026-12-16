"""Extract route geography once, offline, with original node and way identity.

Uses the cached public Geofabrik extract. No geocoding calls, uploads or edits
to the studio's base map. Geometries retain whole ways for forensic comparison.
"""
from __future__ import annotations
import argparse
import json
import osmium
from common import ART, MAP, PBF, OSM, SELECTED, SOURCE, filehash, write, gz, encoded

# Context on each side of the studied roads; not a clipping box for source ways.
BOUNDS = (35.749,51.393,35.8145,51.438)
GEOMETRY = ('highway','public_transport','leisure','landuse','natural','waterway','building','bridge','tunnel')
NAME = {'name','name:fa','name:en','loc_name','ref'}
TAGS = set(GEOMETRY)|set('junction service surface maxspeed sidewalk layer level width access motorcar vehicle motor_vehicle bus psv busway lit incline covered barrier area height min_height building:levels building:part route lanes oneway turn parking foot bicycle crossing'.split())
NODE = {'highway','railway','public_transport','barrier','traffic_sign','crossing','entrance','junction','amenity','direction','place'}
PREFIX = ('restriction:','lanes:','turn:','oneway:','change:','destination:','maxspeed:',
          'motor_vehicle:','motorcar:','vehicle:','access:','bus:','psv:','busway:','traffic_signals:',
          'crossing:','cycleway:','sidewalk:','barrier:','parking:','width:')
LABELS = {'park','garden','playground','recreation_ground','grass','forest','wood','tree_row','water','meadow','orchard','pitch','scrub','grassland'}


def inside(p):
    s,w,n,e=BOUNDS
    return s<=p.lat<=n and w<=p.lon<=e


def tags(t, keys, can_name):
    keep=keys|NAME if can_name else keys
    return {k:v for k,v in t.items() if k in keep or k.startswith(PREFIX)}


def extract(pbf):
    digest=filehash(pbf,'md5')
    source_hash=json.loads((MAP/'BusStops.json').read_text(encoding='utf8'))['extractMD5']
    if digest!=source_hash:
        raise ValueError('Cached PBF differs from the base survey. Supply the matching extract.')
    reader=osmium.io.Reader(str(pbf))
    timestamp=reader.header().get('osmosis_replication_timestamp')
    reader.close()
    print('Geofabrik', timestamp, digest, flush=True)
    wanted = osmium.osm.WAY | osmium.osm.NODE | osmium.osm.RELATION
    q=osmium.FileProcessor(str(pbf),wanted).with_locations('flex_mem').with_filter(
        osmium.filter.KeyFilter(*sorted(set(GEOMETRY)|NODE|{'restriction','restriction:motorcar','restriction:motor_vehicle','type'})))
    roads=[]; nodes=[]; relations=[]; ids=set()
    for a in q:
        if a.is_node():
            if not a.location.valid() or not inside(a.location):
                continue
            t=dict(a.tags)
            if not set(t)&NODE:
                continue
            if t.get('amenity') not in (None,'bus_station','taxi','cinema','theatre','parking','fuel') and not set(t)&(NODE-{'amenity'}):
                continue
            public='public_transport' in t or t.get('highway')=='bus_stop' or t.get('amenity') in ('bus_station','cinema','theatre') or 'place' in t
            nodes.append({'id':a.id,'ll':[a.location.lat,a.location.lon],
                          'tags':tags(t,NODE|TAGS,public)})
        elif a.is_way():
            if len(a.nodes)<2 or not a.nodes[0].location.valid():
                continue
            p=a.nodes[0]
            if not (35.70<=p.lat<=35.88 and 51.34<=p.lon<=51.50) and a.id not in SELECTED:
                continue
            if a.id not in SELECTED and not any(inside(k) for k in a.nodes if k.location.valid()):
                continue
            t=dict(a.tags)
            if not (set(t)&{'highway','public_transport','building','bridge','waterway','tunnel'}
                    or set(t.values())&LABELS):
                continue
            public='highway' in t or 'public_transport' in t or 'leisure' in t or 'waterway' in t
            if any(not k.location.valid() for k in a.nodes):
                if a.id in SELECTED:
                    raise ValueError('Missing route node in source way '+str(a.id))
                continue
            roads.append({'id':a.id, 'nodes':[k.ref for k in a.nodes],
                          'll':[[k.lat,k.lon] for k in a.nodes],
                          'tags':tags(t,TAGS,public)})
            ids.add(a.id)
        elif a.is_relation():
            if a.tags.get('type')!='restriction' or not any(k.type=='w' and k.ref in ids for k in a.members):
                continue
            relations.append({'id':a.id, 'members':[[k.role,k.type,k.ref] for k in a.members],
                              'tags':tags(dict(a.tags),{'type','restriction','except'},False)})
    missing=SELECTED-ids
    if missing:
        raise ValueError('Missing corridor source ways '+str(sorted(missing)))
    obj={'meta':{**OSM, 'replicationUTC':timestamp, 'extractMD5':digest,
                 'extentS_W_N_E':BOUNDS, 'coordinateOrder':'latitude,longitude',
                 'filters':'Selected street, terrain, footprint, landmark, signal, access and turn fields. Whole ways retained.'},
         'ways':roads,'nodes':nodes,'restrictions':relations}
    write(SOURCE,gz(obj))
    summary={**obj['meta'],'sourceSHA256':filehash(SOURCE), 'ways':len(roads),'nodes':len(nodes),'restrictions':len(relations)}
    write(ART/'survey.json',encoded(summary,True))
    print(encoded(summary,True))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--pbf',default=PBF,type=type(PBF))
    extract(parser.parse_args().pbf)
