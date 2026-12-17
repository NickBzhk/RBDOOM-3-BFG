# SPDX-License-Identifier: GPL-3.0-or-later
"""Build on each target OS using the active Python environment."""
from pathlib import Path
import os
import sys
from PyInstaller.__main__ import run

root = Path(__file__).resolve().parent
os.chdir(root)
args = ["--windowed", "--name", "RBDOOM Launcher", "--distpath", "build/dist",
        "--workpath", "build/work", "--specpath", "build", "--noconfirm"]
if sys.platform == "darwin":
    args += ["--icon", str(root.parents[1] / "neo/sys/posix/res/Doom3BFG.icns"),
             "--osx-bundle-identifier", "io.github.nickbzhk.rbdoom-launcher"]
run(args + ["launcher.py"])
