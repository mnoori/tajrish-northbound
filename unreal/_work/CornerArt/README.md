# Parkway, Vanak and Mellat

This folder contains a decorative overlay for the optional Survey drive. The four crossing corners, layouts and furnishings are game art. The map inputs, grade, road, crossings, curbs and original placements remain unchanged. The new shops, signage, mural art and landscaping illustrate the area and are not a field inventory.

## Windows

Run from Studio after generating a complete manifest. The Python bake verifies each hash against the active manifest and restricts import names to Corner assets. It does not process the shared object cache, base materials or map.

~~~powershell
& .\Tools\Editor.ps1 '..\_work\CornerArt\Bake'
~~~

Load the additive Corners.plan after Survey.plan for Survey drives only. Do not use the overlay as a replacement for the main Survey plan. The only other input required by this addition is the imported mesh set. No .lights, .road, obstacle or grade files are needed by the overlay. The two dynamic signal variants are independently authored by the game runtime team.

## Phone

Mobile/city.tjz is the full optional city payload. It replaces only the Survey copy of city.tjz. No changes are needed to the other Survey files. Every original mobile mesh blob and placement is retained. The ParkwayStop and ParkwaySlow objects each have two placements, with the identical transforms used by the original AvenueSignal instances in the Parkway junction. The runtime must render only the active state at each of those locations.

## Regeneration

Run these scripts with Python from the existing specialist virtual environment, without launching the editor. The active working directory should be this folder.

~~~powershell
$py = "$env:LOCALAPPDATA\Tajrish\Work\venv\Scripts\python.exe"
& $py -B -X utf8 author.py
& $py -B -X utf8 audit.py
& $py -B -X utf8 gardencheck.py
& $py -B -X utf8 portable.py
& $py -B -X utf8 decoder.py
& $py -B -X utf8 device_check.py
& $py -B -X utf8 visibility.py
& $py -B -X utf8 sightlines.py
~~~

The manifest records the input file hashes, generated models, materials, triangle counts and object totals. The static footprint and height audit checks coarse building and furniture footprints and sampled mesh clearance against player roads. The mobile test uses the project decoder with an in-memory GL target. Frustum estimates are static draw counts, not device timings.

The device check inspects the quantized triangles and both sets of signal transforms. Visibility and sightline checks use the local Embree ray tracer, with alpha-cut foliage omitted in both passes. The inspection views sample 112 × 63 rays using each chosen Atlas camera pose. Exposed ground denotes rays hitting the coarse underlying valley. The measurements help localize bare ground and occlusion problems. Native visual review is still needed for material appearance, lighting and head movement.

## Data

Source map geometry comes from the existing Survey project, © OpenStreetMap contributors under ODbL 1.0, https://www.openstreetmap.org/copyright. The original Survey geography notices and reusable map data still accompany this optional layer. The procedural changes use the project's existing meshes, material library and lettering, with no external photographs, downloads or new licensed packages.
