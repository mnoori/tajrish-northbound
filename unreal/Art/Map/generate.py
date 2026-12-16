"""Build the plan and station table offline with Python 3.10+ and the adjacent OSM subset."""
from pathlib import Path
from math import atan2, cos, degrees, hypot, radians, sin, sqrt
import csv
import json
from xml.etree import ElementTree
from xml.sax.saxutils import escape

BASE = Path(__file__).resolve().parent
source = json.loads((BASE / 'osm-tajrish.json').read_text(encoding='utf-8'))
nodes, ways = source['nodes'], source['ways']
A = 6378137.0
F = 1 / 298.257223563
E2 = F * (2 - F)
LAT0, LON0 = nodes['26817301']
phi, lam = map(radians, (LAT0, LON0))
S, C, s, c = sin(phi), cos(phi), sin(lam), cos(lam)


def ecef(lat, lon):
    p, l = radians(lat), radians(lon)
    v = A / sqrt(1 - E2 * sin(p)**2)
    return v * cos(p) * cos(l), v * cos(p) * sin(l), v * (1 - E2) * sin(p)


origin = ecef(LAT0, LON0)


def en(lat, lon):
    dx, dy, dz = [v - o for v, o in zip(ecef(lat, lon), origin)]
    return -s * dx + c * dy, -S * (c * dx + s * dy) + C * dz


def inverse(e, n):
    # Solve the same horizontal projection at h=0. Newton's method with a numerical Jacobian.
    lat, lon = LAT0, LON0
    h = 1e-5
    for _ in range(4):
        x, y = en(lat, lon)
        x1, y1 = en(lat + h, lon)
        x2, y2 = en(lat, lon + h)
        a, b, p, q = x1 - x, x2 - x, y1 - y, y2 - y
        det = a * q - b * p
        lat += h * ((e - x) * q - (n - y) * b) / det
        lon += h * ((n - y) * a - (e - x) * p) / det
    u, v = en(lat, lon)
    assert hypot(e - u, n - v) < 1e-6
    return lat, lon


def chain(*ids):
    result = []
    for way in ids:
        pts = list(map(str, ways[str(way)]['nodes']))
        if result:
            assert pts[0] == result[-1]
            pts = pts[1:]
        result += pts
    return result


def bearing(p, q):
    return degrees(atan2(q[0] - p[0], q[1] - p[1])) % 360


def distance(p, q):
    return hypot(p[0] - q[0], p[1] - q[1])


xy = {k: en(*ll) for k, ll in nodes.items()}
ring = chain(783749661, 1436386466, 1436386465, 1546396424)
assert ring[0] == ring[-1]
ring_x, ring_y = zip(*(xy[n] for n in ring))
rx, ry = max(ring_x) - min(ring_x), max(ring_y) - min(ring_y)
route = chain(1172084494, 209018585)
assert route[0] == '26817301'
stations = [0, 50, 100, 150, 200]
rows = [(0, xy[route[0]], route[0])]
acc = 0
for i, j in zip(route, route[1:]):
    start, end = xy[i], xy[j]
    length = distance(start, end)
    for k in stations:
        if acc < k < acc + length:
            t = (k - acc) / length
            rows.append((k, tuple(a + t * (b - a) for a, b in zip(start, end)), None))
    acc += length
    if acc <= 200:
        rows.append((acc, end, j))
    if acc >= 200:
        break
assert rows[-1][0] == 200
assert {d for d, p, key in rows if d in stations} == set(stations)
assert abs(sum(distance(a[1], b[1]) for a, b in zip(rows, rows[1:])) - 200) < 1e-7
end = rows[-1][1]
azimuth = bearing((0, 0), end)

with (BASE / 'Valiasr-200m.csv').open('w', encoding='utf-8', newline='') as f:
    out = csv.writer(f)
    out.writerow(['chainage_m', 'role', 'osm_node_id', 'lat_deg', 'lon_deg', 'east_m',
                  'north_m', 'ue_x_north_cm', 'ue_y_east_cm', 'azimuth_next_deg'])
    for index, (d, (e, n), key) in enumerate(rows):
        lat, lon = nodes[key] if key else inverse(e, n)
        az = f'{bearing((e,n), rows[index+1][1]):.5f}' if index+1 < len(rows) else ''
        role = 'origin' if d == 0 else ('node' if key else 'station')
        out.writerow([f'{d:.6f}', role, key or '', f'{lat:.10f}', f'{lon:.10f}', f'{e:.6f}',
                      f'{n:.6f}', f'{100*n:.4f}', f'{100*e:.4f}', az])
print(f'End E,N {end}, chord {hypot(*end):.6f} m, azimuth {azimuth:.5f}, ring {rx:.5f} x {ry:.5f}')

# A fixed 1920 x 1080 artboard. Only the map coordinates use a spatial transform.
ox, oy, scale = 1200, 558, 5.25
ink, paper, muted, red, teal = '#142f36', '#f8f6ef', '#486067', '#ce4627', '#1d686b'
sans, mono = 'Arial, sans-serif', 'Consolas, monospace'
svg = []
put = svg.append
put(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1920 1080" width="1920" height="1080" role="img" aria-labelledby="title desc">')
put('<title id="title">Tajrish Square to Valiasr Street, first 200 metres outbound</title>')
put('<desc id="desc">A north-up plan based on OpenStreetMap. Start at the west exit of the roundabout and travel roughly west. Five stations mark every 50 metres. Street widths are symbolic.</desc>')
put('<defs><clipPath id="extent"><rect x="64" y="190" width="1792" height="650"/></clipPath></defs>')


def txt(x, y, value, size=20, color=ink, weight=400, anchor='start', face=sans, spacing=0):
    put(f'<text x="{x:.3f}" y="{y:.3f}" font-family="{face}" font-weight="{weight}" font-size="{size}" text-anchor="{anchor}" letter-spacing="{spacing}" fill="{color}">{escape(value)}</text>')


def line(x1, y1, x2, y2, color=muted, width=1, attrs=''):
    put(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}" {attrs}/>')


def rect(x, y, w, h, col, extra=''):
    put(f'<rect x="{x:.2f}" y="{y:.2f}" width="{w}" height="{h}" fill="{col}" {extra}/>')


def point(x, y, r, fill, stroke='none', sw=1):
    put(f'<circle cx="{x:.4f}" cy="{y:.4f}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')


def screen(p):
    return ox + scale * p[0], oy - scale * p[1]


def coords(pts):
    return ' '.join(f'{x:.5f},{y:.5f}' for x, y in map(screen, pts))


rect(0, 0, 1920, 1080, paper)
rect(64, 49, 15, 15, red)
txt(96, 63, 'PROJECT TAJRISH    /    TEHRAN, IRAN', 18, teal, 700, spacing=2.4)
txt(62, 139, 'Tajrish Square to Valiasr Street', 59, ink, 700, spacing=-1.4)
txt(1856, 65, 'PLAN   01     /     13 DEC 2026', 21, muted, 400, 'end', mono)
txt(1856, 127, 'First 200 m outbound', 32, ink, 400, 'end')
rect(64, 190, 1792, 650, '#eeeee6')
put('<g clip-path="url(#extent)">')
for w in ways.values():
    if w['category'] == 'building':
        pts = coords(xy[str(i)] for i in w['nodes'])
        put(f'<polygon points="{pts}" fill="#dbdfd8" stroke="#c9cfc9" stroke-width="1.2"/>')
for x in range(-200, 126, 50):
    u = ox + scale*x
    line(u,190,u,840,'#bcc8c1',1,'stroke-dasharray="5 7"')
for y in range(-50, 56, 50):
    v = oy - scale*y
    line(64,v,1856,v,'#bcc8c1',1,'stroke-dasharray="5 7"')
road = {'residential':(5, '#9facab'), 'tertiary_link':(7, '#8c9e9d'),
        'tertiary':(8, '#8c9e9d'), 'primary':(13, '#657e80')}
for kind, (width, col) in road.items():
    for w in ways.values():
        if w['category'] == kind:
            pts = coords(xy[str(i)] for i in w['nodes'])
            put(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"/>')
for w in ways.values():
    if w['category'] in ('river','culvert'):
        pts = coords(xy[str(i)] for i in w['nodes'])
        dash = 'stroke-dasharray="8 8"' if w['category']=='culvert' else ''
        put(f'<polyline points="{pts}" fill="none" stroke="#4a9bba" stroke-width="5" {dash}/>')
track = coords(row[1] for row in rows)
put(f'<polyline points="{track}" fill="none" stroke="{paper}" stroke-width="21" stroke-linejoin="round"/>')
put(f'<polyline id="alignment" points="{track}" fill="none" stroke="{red}" stroke-width="11" stroke-linejoin="round"/>')
for d, pos, key in rows:
    x, y = screen(pos)
    if d in stations:
        line(x, y-17, x, 439, ink, 1.7)
        rect(x-55, 392, 110, 47, ink)
        txt(x, 424, f'{int(d):03d} m', 23, paper, 700, 'middle', mono)
        if d in (0,200):
            rect(x-55,360,110,32,paper)
            txt(x,383,'START' if d==0 else 'END',16,red,700,'middle',sans,spacing=1.7)
        point(x,y,15,ink,paper,3)
        point(x,y,6,'white')
    else:
        point(x,y,6,paper,red,3)
# Arrows lie on individual straight segments, away from the node markers.
for idx, frac in [(2, 0.245), (3, 0.74), (5, 0.54)]:
    p, q = screen(xy[route[idx]]), screen(xy[route[idx+1]])
    u, v = (a + frac * (b-a) for a, b in zip(p,q))
    ang = degrees(atan2(q[1]-p[1],q[0]-p[0]))
    put(f'<path d="M-16,-16 L18,0 L-16,16 L-8,0 Z" fill="{red}" transform="translate({u:.3f} {v:.3f}) rotate({ang:.3f})"/>')
rect(1282, 483, 280, 72, paper)
txt(1422,515,'Tajrish Square',30,ink,700,'middle')
txt(1422,541,'ROUNDABOUT',15,teal,700,'middle',sans,2)
rect(434,686,465,55,paper)
txt(666,723,'VALIASR STREET',27,ink,700,'middle',sans,3.3)
rect(88,213,431,55,paper)
txt(106,249,'LOCAL E / N    •    50 m GRID',21,teal,700,face=mono)
rect(1732,212,100,153,paper)
txt(1782,250,'N',26,ink,700,'middle')
put(f'<path d="M1782 261 L1759 341 L1782 325 L1805 341 Z" fill="{ink}"/>')
put(f'<path d="M1782 271 L1782 322 L1800 334 Z" fill="{paper}"/>')
rect(1481,730,351,87,paper)
for i in range(4):
    rect(1510 + i*scale*12.5,781,scale*12.5,12,ink if i%2==0 else paper,f'stroke="{ink}" stroke-width="1.6"')
for m in (0,25,50):
    txt(1510+m*scale,769,'50 m' if m==50 else str(m),19,ink,400,'middle',mono)
put('</g>')
rect(64,190,1792,650,'none','stroke="#c3cfc9" stroke-width="1.5"')
line(65,889,113,889,red,9)
txt(130,897,'Outbound',23)
point(316,889,9,ink)
point(316,889,3.5,paper)
txt(340,897,'50 m station',23)
point(542,889,6,paper,red,3)
txt(566,897,'Source vertex',23)
line(797,889,838,889,'#657e80',9)
txt(857,897,'Road axis',23)
line(1046,889,1094,889,'#4a9bba',5,'stroke-dasharray="8 6"')
txt(1112,897,'Culvert',23)
rect(1269,878,31,20,'#dbdfd8','stroke="#c9cfc9"')
txt(1317,897,'Mapped footprint',23)
txt(1856,897,f'CHORD   {azimuth:.1f}° T',22,teal,700,'end',mono)
line(64,939,1856,939,'#a8bbb4',1.5)
txt(64,982,'Horizontal alignment only. Road widths are symbolic. Elevation and curb locations require field checks.',23,ink)
txt(64,1031,'Map data © OpenStreetMap contributors  /  ODbL 1.0  /  www.openstreetmap.org/copyright',20,muted)
txt(1856,1031,'ORIGIN   35.8069548° N   51.4283242° E',20,muted,400,'end',mono)
put('</svg>')
content = '\n'.join(svg)
ElementTree.fromstring(content)
(BASE / 'Tajrish-200m.svg').write_text(content+'\n', encoding='utf-8')
