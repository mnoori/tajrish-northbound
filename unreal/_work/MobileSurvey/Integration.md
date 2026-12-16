# Optional phone survey

Use the staged data/survey directory for the optional game mode. It is self-contained for route, map and city data. Keep the normal garage package, texture atlases, audio, typefaces and credits shared. The survey needs no new shader, city decoder or third-party runtime. It is designed for the current Northbound city package format.

## Selection and downloads

A distinct route flag selected before module initialization is sufficient. The ordinary game can keep its original URLs, story thresholds and traffic settings. The survey can use a separate page load or clean renderer state. The two city packages share labels, so avoid keeping both sets of objects in one batch. The renderer's garage loading stays unchanged.

| Optional asset | Reader |
|---|---|
| data/survey/city.tjz | Existing loadSet('survey/city', gl, models, batch, callback) |
| data/survey/route.bin | Float32Array, 28,571 rows × 6, identical field order to route.bin |
| data/survey/edges.bin | Uint16Array, two millimetre widths per station in outside and inside order |
| data/survey/walk.bin | Float32Array of relative right sidewalk heights |
| data/survey/cross.bin | Int16Array of paired lateral slope and camber scale |
| data/survey/curbs.bin | Float32Array of 20,954 ready-to-bin static bodies × 5 |
| data/survey/plan.json | Original six map layers. Fetch only when displaying the map. |
| data/survey/meta.json | Local dimensions, station IDs, English and Persian names, hashes and format notes |
| data/survey/geography.zip | ODbL geographic source and data download. Fetch only from the attribution link. |
| data/survey/NOTICE.txt | Geographic credit and provenance |

Original layers, table lengths, station constants, story events, garage geometry and local storage can remain isolated from survey mode. The survey is an exploration drive. The Crescent from the story has been replaced in this mode.

## Road math

Use length 13227.770293 and 28570 periodic intervals in the route and free-vehicle modules. Keep the southbound opening at 729.08 m. Its northbound station is 12288.779404 m. The return shift is 9697.482981 m. There is one at-grade conflict under Parkway with station references 2380.496370 and 10672.799492 m. Preserve the seeded projection through this crossing. Keep through traffic on the two tested offsets −2.94 m and +0.13 m. Avoid the old outside traffic lane in the two-lane sections.

In Road.at, use the same segment index i, path offset p and interpolation fraction m as the other tables. Keep the existing XY and center grade equations.

~~~js
const c = this.cross, j = i * 2
out.slope = c ? mix(c[j], c[j+2], m) * .00001 : 0
out.flat = c ? mix(c[j+1], c[j+3], m) * .0001 : 1
out.z = mix(t[p+2], t[p+8], m) + z + d * out.slope
      - .012 * (Math.sqrt(d*d + .36) - .6) * out.flat
~~~

The roll calculation for Road.pose can use the survey cross-slope.

~~~js
o.roll = .012 * d / Math.sqrt(.36 + d*d) * o.flat - o.slope
~~~

In makeKerbs, immediately after defining the local add helper, the survey can use its precomputed collision bodies. This section replaces the generated width strips and the two simplified end caps for the optional mode. The table has both 12-segment U-turn noses, the full northern loop and the two clear Parkway signal approaches.

~~~js
if (r.curbData) {
  const v = r.curbData
  for (let i = 0; i < v.length; i += 5) {
    add(body(v[i], v[i+1], v[i+2], v[i+3], v[i+4], 0))
  }
  return grid
}
~~~

For the overview map use center −2721.803 m north, −807.079 m east and a display envelope of 5900 m north × 2160 m east. The local map can keep the normal zoom scale. meta.json includes the exact bounds.

## Rebuild and verify

From Studio, after generating and auditing the desktop survey and its offline atlas, run these commands with the project Python environment.

~~~powershell
$Python = Join-Path $env:LOCALAPPDATA 'Tajrish\Work\venv\Scripts\python.exe'
& $Python -B -X utf8 Tools/Corridor/mobile.py
& $Python -B -X utf8 Tools/Corridor/mobile_check.py
node Tools/Corridor/mobile_verify.mjs
~~~

The exporter reads the existing city.tjz and geography.zip, then writes only to _work/MobileSurvey. The --geometry-only switch rebuilds city.tjz independently. The mobile_data.py script refreshes the route, map and geography independently. The existing Pocket meshoptimizer module and its local node_modules are used offline for new scene objects only. The compression process retains the original U-turn components byte for byte.

* geometry.json summarizes model counts, byte sizes and source hash.
* checks.json reports exact decoded triangle contacts, the real U-turn probe grid, vehicle envelope, route registration and wall decoding.
* decoder.json describes the unmodified city decoder running against an in-memory WebGL target. Visibility estimates use the Northbound camera and static culling math. They exclude the shadow pass, moving traffic, player vehicle and HUD. They are geometry counts and cannot predict frame time.
* ledger.json lists every packed model and its bounds. The job directory contains only intermediate simplification streams.

The read-only Northbound checkout and any deployed site remain unchanged by these tools.
