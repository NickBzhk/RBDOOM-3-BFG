# SPDX-License-Identifier: GPL-3.0-or-later
"""Apple Silicon adapter for the fork executable and shared Mac Source Ports data."""
import os
from pathlib import Path
import sys

LIBRARIES = ("libMoltenVK.dylib", "libSDL2-2.0.0.dylib", "libopenal.1.dylib")


def runtime(bundle):
    if sys.platform != "darwin" or os.uname().machine != "arm64":
        return None
    if bundle:
        helpers = bundle / "Contents/Helpers"
        binary = helpers / "RBDoom3BFG"
        if not binary.is_file():
            binary = helpers / "Game.app/Contents/MacOS/RBDoom3BFG"
        shaders = bundle / "Contents/Resources/renderprogs2"
    else:
        build = Path(__file__).resolve().parents[2] / "build/arm64"
        binary, shaders = build / "RBDoom3BFG", build / "base/renderprogs2"
    if (binary.is_file() and os.access(binary, os.X_OK)
            and (shaders / "spirv/builtin/post/taa.cs.bin").is_file()):
        return binary, shaders
    return None


def compatible(app):
    if not app or app.name != "RBDoom3BFG.app":
        return False
    contents = app / "Contents"
    base = contents / "Resources/base"
    return (all((contents / "MacOS" / name).is_file() for name in LIBRARIES)
            and (base / "_rbdoom_core.pk4").is_file()
            and (base / "_rbdoom_global_illumination_data.pk4").is_file())


def configure(app, shaders, profile, env):
    # Only touch our own link. Never replace a user's shader directory.
    link = profile / "base/renderprogs2"
    if link.is_symlink() and link.readlink() != shaders:
        link.unlink()
    if not link.is_symlink():
        link.symlink_to(shaders, target_is_directory=True)
    env.insert("DYLD_LIBRARY_PATH", str(app / "Contents/MacOS"))
    return ["+set", "fs_basepath", str(app / "Contents/Resources")]
