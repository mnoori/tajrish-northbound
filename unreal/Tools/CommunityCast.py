"""Rebuild the public cast using the CC0 figures, custom wardrobe and portrait rigs.

Run only in a community checkout. The original licensed performer files are
neither required nor read. Import the results with CommunityBake.py in UE.
"""
from pathlib import Path
import hashlib
import json
import shutil


def generate():
    root = Path(__file__).resolve().parents[1]
    cast = root / "Art/Cast"
    for row in json.loads((cast / "credits.json").read_text(encoding="utf-8")):
        source = cast / row["file"]
        if row["license"] != "CC0-1.0" or not source.is_file() or hashlib.sha256(source.read_bytes()).hexdigest() != row["sha256"]:
            raise RuntimeError(f"Restore the CC0 inputs with restore.py --cast-source first. Missing or changed {source.name}")

    import Cast
    import PortraitFit
    from Wardrobe import lalehActor
    from Roham import brother
    from Pedestrians import individual

    dest = root / "_work/Community"
    dest.mkdir(parents=True, exist_ok=True)
    Cast.cache = PortraitFit.cache = dest

    lalehActor()
    brother("stand")
    brother("seat")
    cast_rows = Cast.archetypes()
    for i, row in enumerate(cast_rows):
        individual(i, row)

    def pose(name, i, posture):
        *parts, scarf, height = cast_rows[i]
        Cast.make(name, *parts, scarf=scarf, pose=posture, height=height)

    for i in (0, 2, 3, 4, 6, 7, 9, 11):
        pose(f"Driver{i:02d}", i, "drive")
    for i in (0, 1, 4, 7, 10):
        pose(f"Seated{i:02d}", i, "drive" if i == 0 else "seat")
    for i in (1, 4, 10):
        pose(f"Patio{i:02d}", i, "seat")
    for name, i in (("Barista05", 5), ("Masoud", 0), ("OrchardKeeper", 6)):
        shutil.copyfile(dest / f"Local{i:02d}.tj", dest / f"{name}.tj")


if __name__ == "__main__":
    generate()
