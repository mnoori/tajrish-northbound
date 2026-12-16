# Vanak · east approach

This is an additive placement patch for the optional Survey. It uses 45 models already present in the combined CornerArt, VanakArt and shared content. All geometry is original game artwork. The small pomegranate juice kiosk, its visitors, the mural, the arcade and the planting are imagined details. The turn path, traffic, lane edges and road grades stay unchanged.

## Integration

- Append the UTF-8 lines from `Wedge.plan` once to the existing `Content/Drive/Corridor/Corners.plan`, preserving the two prior stages. Keep a newline between layers. There is no additional mesh import.
- Use `Mobile/city.tjz` as a complete replacement for the optional mobile Survey packet. The packet already includes all prior stages.
- Preserve the existing Survey geography credits. This placement-only layer uses no new terrain or map extract.

## Checks

- `manifest.json` lists the original plan digest, additional placement count and existing model names.
- `packet.json` records byte counts and hashes. The exporter verifies the bytes of every model and all prior transforms before writing the report.
- `checks.json` contains the desktop and decoded mobile footprint and grade tests. The former visual lane end is sampled on a 5.8 cm grid over the exposed substrate.
- `decoder.json` exercises the existing JavaScript decoder in memory. `views.json` compares 14 geometric sight lines with eight forward, three angled and three reverse views. The tracer omits translucent foliage and moving traffic. Use a live build for the final lighting and materials check.

The frozen packet is 16,596,051 bytes with SHA-256 `1299374e8e49e85f2a54ea5dbcbbdff5c17926e8304af11e31a38124bbcf7c49`. The additive plan has 146 placements with SHA-256 `d7f505a27ec70b07e24ba74a0821551e45c486eff20379fdec73ec7f2df40b25`.

## Regeneration

In the original staging environment, run the following from `Studio/_work/Wedge` before integrating the new plan or packet. The input guards intentionally expect the two already-integrated earlier stages to avoid stacking the same patch twice.

```powershell
$python = "$env:LOCALAPPDATA\Tajrish\Work\venv\Scripts\python.exe"
& $python -B -X utf8 forecourt.py
& $python -B -X utf8 audit_wedge.py
& $python -B -X utf8 views.py
```
