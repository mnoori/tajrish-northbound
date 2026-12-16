"""Exercise the optional installer on a tiny local archive without network access."""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

source = Path(__file__).resolve().parents[1] / "unreal/restore.py"
spec = importlib.util.spec_from_file_location("restore", source)
restore = importlib.util.module_from_spec(spec)
spec.loader.exec_module(restore)


def describe(data):
    return [len(data), hashlib.sha256(data).hexdigest()]


class Installer(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.root = Path(scratch.name).resolve()
        self.original = restore.ROOT
        restore.ROOT = self.root
        self.addCleanup(setattr, restore, "ROOT", self.original)
        self.file = "Content/Tehran/Objects/Taxi.uasset"
        self.optional = "Art/Cast/Core/base.obj"
        self.z = self.root / "tajrish-test-01.zip"
        self.packs = [self.pack(self.z, self.file, False),
                      self.pack(self.root / "tajrish-source-01.zip", self.optional, True)]
        self.write_manifest()

    def pack(self, path, name, optional):
        with zipfile.ZipFile(path, "w") as z:
            z.writestr(name, b"sample")
        size, digest = describe(path.read_bytes())
        return dict(name=path.name, optional=optional, bytes=size, sha256=digest,
                    files={name: describe(b"sample")})

    def write_manifest(self):
        (self.root / "ContentPacks.json").write_text(json.dumps(
            dict(release="v0.2.0", archives=self.packs)), encoding="utf-8")

    def check(self, verify=False, cast=False):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            restore.restore(argparse.Namespace(verify=verify, cast_source=cast, from_dir=self.root))

    def test_install_resume_and_verify(self):
        with self.assertRaisesRegex(ValueError, "missing"):
            self.check(verify=True)
        self.check()
        self.assertFalse((self.root / self.optional).exists())
        self.assertEqual((self.root / self.file).read_bytes(), b"sample")
        self.z.unlink()
        self.check()
        self.check(verify=True)
        self.check(cast=True)
        self.check(verify=True, cast=True)
        self.assertEqual((self.root / self.optional).read_bytes(), b"sample")

    def test_edits_are_preserved_before_other_downloads(self):
        self.check(cast=True)
        (self.root / self.file).unlink()
        changed = self.root / self.optional
        changed.write_bytes(b"edited")
        with self.assertRaisesRegex(ValueError, "edits"):
            self.check(cast=True)
        self.assertFalse((self.root / self.file).exists())
        self.assertEqual(changed.read_bytes(), b"edited")

    def test_tampered_archive(self):
        data = self.z.read_bytes()
        self.z.write_bytes(b"X" + data[1:])
        with self.assertRaisesRegex(OSError, "checksum"):
            self.check()
        self.assertFalse((self.root / self.file).exists())

    def test_tampered_member(self):
        self.packs[0]["files"][self.file] = describe(b"edited")
        self.write_manifest()
        with self.assertRaisesRegex(ValueError, "Checksum"):
            self.check()
        self.assertFalse((self.root / self.file).exists())

    def test_wrong_tree(self):
        for bad in ["../example", "Tools/Example.py", "/Content/Tehran/Foo.uasset",
                    "Content/Tehran/../Other.uasset", "Content/Tehran/tool.exe",
                    "Art/Cast/Core/../../other", r"Art/Cast/Core/..\..\file"]:
            with self.subTest(path=bad), self.assertRaises(ValueError):
                restore.destination(bad)


if __name__ == "__main__":
    unittest.main()
