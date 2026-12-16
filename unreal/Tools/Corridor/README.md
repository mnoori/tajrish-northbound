# Second Sun · Valiasr survey

The optional desktop drive extends the Tajrish circuit to Parkway and Vanak. It keeps the original road and title route in place. The game layer reads a fitted loop. The separate directed graph preserves alternative movements for design work.

## What the map represents

The December 13, 2026 [Geofabrik Iran extract](https://download.geofabrik.de/asia/iran.html) contains the selected carriageways, 80 local restriction relations and the surrounding street and building geometry. The study reviewed the five relations affecting these ways. Road tags are incomplete. Of 58 source ways, 23 include a lane count. Missing values stay null.

From Tajrish the route follows Valiasr to Parkway, turns onto the eastbound surface road, joins Modarres and Nelson Mandela Boulevard through Jordan, then approaches Vanak via Haghani. The first exit leads north on Valiasr beside the separate bus corridor. The game returns to Tajrish through Parkway. The west-side BRT lanes are scenery. They carry no player contact surface.

The opening at 729 m and the Crescent are designed game features. The short Parkway transfer and optional full turn around Vanak exist only in the design graph. The current Survey scene takes the first Vanak exit. It supports the 729 m opening in both directions. Contextual street mouths, waiting traffic and parked coaches are scenery. The modeled turns, two through lanes, sections with additional width, platform positions, storefronts and decorative details are gameplay decisions. These data are unsuitable for real-world navigation.

| Loop | Modeled length | Layer |
|---|---:|---|
| Early return through the opening | 1.674 km | DriveSouth or Survey |
| Ferdows and Crescent | 3.530 km | DriveSouth |
| Direct Parkway transfer | 4.929 km | Design graph |
| Vanak by Jordan and back along Valiasr | 13.228 km | Survey |
| Additional orbit of Vanak | 13.521 km | Design graph |

## Regeneration

Run the commands in the Studio directory with the project's Python environment. The scripts write mesh inputs and optional driving data. They do not launch Unreal or compile the game. The original shared meshes, Grade map, fonts, DEM, the existing upper-Valiasr drive and its 729 m opening must be present.

~~~powershell
$Python = Join-Path $env:LOCALAPPDATA 'Tajrish\Work\venv\Scripts\python.exe'
& $Python -B -X utf8 Tools/Corridor/network.py
& $Python -B -X utf8 Tools/Corridor/survey.py
& $Python -B -X utf8 Tools/Corridor/scene.py
& $Python -B -X utf8 Tools/Corridor/audit.py
& $Python -B -X utf8 Tools/Corridor/clearance.py
& $Python -B -X utf8 Tools/Corridor/atlas.py
~~~

* The compact source is already in Art/Corridor/tehran.osm.json.gz. Run Tools/Corridor/extract.py only when rebuilding it from the source PBF. The extractor checks the base project's MD5 before writing.
* The roads-only diagnostic switch on scene.py replaces the optional scene plans with bare roadway plans. Run the full scene generator before baking.
* The Unreal asset jobs are the comma-separated names in _work/Corridor/Bake.txt. New mesh names start with Atlas. Existing Valiasr, facade and vehicle resources are reused without replacement.
* The atlas defaults to docs/corridor. The --out argument changes the destination. Keep index.html beside Map-data.zip. All interactive map geometry, fonts and controls work offline. External attribution links require a connection.
* The archive includes Valiasr.geojson for GIS use, source tags and positions, profiles, station tables, mesh audit reports, the source credit and the three font licenses. Each GeoJSON feature uses longitude then latitude. Source ways use latitude then longitude.

## Loading the optional level

Use Corridor/Shared.plan and Corridor/Survey.plan, matching .lights, .residents and .obstacles files, and the original Shared.road together with Corridor/Survey.road. Resolve these names beneath Content/Drive. The original Shared.plan and DriveSouth.plan belong to the regular route. The survey-only shared layer clips the old distant terrain and a distant tree and building layer from the new road envelope.

Positions are local metres in the project frame. X points north, Y points east and Z points up, relative to the Tajrish datum of 1,613.48877 m. Heading increases clockwise from north. Positive lateral displacement is to the vehicle's right. Station measures planar arc length. The local projection uses the WGS84 ellipsoid and a tangent plane at OSM node 26817301.

| Runtime input | Format |
|---|---|
| Survey.tsv | Same six columns as avenue.tsv. Station, X, Y, curvature, outside half-width and inside half-width. The final sample closes the loop. |
| Survey.txt | The first ten markers follow the legacy order. Extra columns 10 through 13 give the return station shift, eastbound Parkway conflict, northbound Parkway conflict and Vanak ring entry. |
| Grade.bin | Little-endian int32 counts NX and NY, then float32 X0, Y0 and grid step. The float32 samples use offset i × NY + j. Use bilinear interpolation within the grid south of X = −960 m. Fall back to the original height function elsewhere. |
| Curbs.tsv | X1, Y1, X2, Y2 and signed side. The file includes all road sections, the half-round 729 m end caps and both Parkway gaps. |
| Survey.road | Little-endian magic 0x31475254 and uint32 triangle count. Each triangle contains three XYZ vertices as float32. Coordinates come directly from the displayed Road mesh triangles. Decks, BRT lanes and contextual branches are excluded. |
| Bays.tsv | Retained regular-route parking stations with the new return shift. |
| graph.json and profiles.bin | Offline directed network. The graph records row offsets, 12 float32 column names, source spans, alternatives and conflict points. Survey.tsv is the game adapter for the vanak path. |

The two Parkway movements cross on a single surface at X = −1,803.421610 m, Y = −1,094.136338 m. Preserve each route's station and heading through the crossing. Their shared location does not imply an available graph transition. The road camber eases to zero at the crossing. Bridge decks have no wheel contacts. Mapped tunnel crossings are recorded in the data.

## Inspection stops

| Survey station | View |
|---:|---|
| 729.08 | Opening through the median, looking south |
| 1,527.534 | End of the retained Valiasr18 tile |
| 2,323–2,336 | Parkway overpass |
| 2,343.68 | Tightest fitted rear-axle turn |
| 2,380.496 | Eastbound Parkway conflict |
| 3,367.45 | Pedestrian bridge on the Modarres approach |
| 3,472 | Jordan and Nelson Mandela |
| 5,880.52–5,888.81 | Mirdamad overpass |
| 6,945.736 | Vanak Square |
| 7,910.43 | Pedestrian bridge over northbound Valiasr |
| 9,142 | Designed entrance to Mellat Park |
| 10,672.799 | Northbound Parkway conflict |
| 11,520.690 | Return seam into Valiasr24 |
| 12,288.779 | Same median opening, looking north |

## Checks and limits

The route graph and game loop are independently resampled, producing a difference of a few millimetres across the lap. The fit to 284 selected map nodes has a 0.644 m root mean square offset. This is model fit. Horizontal field accuracy and current traffic rules remain unverified.

The grade source is a Copernicus GLO-30 surface model. A percentile filter and broad Gaussian smoothing reduce rooftop jumps. The result blends into the retained road and establishes common heights at shared points. Heights, bridge clearance and roadway widths remain estimates.

* Art/Corridor/checks.json records continuity, turning geometry, projection checks and map completeness.
* Art/Corridor/registration.json records the common station frame, trim offsets, grid and conflict registration.
* Art/Corridor/drive-checks.json records sampled wheel contacts against the exported triangles, swept car clearance against the actual curb segments and a separate 729 m opening test. The two modeled lanes use offsets −2.94 m and +0.13 m. The car envelope uses a 2.654 m wheelbase, 0.743 m half-track, 0.941 m body half-width and longitudinal limits −0.938 to +3.592 m from the rear axle.
* Art/Corridor/scene.json records all 191 new meshes, fitted platform anchors, sign positions, crossings and rendered building counts. Of the 603 retained building outlines, 44 include a height or level tag. The 1,010 frontage plots, additional backlots, Vanak sculpture and park entry are original game scenery.
* Art/Corridor/scene-checks.json checks material and mesh references, standalone visibility and possible encroachment on the modeled vehicle envelope using exported vertices, selected face midpoints and nearby obstacle extents. These are sampled pre-bake checks. They cannot establish live traffic behavior, controller handling, platform performance or the final Unreal appearance.

## Optional phone projection

The standalone mobile survey is staged in _work/MobileSurvey/data/survey. The regular web game and its checkout are read-only inputs. Keep the two city packages separate to avoid loading both sets of mesh buffers.

~~~powershell
& $Python -B -X utf8 Tools/Corridor/mobile.py
& $Python -B -X utf8 Tools/Corridor/mobile_check.py
node Tools/Corridor/mobile_verify.mjs
~~~

The phone path uses 28,571 periodic samples and 20,954 oriented curb bodies. The road rendering strips overlap by 7 mm at each independently rounded seam. The existing 729 m road and sign components are preserved byte for byte. The optional package uses the original Northbound city decoder, garage and textures. _work/MobileSurvey/Integration.md contains the loader contract, lateral height and roll equations, URL layout and map viewport.

The staged checks.json covers decoded road contacts, all tile seams, the median opening and the quantized curb bodies. decoder.json reports decoder compatibility and static geometry counts using a memory-only target. These measurements do not represent live frame rates. The staged geography.zip includes geographic sources, sampled paths, map layers, licensing and the derived phone tables.

## Attribution

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The map database and derived geographic tables are available under ODbL 1.0 in the companion data archive.

Elevation produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA. All rights reserved. See Art/Map/Dem.json for the tile, checksum and source.

Manrope, Barlow Condensed and Vazirmatn use the SIL Open Font License 1.1. License texts are in Art/Fonts and the archive.
