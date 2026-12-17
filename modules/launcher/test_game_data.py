# SPDX-License-Identifier: GPL-3.0-or-later
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from game_data import REQUIRED, candidates, prepare_profile, retail_base


class GameDataTests(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()

    def game(self, folder):
        base = folder / "base"
        for name in REQUIRED:
            file = base / name
            file.parent.mkdir(exist_ok=True, parents=True)
            file.write_bytes(b"test")
        return base

    def test_manual(self):
        base = self.game(self.root)
        self.assertEqual(retail_base(base), base)
        self.assertEqual(retail_base(self.root), base)
        self.assertIsNone(retail_base(base / "maps"))
        (self.root / ".downloading").touch()
        self.assertIsNone(retail_base(base))
        self.assertIsNone(retail_base(self.root))
        (self.root / ".downloading").unlink()
        (base / REQUIRED[0]).write_bytes(b"")
        self.assertIsNone(retail_base(base))

    def test_libraries(self):
        apps = self.root / "steamapps"
        one = self.game(apps / "common/DOOM 3 BFG Edition")
        other = self.root / "Other Library"
        two = self.game(other / "steamapps/common/Custom")
        (apps / "libraryfolders.vdf").write_text(f'"path" "{other}"')
        (other / "steamapps/appmanifest_208200.acf").write_text('"installdir" "Custom"')
        self.assertEqual(list(candidates(None, str(two), [self.root])), [two, one])

    def test_profile(self):
        base = self.game(self.root / "Retail")
        (base / "savegame").mkdir()
        (base / "D3BFGConfig.cfg").touch()
        for _ in range(2):
            target = prepare_profile(base, self.root / "profiles") / "base"
            self.assertEqual(retail_base(target), target)
            self.assertFalse((target / "savegame").exists())
            self.assertFalse((target / "D3BFGConfig.cfg").exists())
