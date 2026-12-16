"""Restore or verify Tajrish's optional Unreal assets with Python 3.10+."""
import argparse
import hashlib
import io
import json
import re
import shutil
import sys
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

ROOT = Path(__file__).resolve().parent
RELEASES = "https://github.com/mnoori/tajrish-northbound/releases/download"
MAX_BYTES = 128 * 1024 * 1024


def destination(name):
    # Allow only the two asset trees. Never use extractall or install scripts.
    rel = PurePosixPath(name)
    if not (re.fullmatch(r"[a-zA-Z0-9_./ -]+", name) and rel.as_posix() == name
            and ".." not in rel.parts and not rel.is_absolute()):
        raise ValueError(f"Invalid asset path {name!r}")
    if not ((name.startswith("Content/Tehran/") and name.endswith(".uasset"))
            or name.startswith(("Art/Cast/Core/", "Art/Cast/Library/"))):
        raise ValueError(f"Unexpected asset {name}")
    dest = ROOT.joinpath(*rel.parts)
    if dest.resolve() != dest or dest.is_symlink():
        raise ValueError(f"Refusing a redirected path {name}")
    return dest


def matches(path, spec):
    size, digest = spec
    if not path.is_file() or path.stat().st_size != size:
        return False
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest() == digest


def fetch(tag, pack, folder):
    filename = pack["name"]
    if not re.fullmatch(r"tajrish-[a-z0-9-]+\.zip", filename):
        raise ValueError(f"Invalid archive name {filename!r}")
    size = pack["bytes"]
    if not 0 < size <= MAX_BYTES:
        raise ValueError(f"Invalid archive size for {filename}")
    url = f"{RELEASES}/{tag}/{filename}"
    for attempt in range(3):
        try:
            if folder:
                source = (folder / filename).open("rb")
            else:
                source = urllib.request.urlopen(url, timeout=90)
            with source:
                data = source.read(size + 1)
            if len(data) == size and hashlib.sha256(data).hexdigest() == pack["sha256"]:
                return io.BytesIO(data)
            raise OSError(f"Size or checksum failed for {filename}")
        except OSError:
            if folder or attempt == 2:
                raise
            print(f"Retrying {filename}...", flush=True)
            time.sleep(2 ** attempt)


def unpack(tag, pack, missing, folder):
    table = pack["files"]
    with fetch(tag, pack, folder) as src, zipfile.ZipFile(src) as archive:
        entries = archive.infolist()
        if len(entries) != len(table) or set(archive.namelist()) != set(table):
            raise ValueError(f"Unexpected contents in {pack['name']}")
        for name in missing:
            size, digest = table[name]
            if not 0 < size <= MAX_BYTES or archive.getinfo(name).file_size != size:
                raise ValueError(f"Invalid asset size for {name}")
            data = archive.read(name)
            if len(data) != size or hashlib.sha256(data).hexdigest() != digest:
                raise ValueError(f"Checksum failed for {name}")
            dest = destination(name)
            dest.parent.mkdir(parents=True, exist_ok=True)
            # Exclusive creation also protects edits made during the download.
            with dest.open("xb") as f:
                f.write(data)
            if not matches(dest, table[name]):
                raise OSError(f"Write check failed for {name}. Move this file aside before retrying.")


def restore(args):
    manifest = json.loads((ROOT / "ContentPacks.json").read_text(encoding="utf-8"))
    tag = manifest["release"]
    if not re.fullmatch(r"v\d+\.\d+\.\d+", tag):
        raise ValueError("Invalid release tag")
    packs = [p for p in manifest["archives"] if args.cast_source or not p["optional"]]
    if (ROOT / "Content/Tehran/Hair/G_Laleh.uasset").exists():
        raise ValueError("Studio hair detected. Use a separate checkout for the public cast.")
    needed, changed, seen = [], [], set()
    total_bytes = 0
    for pack in packs:
        missing = []
        for name, spec in pack["files"].items():
            if name.casefold() in seen:
                raise ValueError(f"Duplicate asset {name}")
            seen.add(name.casefold())
            path = destination(name)
            if not path.exists():
                missing.append(name)
                total_bytes += spec[0]
            elif not matches(path, spec):
                changed.append(name)
        if missing:
            needed.append((pack, missing))

    if changed:
        print(f"{len(changed)} existing files differ. No files changed.", file=sys.stderr)
        for name in changed[:8]:
            print(f"  {name}", file=sys.stderr)
        raise ValueError("Keep your edits. Use a new checkout or move conflicting files aside.")
    if args.verify and needed:
        count = sum(len(names) for _, names in needed)
        raise ValueError(f"{count} missing files including {needed[0][1][0]}. Run without --verify to restore.")
    if needed:
        if shutil.disk_usage(ROOT).free < total_bytes + 32 * 1024 * 1024:
            raise OSError(f"Insufficient space for {total_bytes:,} bytes of assets.")
        transfer = sum(p["bytes"] for p, _ in needed)
        print(f"Restoring {tag} from {len(needed)} archives ({transfer / 1e6:.1f} MB).", flush=True)
        for i, (pack, missing) in enumerate(needed, 1):
            print(f"[{i}/{len(needed)}] {pack['name']} ({len(missing)} files)", flush=True)
            unpack(tag, pack, missing, args.from_dir)
    print(f"Verified {len(seen):,} files for {tag}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Check local files only. Never download or write.")
    parser.add_argument("--cast-source", action="store_true", help="Include optional CC0 figure and garment sources.")
    parser.add_argument("--from-dir", type=Path, help="Read previously downloaded ZIPs from this directory.")
    args = parser.parse_args()
    try:
        restore(args)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        sys.exit(f"Restore stopped. {exc}")


if __name__ == "__main__":
    main()
