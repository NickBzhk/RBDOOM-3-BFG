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

if sys.platform == "darwin" and os.uname().machine == "arm64":
    from zipfile import ZipFile
    import subprocess

    bundle = build / "dist/RBDOOM Launcher.app"
    contents = bundle / "Contents"
    helper = contents / "Helpers/RBDoom3BFG"
    helper.parent.mkdir(exist_ok=True)
    with ZipFile(root.parent / "engine/macos-arm64/runtime.zip") as archive:
        helper.write_bytes(archive.read(helper.name))
        helper.chmod(0o755)
        for name in archive.namelist():
            if name.startswith("renderprogs2/spirv/") and name.endswith(".bin"):
                archive.extract(name, contents / "Resources")
    subprocess.run(["codesign", "--verify", helper], check=True)
    subprocess.run(["codesign", "--force", "--sign", "-", bundle], check=True)
    subprocess.run(["codesign", "--verify", "--deep", bundle], check=True)
