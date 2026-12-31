import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("update_cask", ROOT/"scripts/update-cask.py")
update = importlib.util.module_from_spec(spec)
spec.loader.exec_module(update)


class UpdateCaskTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root/"Casks/cell.rb"
        self.path.parent.mkdir()
        # Fixed synthetic baseline: tests remain valid as the real tap advances.
        source = ROOT/"Casks/cell.rb"
        pin = update.metadata(source)
        self.original = source.read_bytes().replace(pin["version"].encode(), b"0.1.0-alpha", 1).replace(pin["sha256"].encode(), b"1"*64, 1)
        self.path.write_bytes(self.original)
        self.current = update.metadata(self.path)
        self.git("init", "-q")
        self.git("add", "Casks/cell.rb")
        self.git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                 "commit", "-qm", "Initial cask")

    def git(self, *args):
        subprocess.run(["git", "-C", self.root, *args], check=True, capture_output=True)

    def test_verified_new_version_updates_both_fields_only(self):
        called = []
        digest = "a"*64
        update.update(self.root, "0.1.1-alpha", digest, fetch=lambda *args: called.append(args))
        self.assertEqual(called, [("https://github.com/iDevEngineer/cell/releases/download/v0.1.1-alpha/Cell-v0.1.1-alpha-macos-arm64.zip", digest)])
        self.assertEqual(update.metadata(self.path)["version"], "0.1.1-alpha")
        self.assertEqual(update.metadata(self.path)["sha256"], digest)
        expected = self.original.replace(self.current["version"].encode(), b"0.1.1-alpha", 1).replace(self.current["sha256"].encode(), digest.encode(), 1)
        self.assertEqual(self.path.read_bytes(), expected)

    def test_invalid_downgrade_overwrite_refused_before_downloading(self):
        def forbidden(*args):
            self.fail("Download must not occur")
        for version, digest in (("0.0.9-alpha","a"*64), (self.current["version"],"a"*64),
                                ("../../bad","a"*64), ("0.1.1-01","a"*64), ("0.1.1-alpha","bad")):
            with self.subTest(version=version, digest=digest):
                with self.assertRaises(ValueError):
                    update.update(self.root, version, digest, fetch=forbidden)
                self.assertEqual(self.path.read_bytes(), self.original)

    def test_checksum_failure_and_same_pin_preserve_source(self):
        def denied(*args):
            raise ValueError("synthetic checksum mismatch")
        with self.assertRaises(ValueError):
            update.update(self.root, "0.1.1-alpha", "b"*64, fetch=denied)
        calls = []
        update.update(self.root, self.current["version"], self.current["sha256"], fetch=lambda *args: calls.append(args))
        self.assertEqual(len(calls), 1)
        self.assertEqual(self.path.read_bytes(), self.original)

    def test_existing_or_concurrent_edits_are_never_overwritten(self):
        marker = self.original + b"# existing edit\n"
        self.path.write_bytes(marker)
        with self.assertRaises(ValueError):
            update.update(self.root, "0.1.1-alpha", "c"*64, fetch=lambda *args: self.fail("Unexpected download"))
        self.assertEqual(self.path.read_bytes(), marker)
        self.path.write_bytes(self.original)
        def concurrent(*args):
            self.path.write_bytes(marker)
        with self.assertRaises(ValueError):
            update.update(self.root, "0.1.1-alpha", "c"*64, fetch=concurrent)
        self.assertEqual(self.path.read_bytes(), marker)

    def test_semver_prerelease_order(self):
        for left, right in (("0.1.1-alpha","0.1.1-alpha.2"), ("0.1.1-alpha.2","0.1.1-alpha.10"),
                            ("0.1.1-alpha","0.1.1"), ("0.1.0","0.1.1-alpha")):
            self.assertLess(update.version_key(left), update.version_key(right))


if __name__ == "__main__":
    unittest.main()
