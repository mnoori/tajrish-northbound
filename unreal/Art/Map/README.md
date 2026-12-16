# Tajrish Square · outbound Valiasr

The orange polyline in [the plan](Tajrish-200m.svg) starts at the west exit of Tajrish Square. The first segment points west-southwest. The next segments bend toward the west. At the end of the 200 m test run, true north lies almost directly to the driver's right. Camera placement should follow the local tangent of the road.

## Files

- [Tajrish-200m.svg](Tajrish-200m.svg) is a north-up vector plan. The map has 5.25 SVG units per metre at its native 1920 × 1080 size. The bar scale stays valid at any uniform zoom.
- [Valiasr-200m.csv](Valiasr-200m.csv) contains the source vertices and points inserted at 50 m intervals, sorted by cumulative horizontal path length. A blank node ID indicates an interpolated point. The last row has no forward bearing.
- [osm-tajrish.json](osm-tajrish.json) contains the selected OpenStreetMap linework, way IDs, way versions, edit timestamps and WGS 84 vertices. Coordinates appear in latitude, longitude order.
- [generate.py](generate.py) reproduces both the SVG and CSV offline. Run `python generate.py` in this folder with Python 3.10 or newer. It uses only the standard library. It overwrites those two outputs and leaves the source file unchanged.

## Geometry and checks

| Quantity | Computed value |
| --- | ---: |
| Origin, [OSM node 26817301](https://www.openstreetmap.org/node/26817301) | 35.8069548° N, 51.4283242° E |
| Endpoint | 35.80692794° N, 51.42613248° E |
| Signed endpoint offset, east then north | −198.094533 m, −2.978312 m |
| Path length along the outbound polyline | 200.000000 m |
| Straight-line distance between start and end | 198.116921 m |
| Start-to-end azimuth clockwise from true north at the origin | 269.13863° |
| Extent of the mapped roundabout axis, east–west by north–south | 89.82 × 55.57 m |

The digits make numerical checks reproducible. The source has no survey-grade accuracy guarantee. The roundabout dimensions span the extrema of the mapped road axis. The curb boundaries and central island have separate dimensions that still need measuring.

1. Use the WGS 84 ellipsoid with semi-major axis `a = 6378137 m`, flattening `f = 1 / 298.257223563`, and `e² = f(2 − f)`. Set every vertex to ellipsoidal height zero as a calculation convention. This produces a reference projection independent of terrain.
2. For latitude φ and longitude λ in radians, let `V = a / sqrt(1 − e² sin²φ)`. The Earth-centred Cartesian position is `(V cosφ cosλ, V cosφ sinλ, V(1 − e²) sinφ)`. Subtract the origin's position to get ΔX, ΔY, ΔZ.
3. Project onto the east and north directions at the origin using `E = −sinλ₀ ΔX + cosλ₀ ΔY` and `N = −sinφ₀(cosλ₀ ΔX + sinλ₀ ΔY) + cosφ₀ ΔZ`. This gives a local tangent plane in metres. Local north is true north at the origin.
4. Add each successive segment length `hypot(ΔE, ΔN)`. Interpolate along each segment that contains a 50 m station. Stop at 200 m and recover interpolated geographic coordinates by numerically inverting the same projection. The generator checks shared node IDs, roundabout closure, station coverage, projection round trips and total horizontal length. The CSV reimported to 199.99999985 m in the reference check.
5. Use `Unreal X = 100 N`, `Unreal Y = 100 E`, in centimetres. Reserve Z for a separately controlled elevation profile. Positive yaw points clockwise from north toward east, so the initial yaw is 244.24° and changes at each source vertex. Use linear segments for geometry checks. Keep any smoothed driving spline as a separate derived asset and remeasure its path length and curve radii.

At a steady 30 km/h the horizontal 200 m takes 24 s. The 50 m stations are then 6 s apart. This is a timing check for a constant-speed test. A drivable surface needs measured grade, crossfall, transition curves, traffic rules and lane geometry. The plan contains no measured lane widths, camera heights, surveyed elevations or collision shapes. Building footprints are incomplete. The blue dashed line follows [a mapped river culvert](https://www.openstreetmap.org/way/160464552). Any visible openings require confirmation.

## Check the coordinates in Unreal

Run `./Test-Route.ps1` in a PowerShell window from this folder to repeat the test. The optional `-EngineRoot` argument changes the installation path. The script uses the existing Unreal 5.9 editor in unattended mode, with sound and rendering off. It keeps the small test project and cache under the user's local AppData folder in Tajrish/RouteTest. Its only project output here is [Unreal-check.json](Unreal-check.json), replaced after a successful run. The [Python check](check_in_unreal.py) constructs a temporary linear spline, checks the axis and centimetre conversion, and compares chainage and bearing to the CSV. It does not save a level, simulate a car or measure GPU performance.

## Source and licence

Map data © OpenStreetMap contributors, available under the [Open Database Licence 1.0](https://opendatacommons.org/licenses/odbl/1-0/). [Attribution and copyright](https://www.openstreetmap.org/copyright). The accompanying JSON and derived geographic CSV are available under that same licence. Retain attribution and a way to obtain the underlying data when distributing a public map or game. See the [OSMF game attribution guidance](https://osmfoundation.org/wiki/Attribution_Guidelines#Computer_games_and_simulations) and [licensing FAQ](https://osmfoundation.org/wiki/License/Licence_and_Legal_FAQ) for public use of derivative databases.

The [source query](https://api.openstreetmap.org/api/0.6/map.json?bbox=51.4256,35.8063,51.4303,35.8078) was read on 13 December 2026, Pacific time. This URL is live. Use the bundled extract to reproduce this revision. The extract keeps selected highway classes, river segments and closed building polygons intersecting the study area by bounding box. Whole source ways can extend beyond the frame. Edit timestamps record database changes and do not establish when a street was observed.

The alignment follows [1172084494](https://www.openstreetmap.org/way/1172084494) and part of [209018585](https://www.openstreetmap.org/way/209018585). The roundabout consists of [783749661](https://www.openstreetmap.org/way/783749661), [1436386466](https://www.openstreetmap.org/way/1436386466), [1436386465](https://www.openstreetmap.org/way/1436386465) and [1546396424](https://www.openstreetmap.org/way/1546396424).
