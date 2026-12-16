# Vanak Square · second scenery layer

This stage adds a tea seller and customers, a samovar on a wheeled cart, small café tables, a bicycle with a flower basket, end-wall shops, graded paving, a sealed curb and a western street backdrop. The shops, people and activities are original imagined street scenes. The backdrop starts on the mapped alignment of Mollasadra and bends behind landscaping. The existing Survey route, lane edges and vehicle physics stay unchanged. The western backdrop is scenery only.

## Integration

1. Keep the earlier CornerArt meshes and their placements. From Studio run the following command to import the 12 extra meshes into Unreal.

   ```powershell
   & .\Tools\Editor.ps1 '..\_work\VanakArt\Bake'
   ```

2. Append the UTF-8 lines of `Vanak.plan` once to `Content/Drive/Corridor/Corners.plan` with a newline between layers. The file adds 172 placements using the 12 extra meshes and existing assets. The importer checks the stage manifest and rejects any name already in the first stage.
3. Use `Mobile/city.tjz` as the complete replacement packet for the optional Survey on mobile. It includes both scenery layers, all previous signals and the original route assets. The initial mobile route needs no changes.

The packet contains 652 models and 18,959 placements in 16,593,661 compressed bytes. Its SHA-256 is `1702e834811747a2877c0310f0497f65ff9583abc55bc3e5b1cd8beb17e454ff`. The previous 640 model payloads and their placements are preserved. See `packet.json` for counts, byte limits and component sizes.

## Verification

- `checks.json` covers the two low lots and the curb seam with 21,709 downward probes. Previously 15,043 reached the bare underlying terrain. All sampled positions now have a continuous overlying surface. No added roadway intrusions were found in 1,483,747 desktop and 251,905 phone samples.
- `contacts.json` compares object origins with ground surfaces. The cart origin is over the recessed center of a stone rosette. Its four tires contact the raised ring with about 4 mm of settlement. The two bicycle tires touch the walk within 0.2 mm.
- `decoder.json` and `views.json` cover the decoded phone packet. Numeric ray checks at NorthCards camera positions 11–20 found no exposed valley terrain. The cart and people appear in the sight lines of 15, 18, 19 and 20. These checks measure geometry. Use a live build for the final material, light and shadow review.

## Repeatable export

To regenerate this stage from the original Survey and frozen adjacent `../CornerArt` inputs, run the following command from `Studio/_work/VanakArt` in the existing local tool environment. It regenerates local outputs and runs the geometry, packet and camera checks. The Unreal import remains a separate step.

```powershell
& "$env:LOCALAPPDATA\Tajrish\Work\venv\Scripts\python.exe" -B -X utf8 author.py
```

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0. The initial street alignment uses [way 4299862](https://www.openstreetmap.org/way/4299862) from the existing Survey extract. Preserve the Survey geography credits and source-data offer when distributing this layer.
