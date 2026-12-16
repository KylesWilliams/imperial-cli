import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile
from imperial_cli import scaffold, validate, package

class CliTests(unittest.TestCase):
    def test_scaffold_package(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = scaffold(base, "test-addon")
            self.assertEqual(validate(root), [])
            (root / ".env").write_text("private")
            with self.assertRaises(FileExistsError):
                scaffold(base, "test-addon")
            out = base / "addon.zip"
            self.assertEqual(package(root, out), 1)
            with ZipFile(out) as z:
                self.assertEqual(z.namelist(), ["lua/autorun/test_addon.lua"])
            with self.assertRaises(FileExistsError):
                package(root, out)
            with self.assertRaises(ValueError):
                package(root, root / "inside.zip")
    def test_bad_name(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                scaffold(tmp, "../escape")
            self.assertTrue(validate(tmp))

    def test_realm_templates_and_preview(self):
        from imperial_cli import package_entries
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            for realm in ("client", "server"):
                root = scaffold(base, realm + "-addon", realm)
                expected = "lua/autorun/" + realm + "/" + realm + "_addon.lua"
                self.assertEqual([name for _, name in package_entries(root)], [expected])
                (root / "lua/.private").write_text("not packaged")
                self.assertEqual([name for _, name in package_entries(root)], [expected])
                out = base / (realm + ".zip")
                package(root, out)
                with ZipFile(out) as archive:
                    self.assertEqual(archive.namelist(), [expected])
            with self.assertRaises(ValueError):
                scaffold(base, "bad-addon", "invalid")
            self.assertFalse((base / "bad-addon").exists())
