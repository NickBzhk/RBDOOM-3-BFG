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
        found = candidates(None, str(two), [self.root])
        self.assertEqual(list(found), [two, one])
        self.assertEqual(found[two], "Steam")

    def test_profile(self):
        base = self.game(self.root / "Retail")
        (base / "savegame").mkdir()
        (base / "D3BFGConfig.cfg").touch()
        for _ in range(2):
            target = prepare_profile(base, self.root / "profiles") / "base"
            self.assertEqual(retail_base(target), target)
            self.assertFalse((target / "savegame").exists())
            self.assertFalse((target / "D3BFGConfig.cfg").exists())

    def test_split_steam_packages(self):
        downloads = self.root / "steamapps/content/app_208200"
        base = self.game(downloads / "depot_208202")
        self.assertFalse(candidates(None, roots=[self.root]))
        audio = downloads / "depot_208203/base"
        (audio / "strings").mkdir(parents=True)
        (audio / "strings/english.lang").write_bytes(b"text")
        (audio / "_sound_pc_en.resources").write_bytes(b"audio")
        pending = downloads / "state_208200_208202.patch"
        pending.touch()
        self.assertIsNone(retail_base(base))
        pending.unlink()
        self.assertEqual(candidates(None, roots=[self.root]), {base: "Steam"})
        profile = prepare_profile(base, self.root / "profiles")
        self.assertEqual((profile / "base/strings/english.lang").read_bytes(), b"text")
        self.assertEqual((profile / "base/_sound_pc_en.resources").read_bytes(), b"audio")

    def test_language_profiles(self):
        downloads = self.root / "app_208200"
        base = self.game(downloads / "depot_208202")
        profiles = self.root / "profiles"
        for number, language, code in ((208204, "German", "gr"), (208208, "Japanese", "jp")):
            audio = downloads / f"depot_{number}/base"
            (audio / "strings").mkdir(parents=True)
            (audio / f"strings/{language.lower()}.lang").write_bytes(b"text")
            (audio / f"_sound_pc_{code}.resources").write_bytes(b"audio")
            self.assertEqual(retail_base(base), base)
            profile = prepare_profile(base, profiles, language=language)
            self.assertTrue((profile / f"base/_sound_pc_{code}.resources").is_file())
            self.assertTrue((profile / f"base/strings/{language.lower()}.lang").is_file())
        self.assertEqual(len(list(profiles.iterdir())), 2)
        with self.assertRaises(FileNotFoundError):
            prepare_profile(base, profiles, language="English")

    def test_steam_retains_completed_download_journal(self):
        downloads = self.root / "app_208200"
        base = self.game(downloads / "depot_208202")
        language = downloads / "depot_208203/base"
        (language / "strings").mkdir(parents=True)
        (language / "strings/english.lang").write_bytes(b"test")
        (language / "_sound_pc_en.resources").write_bytes(b"test")
        header = b"MO42" + bytes(20)
        end = bytes(20) + bytes([255] * 4)
        record = bytes(20) + bytes([4, 1, 0, 0])
        for depot in (208202, 208203):
            journal = downloads / f"state_208200_{depot}.patch"
            journal.write_bytes(header + record)
            self.assertIsNone(retail_base(base))
            journal.write_bytes(header + bytes(24) + end)
            self.assertIsNone(retail_base(base))
            journal.write_bytes(header + record + end)
            self.assertEqual(retail_base(base), base)
