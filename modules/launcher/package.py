# SPDX-License-Identifier: GPL-3.0-or-later
"""Build on each target OS using the active Python environment."""
from pathlib import Path
import os
import sys
from PyInstaller.__main__ import run

root = Path(__file__).resolve().parent
os.chdir(root)
build = Path(os.environ.get("RBDOOM_BUILD", root / "build"))
args = ["--windowed", "--name", "RBDOOM Launcher", "--distpath", str(build / "dist"),
        "--workpath", str(build / "work"), "--specpath", str(build), "--noconfirm"]
if sys.platform == "darwin":
    args += ["--add-data", f"{root / 'install-mac.sh'}:."]
    args += ["--icon", str(root.parents[1] / "neo/sys/posix/res/Doom3BFG.icns"),
             "--osx-bundle-identifier", "io.github.nickbzhk.rbdoom-launcher"]
run(args + ["launcher.py"])
