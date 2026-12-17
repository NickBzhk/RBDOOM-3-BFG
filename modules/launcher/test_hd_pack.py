# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch
from zipfile import ZipFile

import hd_pack
from game_data import prepare_profile


class PackTests(TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.library = self.root / "packs"
        self.archive = self.root / "pack.zip"
        with ZipFile(self.archive, "w") as z:
            for name in ("textures/walls/a.jpg", "materials/walls.mtr", "models/a.md5mesh",
                         "savegame/profile.bin", "autoexec.cfg", "maps/a.script", "renderprogs2/a.bin"):
                z.writestr(f"release/{hd_pack.MOD}/{name}", b"fixture")

    def test_visual_layers_and_cache(self):
        pack = hd_pack.unpack(self.archive, self.library)
        self.assertEqual(hd_pack.locate(pack.parent), pack)
        self.assertEqual(hd_pack.unpack(self.archive, self.library), pack)
        self.assertEqual({p.name for p in pack.iterdir()}, {"textures", "materials", "models"})
        base = self.root / "base"
        base.mkdir()
        profiles = self.root / "profiles"
        hd = prepare_profile(base, profiles, visuals=pack)
        vanilla = prepare_profile(base, profiles)
        self.assertNotEqual(hd, vanilla)
        self.assertFalse((vanilla / hd_pack.MOD).exists())
        self.assertEqual((hd / hd_pack.MOD / "textures/walls/a.jpg").read_bytes(), b"fixture")
        runtime = hd_pack.runtime(hd, self.root / "engine")
        self.assertEqual((runtime / "base").resolve(), base.resolve())
        self.assertEqual(runtime.parent, hd)

    def test_reject_traversal(self):
        with ZipFile(self.archive, "a") as z:
            z.writestr(f"release/{hd_pack.MOD}/textures/../../escape", b"x")
        with self.assertRaises(ValueError):
            hd_pack.unpack(self.archive, self.library)
        self.assertFalse(any(self.library.iterdir()))

    def test_cancel_and_space(self):
        self.assertIsNone(hd_pack.unpack(self.archive, self.library, lambda: True))
        with patch("hd_pack.shutil.disk_usage") as usage:
            usage.return_value.free = 1
            with self.assertRaises(ValueError):
                hd_pack.unpack(self.archive, self.library)
        self.assertFalse(any(self.library.iterdir()))
