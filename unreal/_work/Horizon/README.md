# Horizon facade comparison

This is an isolated art candidate for 35 Dokan shops and 20 Imarat apartments. None of the regular baked objects or materials are overwritten. Derivation, checks and reports stay in this directory. Only the optional Unreal importer creates extra assets in Content.

## What changes in the distance

Dokan retains its existing near and medium levels, including the 0.244 screen threshold. Its final level at 0.071 consolidates the opaque finish materials and removes strictly enclosed triangles. Imarat retains its single authored mesh until projected size falls below the first new threshold. Its extra levels begin at approximately 115 m and 190 m for the reference 76° horizontal field of view, 16:9 aspect, unit scale and default LOD bias. Actual switch distances depend on scale, projection and renderer settings.

Far masonry uses a single opaque, lit material. Scanned textures contribute their mean linear-light tint and surface response. Vertex RGB carries tint, alpha carries emissive strength, UV0 carries roughness and metal. Exposed surfaces keep positions and normals. Small distant hardware is simplified in the apartments. Protected sign, window, vitrine and light sections keep the original material and vertex buffers at every distance where they existed. Bounds remain unchanged. The transitions use the normal engine LOD selection. Shader blending is unchanged. Inspect the texture-to-tint transition under sun and dusk before enabling it by default.

## Reproduce offline

From Studio, use the existing art environment.

```powershell
$artPython = Join-Path $env:LOCALAPPDATA 'Tajrish/Work/venv/Scripts/python.exe'
& $artPython -B _work/Horizon/Author.py --all
& $artPython -B _work/Horizon/Verify.py --all
& $artPython -B _work/Horizon/Trace.py
```

Omit `--all` from both authoring and verification for a four-object pilot covering Dokan03, Dokan12, Imarat06 and Imarat12. Optional `Trace.py --recording FILE --step 10 --speed 13.9` sets the recorded Avenue path, survey sampling interval in metres and reference speed in metres per second.

## Checks for this candidate

- `manifest.json` records file paths, SHA-256 hashes, thresholds, protected materials, counts and removal reasons per asset. `savings.tsv` lists each far level and the original baseline.
- `statistics.json` and `visibility.tsv` record 525 ray-cast views across the new levels. At 1,920 px width, 110 of 5,931,456 covered pixels lost silhouette coverage. No protected surface pixel was lost. These are geometric comparisons with the old far mesh. They do not test Unreal shading, antialiasing or temporal behavior.
- Across all 55 farthest variants the section count is 208 compared with 558, and triangle count is 56,800 compared with 86,564. Each measured section represents an authored material section per level. The imported mesh still needs its full near material slot table.
- `projection.json`, `trace.tsv` and `survey.tsv` model pre-occlusion visibility with bounds, culling, projected size, per-layer grouping and the default chase camera. The 1,026 Bench30 poses average 332.03 candidate sections compared with 428.05 stock. The 1,323 Survey poses average 121.30 compared with 173.28. GPU instance culling, shadow passes, occlusion, renderer overrides and camera springs can change real results. Measure packaged frame time and draw calls separately.

## Optional editor import and A/B

After reviewing the candidate, the build owner can run one of the following import commands from Studio. The first imports four pilot meshes. The second imports the full set.

```powershell
& .\Tools\Editor.ps1 '..\_work\Horizon\UEImport' 'pilot'
& .\Tools\Editor.ps1 '..\_work\Horizon\UEImport'
```

The importer checks source and derivative hashes and material availability first. It creates or updates only `/Game/Tehran/Materials/M_HorizonMasonry` and the `/Game/Tehran/Objects/HorizonDokanNN` and `HorizonImaratNN` meshes. This separate command leaves the regular art stamps unchanged.

For runtime comparison, select the alternate model inside `FTehran::LoadSet` only when the optional switch is enabled and that package exists. Leave each original label, kit key, transform, shadow flag and cull distance intact. These assets use instanced kits. The unmodified game does not load the staged meshes. Compare from identical recordings, light settings, resolution and camera positions. Check frame timing, transitions around both Imarat distances, sign legibility and dark windows looking both ways along the avenue.
