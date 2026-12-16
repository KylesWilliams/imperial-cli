import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from imperial_cli import scaffold, package_gma


class GmaTests(unittest.TestCase):
    def test_staging_and_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = scaffold(base, "demo-addon")
            (root / ".env").write_text("fixture")
            gmad = base / "gmad.exe"
            gmad.touch()
            output = base / "demo.gma"
            def fake_run(args, **kwargs):
                self.assertEqual(args[1:3], ["create", "-folder"])
                stage = Path(args[3])
                self.assertTrue((stage / "lua/autorun/demo_addon.lua").is_file())
                self.assertFalse((stage / ".env").exists())
                self.assertEqual(json.loads((stage / "addon.json").read_text())["tags"], ["roleplay"])
                self.assertEqual(kwargs["cwd"], gmad.parent)
                Path(args[5]).write_bytes(b"GMADfixture")
            with patch("imperial_cli.subprocess.run", side_effect=fake_run):
                self.assertEqual(package_gma(root, output, gmad, "Demo", tags=["roleplay"]), 1)
            self.assertEqual(output.read_bytes(), b"GMADfixture")
            self.assertFalse((root / "addon.json").exists())
            with self.assertRaises(FileExistsError):
                package_gma(root, output, gmad, "Demo")
            with self.assertRaises(ValueError):
                package_gma(root, base / "bad.gma", gmad, "Demo", tags=["unknown"])
            with patch("imperial_cli.subprocess.run"):
                with self.assertRaises(ValueError):
                    package_gma(root, base / "missing.gma", gmad, "Demo")
            self.assertFalse((base / "missing.gma").exists())
