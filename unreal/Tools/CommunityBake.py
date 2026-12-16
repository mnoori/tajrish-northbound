"""Run in a fresh *public* UE 5.9 project after CommunityCast.py."""
from pathlib import Path
import unreal as ue

root = Path(__file__).resolve().parents[1]
assets = ue.EditorAssetLibrary
directory = "/Game/Tehran/"
if any((root / "Content/Tehran" / p).exists() for p in
       ("Hair", "Textures/T_Cadence.uasset", "Materials/M_PortraitureLaleh.uasset")):
    raise RuntimeError("Use a clean public checkout. Never mix the two character libraries.")

names = {"Laleh", "Roham", "RohamSeat", "Barista05", "Masoud", "OrchardKeeper"}
for prefix, ids in (("Local", range(12)), ("Patio", (1, 4, 10)),
                    ("Seated", (0, 1, 4, 7, 10)), ("Driver", (0, 2, 3, 4, 6, 7, 9, 11))):
    names.update(f"{prefix}{i:02d}" for i in ids)

source = root / "_work/Community"
if not all((source / f"{name}.tj").is_file() for name in names):
    raise RuntimeError("Run Tools/CommunityCast.py first.")

# The body materials look up this *path*. Supply fine grain from our
# CC0 Poly Haven normal map, independently of any studio face resources.
grain = directory + "Textures/T_PerformerSkinMicro3_N"
if not assets.does_asset_exist(grain):
    if not assets.duplicate_asset(directory + "Textures/T_Leather_N", grain):
        raise RuntimeError("Missing T_Leather_N. Restore the public textures first.")
    if not assets.save_asset(grain, False):
        raise RuntimeError("Could not save the new surface detail.")

for i, name in enumerate(sorted(names)):
    if not ue.StreetBaker.import_street_mesh(str(source / f"{name}.tj"), name):
        raise RuntimeError(f"Failed importing {name}")
    if i % 5 == 0:
        ue.SystemLibrary.collect_garbage()
ue.log(f"Imported {len(names)} public character meshes.")
