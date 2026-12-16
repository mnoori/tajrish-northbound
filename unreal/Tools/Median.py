"""Free-drive return crossing on upper Valiasr, in the shared geographic frame.

This is a designed game opening. It is deliberately separate from the short
story ride, and is not evidence of a permitted turn in present-day Tehran.
Run with the studio Python from the root: python -B Tools/Median.py [--check].
Only the three touched road sections, long island, road patch and long street
plans/contact surface are published by this script. UE imports are separate.
"""
from __future__ import annotations

import sys
from pathlib import Path
import tempfile
import numpy as np
import shapely
from shapely.geometry import Polygon

import Form
from Form import (Layout, Mesh, X, Y, Z, cache, data, dist, named, root, rot,
                  samples, smooth, tint, unit, vec)
import FerdowsRoute as avenue
from Signsmith import script

if __name__ == '__main__':
    sys.modules.setdefault('Median', sys.modules[__name__])

SB = 729.08
GAP = 9.0                       # extent in each direction, metres from centre
RADIUS = .537                   # 5.034 carriageway half-spacing - 4.497 inside
CUT = GAP + RADIUS
T = avenue.tangent(SB)
R = avenue.right(SB)
MID = avenue.xy_at(SB, -5.034)
NB = float(avenue.project(avenue.xy_at(SB, -10.068))[0])
ROAD = ('Valiasr05', 'Valiasr36', 'Valiasr37')
# Same mesh naming as the other signs, so it reaches both mobile and desktop.
LABEL = 'ValiasrGuide0729'
NAMES = (*ROAD, 'LongDivider', LABEL)
CAMBER = float(avenue.camber(4.521))


def forward(points):
    return (points[..., :2] - MID) @ T


def side(points):
    return (points[..., :2] - MID) @ R


def split_island(polygon):
    """Carve the soil itself, including the insides of the two radiused kerbs."""
    gate = Polygon([MID + a * T + b * R
                    for a, b in [(-CUT, -2.), (CUT, -2.), (CUT, 2.), (-CUT, 2.)]])
    remnant = polygon.difference(gate)
    assert remnant.is_valid and len(shapely.get_parts(remnant)) == 2
    return remnant


def _trim_strip(part, nrows, margin=0.):
    """Retain the original row layout for the Pocket grid decimator.

    Remove triangles covering the throat. Also tuck the unused grid samples
    below the asphalt for consumers which rebuild faces from the regular grid.
    """
    p, n, uv, c, faces = part
    q = p.reshape(nrows, -1, 3)
    u = forward(q).mean(axis=0)
    hidden = np.abs(u) < CUT + margin
    q[:, hidden, 2] -= .62
    f = faces[~np.any(hidden[faces % len(u)], axis=1)]
    return p, n, uv, c, f


def open_kerb(mesh):
    """Apply the gate only to the three long-drive road chunks it intersects."""
    if mesh.name not in ROAD:
        return
    parts = mesh.sections
    p, n, uv, c, faces = parts['Cement'][0]
    # One stone has five sections of eight profile vertices. Clip at a joint,
    # taking the final retained joint right up to the matching rounded nose.
    stones = p.reshape(-1, 40, 3)
    u = forward(stones)
    hidden = np.abs(u.mean(axis=1)) < CUT
    assert np.any(hidden) and np.all(np.abs(side(stones[hidden])) < .85)
    for j in np.flatnonzero(~hidden):
        sign = np.sign(u[j].mean())
        dist_u = sign * u[j]
        lo, hi = dist_u.min(), dist_u.max()
        if abs(lo - CUT) > .48:
            continue
        xy = stones[j, :, :2]
        h = avenue.height(*xy.T)
        xy += ((CUT - lo) * sign * (hi - dist_u) / (hi - lo))[:, None] * T
        stones[j, :, 2] += avenue.height(*xy.T) - h
    stones[hidden, :, 2] -= .6
    parts['Cement'][0] = p, n, uv, c, faces[~hidden[faces[:, 0] // 40]]
    # The second stone row is the *outside* pavement and must not move.
    parts['Cement'][2] = _trim_strip(parts['Cement'][2], 3)
    parts['Stripe'][0] = _trim_strip(parts['Stripe'][0], 2, .13)
    # A straight lane arrow at s711 would point through the new turn marking.
    for i, part in enumerate(parts['Stripe'][2:], 2):
        p, n, uv, c, f = part
        u, v = forward(p), side(p)
        if np.all((-20.3 < u) & (u < -16.4) & (1.5 < v) & (v < 2.9)):
            parts['Stripe'][i] = p, n, uv, c, f[:0]
    # Fade the dark gutter band into worn asphalt. Keep all Road vertices
    # untouched, so the legacy contact triangles are byte-for-byte identical.
    p, _, _, colors, _ = parts['Road'][0]
    samples0 = p.reshape(21, -1, 3)
    paint = colors.reshape(21, -1, 4)
    for i, color in enumerate(('cac8c5', 'd3d1ce', 'd6d4d0')):
        mix = smooth((CUT + .12 - np.abs(forward(samples0[i]))) / .75)
        paint[i] = paint[i] * (1. - mix[:, None]) + tint(color) * mix[:, None]


def _edges():
    """Recreate the exact inner sample lines used in Civil.road.

    The two sides have different tessellations. Use both grids to retain the
    actual heights at every boundary vertex, including the join of 36 and 37.
    """
    import Civil
    intervals = np.linspace(avenue.a, avenue.s1, 44)
    def edge(indices):
        p = []
        for j in indices:
            lo, hi = intervals[j:j+2]
            s = Civil.stations(lo, hi, .236 if hi > 1038 or lo < 18 else .54)
            p.append(avenue.pos(s, -avenue.inner(s)-.024))
        points = np.vstack(p)
        order = np.argsort(forward(points))
        return points[order]
    left, right = edge([36, 37]), edge([5])
    u = np.unique(np.r_[forward(left), forward(right)])
    u = np.r_[-CUT-.04, u[np.abs(u) < CUT+.04], CUT+.04]
    def sample(points):
        return np.column_stack([np.interp(u, forward(points), p) for p in points.T])
    return u, sample(left), sample(right)


def seal(m):
    u, left, right = _edges()
    center = (left + right) * .5
    # A slight valley unites the two cambers at the reinstated asphalt seam.
    center[:, 2] = avenue.height(*center[:, :2].T) + CAMBER
    points = np.array([left, center, right])
    colors = np.repeat(np.stack([tint(k) for k in ('cac8c5', 'd2d0cc', 'cac8c5')])[:, None],
                       len(u), axis=1)
    uv = np.stack([forward(points) / 4.75, -side(points) / 4.48], axis=-1)
    m.grid('Road', points, colors, uv)
    return points


def _face(m, material, polygon, xyz, color, normal):
    """Triangulate a simple planar shape, orienting every triangle outward."""
    polys = shapely.get_parts(shapely.constrained_delaunay_triangles(polygon))
    xy = shapely.get_coordinates(polys).reshape(-1, 4, 2)[:, :3].reshape(-1, 2)
    p = xyz(xy[:, 0], xy[:, 1])
    f = np.arange(len(p)).reshape(-1, 3)
    a, b, c = p[f].transpose(1, 0, 2)
    flip = (np.cross(b-a, c-a) @ normal) < 0.
    f[flip] = f[flip, ::-1]
    m.raw(material, p, f, color, n=normal)


def _symbol():
    """One continuous white left-return arrow. Local coordinates right, up."""
    a = samples(24, 0., np.pi)
    outer = np.c_[.31*np.cos(a), .155+.31*np.sin(a)]
    inner = np.c_[.153*np.cos(a[::-1]), .155+.153*np.sin(a[::-1])]
    outline = np.vstack([[.31, -.458], outer,
                         [-.31, -.105], [-.475, -.105], [-.2315, -.46],
                         [.011, -.105], [-.153, -.105], inner, [.153, -.458]])
    return Polygon(outline + [.0825, 0.])


def _panel(m, p, yaw):
    # The post is already installed, lit, and collidable. The bracket wraps the
    # shaft above cars; its back reveals folded channels and stainless clamps.
    with m.at(p + Z * 3.42, yaw):
        for z in [-.318, .318]:
            m.hoop('Metal', Z*z, .109, .013, '627077', n=20)
            m.box('Metal', (-.126, 0., z), (.079, 2.15, .046), '97a7ac')
            m.box('Metal', (-.105, 0., z-.022), (.04, 2.15, .012), '53636b')
            for y in [-.97, .97, -.179, .179]:
                m.tube('Metal', (-.067, y, z), (-.105, y, z), .018, 'b4bdbd', n=6)
        m.bevel('Metal', (-.182, 0., 0.), (.055, 2.40, 1.11), .015, '819196', steps=2)
        def enamel(x, width, h, radius, color):
            b = shapely.box(-width/2+radius, -h/2+radius, width/2-radius, h/2-radius)
            _face(m, 'White', b.buffer(radius, quad_segs=6),
                  lambda a, b: np.c_[np.full_like(a, x), a, b], color, -X)
        enamel(-.212, 2.396, 1.105, .087, '0b3d72')
        enamel(-.215, 2.342, 1.049, .065, 'f3f3e9')
        enamel(-.219, 2.275, .984, .043, '075b9e')
        _face(m, 'White', _symbol(),
              lambda a, b: np.c_[np.full_like(a, -.225), -.718+a*.87, b*.873],
              'fffdf4', -X)
        m.box('White', (-.223, -.304, 0.), (.005, .012, .775), 'a4cde2')
        for line, z, w, h, weight in [('دوربرگردان', .159, 1.237, .4, 793),
                                      ('U-TURN', -.245, 1.078, .214, 710)]:
            script(m, line, vec(-.228, .409, z), w, h, 'fffdf2', Y, Z, 'White',
                   style='Vazirmatn', weight=weight, detail=5)


def _nose(m, sign, left, right):
    """Form a half-round end, matching green and cream stone on the divider."""
    u = sign * CUT
    v = np.interp(u, forward((left+right)*.5), side((left+right)*.5))
    c = MID + u*T + v*R
    angle = samples(24, -np.pi/2, np.pi/2)
    radial = -sign*np.cos(angle)[:, None]*T + np.sin(angle)[:, None]*R
    # The nose is graded with the road, including the quarter bevel on top.
    def row(r, z):
        xy = c + radial*r
        return np.c_[xy, avenue.height(*xy.T) + CAMBER + z]
    profile = [(RADIUS, -.032), (RADIUS, .168), (.526, .188),
               (.507, .203), (.49, .207), (.012, .207)]
    q = np.array([row(r, z) for r,z in profile])
    for j in range(3):
        section = q[:, 8*j:8*j+9]
        color = 'ececdd' if j != 1 else '19896f'
        m.grid('Cement', section, color, flip=sign > 0)
    # Close the crown and taper its back over the grass/soil.
    inner = q[-1]
    tip = np.r_[c, avenue.height(*c)+CAMBER+.207]
    for a,b in zip(inner, inner[1:]):
        m.raw('Cement', [tip, a, b], [[0, 1, 2]], 'cccfba', Z, flip=sign > 0)
    with m.at(np.r_[c, avenue.height(*c)+CAMBER], np.degrees(np.arctan2(T[1], T[0]))):
        m.box('Cement', (sign*.135, 0., .091), (.273, 1.061, .218), 'd4d4c7')
        m.box('Metal', (-sign*.533, 0., .112), (.017, .202, .071), '273031')
        m.box('White', (-sign*.545, 0., .112), (.011, .162, .049), 'ffc447')


def _paint(m, station):
    def road(x, y):
        return avenue.pos(station + y * 4.12, -2.87 + x * 1.60, .009)
    _face(m, 'Stripe', _symbol(), road, 'f5f3e9', Z)


def install(scene):
    kept, posts = [], []
    for line in scene.lines:
        name, *args = line.split()
        if name == LABEL:
            continue
        if name.startswith('Shrub') or name == 'AvenuePole':
            p = np.array(list(map(float, args[:3])))
            u, v = forward(p), side(p)
            if name.startswith('Shrub') and abs(u) < 11.9 and abs(v) < .6:
                continue
            if name == 'AvenuePole' and 12.6 < abs(u) < 13.6 and abs(v) < .3:
                posts.append((p, float(args[3]) + (180. if u > 0 else 0.)))
        kept.append(line)
    assert len(posts)==2, 'Expected two lamp posts at the throat'
    scene.lines = kept
    m = Mesh(LABEL, scene)
    left, _, right = seal(m)
    for direction in (-1., 1.):
        _nose(m, direction, left, right)
    for p,yaw in posts:
        _panel(m, p, yaw)
    _paint(m, 711.)
    _paint(m, NB - 17.95)
    m.bake(flags=2, maxD=236.)


def validate(triangles):
    from scipy.spatial import cKDTree
    # Compare wheel contact to the actual exported triangles, not the spline.
    pos = triangles.mean(axis=1)
    local = triangles[(np.abs(forward(pos)) < 13.) & (np.abs(side(pos)) < 10.)].astype(float)
    index = cKDTree(local[:, :, :2].mean(axis=1))
    max_span = dist(local[:, :, :2] - local[:, :, :2].mean(axis=1, keepdims=True)).max()
    def contacts(p):
        hits, ids = [], []
        for i, q in enumerate(index.query_ball_point(p, max_span + .01)):
            ids.extend(q)
            hits.extend([i]*len(q))
        hits = np.asarray(hits)
        a,b,c = np.transpose(local[ids], (1,0,2))
        x,y = (p[hits] - a[:, :2]).T
        u,v = (b-a)[:, :2].T
        s,t = (c-a)[:, :2].T
        beta = (x*t-y*s)/(u*t-s*v)
        gamma = (y*u-x*v)/(u*t-s*v)
        ok = ((beta >= -.000001) & (gamma >= -.000001) &
              (beta <= 1.000001) & (beta+gamma <= 1.000001))
        z = np.full(len(p), np.nan)
        z[hits[ok]] = (a[:,2]+(b[:,2]-a[:,2])*beta+(c[:,2]-a[:,2])*gamma)[ok]
        if not np.isfinite(z).all():
            bad = p[~np.isfinite(z)]
            raise AssertionError(('Missing contact', len(bad), forward(bad)[:8], side(bad)[:8]))
        return z
    u, v = np.meshgrid(np.linspace(-8.93, 8.93, 181), np.linspace(-8.4,8.4,111))
    pts = MID + u.reshape(-1,1)*T + v.reshape(-1,1)*R
    z = contacts(pts)
    # Kinematic test. The rear axle starts one radius before the crossing so
    # the vehicle is perpendicular approximately at the centre of the gap.
    theta = samples(540, 0., np.pi)[:,None]
    radius = 5.034
    f = np.cos(theta)*T - np.sin(theta)*R
    g = np.cos(theta)*R + np.sin(theta)*T
    probes = 0
    jump = 0.
    limits = []
    for direction in (1., -1.):
        rear = MID + direction*radius*((np.sin(theta)-1.)*T + np.cos(theta)*R)
        for lateral in (-.743, .743):
            for longitudinal in (0., 2.654):
                wheel = rear + direction*(longitudinal*f + lateral*g)
                h = contacts(wheel)
                jump = max(jump, float(np.max(abs(np.diff(h)))))
                probes += len(h)
        for lateral in (-.941,.941):
            for x in (-.938,3.592):
                corner = rear + direction*(x*f+lateral*g)
                limits.append(float(np.max(abs(side(corner)))))
                assert np.all((abs(side(corner)) > 1.) | (abs(forward(corner)) < GAP-.2))
    assert jump < .006 and max(limits)<9.25
    print('729 m crossing', 'SB', SB, 'NB', round(NB,5), 'centre', MID.round(6),
          'height', round(float(avenue.height(*MID)+CAMBER), 6))
    print('Aperture 18 m, hubs', probes, 'surface probes', len(z),
          'largest 1/3-degree step (mm)', round(jump*1000,2),
          'lateral envelope (m)', round(max(limits),3))
    return dict(south=SB, north=NB, center=MID.tolist(), tangent=T.tolist(), right=R.tolist(),
                halfOpening=GAP, contactCameraZ=float(avenue.height(*MID)+CAMBER),
                gridSamples=len(z), wheelSamples=probes, maxStepMeters=jump,
                maxLateralMeters=max(limits), rearAxleRadius=radius)


def build(check=False):
    import json
    import struct
    import Levels
    import Roadbed
    import FerdowsCivil
    from unittest.mock import patch
    scratch = root/'_work'/'Median'
    scratch.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir=scratch) as folder:
        stage = Path(folder)
        south = data/'SouthCivil.plan'
        drive = data/'DriveSouth.plan'
        before = {p:p.read_bytes() for p in (south,drive)}
        scene = Layout('SouthCivil')
        scene.lines = before[south].decode('utf8').splitlines()
        # Use exactly the generator and random sequence of a complete civil
        # bake. Only the three road chunks and the island are ever serialized.
        with patch.object(Form, 'cache', stage):
            FerdowsCivil.boulevard(Layout('TurnOnly'), only=set(ROAD))
            install(scene)
        new_south = ('\r\n'.join(scene.lines)+'\r\n').encode('utf8')
        old_south = before[south]
        if before[drive].count(old_south) != 1:
            raise ValueError('DriveSouth composition changed. Recompose with FerdowsLayers first.')
        plans = {south:new_south, drive:before[drive].replace(old_south,new_south,1)}
        for path, blob in plans.items():
            (stage/path.name).write_bytes(blob)
        original = Levels.read
        def read(name):
            with patch.object(Levels, 'cache', stage if name in NAMES else cache):
                return original(name)
        with patch.object(Levels, 'read', read), patch.object(Roadbed, 'data', stage):
            triangles = Roadbed.bed('DriveSouth')
            for name in NAMES:
                for k,v,r,f in read(name)[0]:
                    assert np.isfinite(v['p']).all() and np.isfinite(v['n']).all()
                    assert len(f) and f.min()>=0 and f.max()<len(v)
                    if k in ('Cement', 'Soil', 'Stripe') and name != LABEL:
                        p = v['p'][f.reshape(-1,3)].mean(axis=1)
                        inside = (np.abs(forward(p))<GAP-.01) & (np.abs(side(p))<.88)
                        assert not inside.any(), (name, k, int(inside.sum()))
        report = validate(triangles)
        ground = data/'DriveSouth.road'
        raw = struct.pack('<II',0x31475254,len(triangles))+triangles.tobytes()
        # Retain every pre-existing contact triangle. This catches unrelated
        # edits to the source kit or input data before anything is installed.
        old = ground.read_bytes()
        assert old[8:] == raw[8:len(old)], 'Unexpected change to existing wheel contact geometry'
        (stage/ground.name).write_bytes(raw)
        publication = [cache/(n+'.tj') for n in NAMES] + [south,drive,ground]
        changed = [p for p in publication
                   if not p.exists() or p.read_bytes()!=(stage/p.name).read_bytes()]
        if check:
            assert not changed, 'Regeneration mismatch: ' + str(changed)
            print('Verified. No published bytes changed.')
            return
        if any(p.read_bytes()!=blob for p,blob in before.items()):
            raise ValueError('The plans changed while staging. Retry the bake.')
        backup = scratch/'original'
        backup.mkdir(exist_ok=True)
        for p in changed:
            if p.exists() and not (backup/p.name).exists():
                (backup/p.name).write_bytes(p.read_bytes())
            (stage/p.name).replace(p)
        (scratch/'report.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
        print('Published', ', '.join(p.name for p in changed))
        print('Bake',','.join('obj_'+name for name in NAMES))


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='Compare the staged outputs to the installed files.')
    build(parser.parse_args().check)
