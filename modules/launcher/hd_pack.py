# SPDX-License-Identifier: GPL-3.0-or-later
"""Import only visual overrides from a local D3HDP BFG Lite download."""
from pathlib import Path
import shutil
import stat
from zipfile import ZipFile
from tempfile import TemporaryDirectory
from hashlib import sha256

MODDB = "https://www.moddb.com/mods/d3hdp-bfg-lite/downloads/d3hdp-bfg-lite"
NEXUS = "https://www.nexusmods.com/doom3/mods/1679?tab=files"
MOD = "mod_D3HDP_Lite"
LAYERS = ("textures", "materials", "models", "env", "skins")
MAX_SIZE = 12 * 1024**3


def locate(folder):
    if not folder:
        return None
    path = Path(folder)
    if path.name != MOD:
        path /= MOD
    if path.is_symlink() or any((path / name).is_symlink() for name in LAYERS):
        return None
    try:
        if (any(f.is_file() and f.stat().st_size for f in (path / "materials").glob("*.mtr"))
                and any(f.is_file() and f.stat().st_size for f in (path / "textures").glob("*/*")
                        if f.suffix.lower() in (".jpg", ".tga", ".dds", ".png"))
                and (path / "models").is_dir() and any((path / "models").iterdir())):
            return path
    except OSError:
        pass
    return None


def unpack(archive, library, cancelled=lambda: False, progress=lambda size: None):
    library.mkdir(parents=True, exist_ok=True)
    with ZipFile(archive) as entries:
        if len(entries.infolist()) > 100000:
            raise ValueError("Too many files in this archive.")
        files = []
        prefix = None
        for entry in entries.infolist():
            if cancelled():
                return None
            parts = entry.filename.replace(chr(92), "/").split("/")
            if MOD not in parts or entry.is_dir():
                continue
            start = parts.index(MOD)
            relative = parts[start + 1:]
            if not relative or relative[0] not in LAYERS:
                continue
            if (stat.S_ISLNK(entry.external_attr >> 16) or len(relative) < 2
                    or any(p in ("", ".", "..") or ":" in p for p in relative)):
                raise ValueError("Unsafe file in HD archive.")
            if prefix is not None and prefix != parts[:start]:
                raise ValueError("Choose an archive with a single HD pack.")
            prefix = parts[:start]
            files.append((entry, relative))
        total = sum(entry.file_size for entry, _ in files)
        if not files:
            raise ValueError("Select the full D3HDP BFG Lite ZIP.")
        if total > MAX_SIZE:
            raise ValueError("Select the full D3HDP BFG Lite ZIP (up to 12 GB unpacked).")
        # Reuse a verified import after a cancelled setup or a repeat install.
        digest = sha256()
        with archive.open("rb") as stream:
            while chunk := stream.read(1024 * 1024):
                if cancelled():
                    return None
                digest.update(chunk)
        destination = library / digest.hexdigest()
        if locate(destination):
            return destination / MOD
        if destination.exists():
            raise ValueError("An incomplete import exists. Extract the ZIP and choose its folder.")
        required = total + 512 * 1024**2
        if required > shutil.disk_usage(library).free:
            raise ValueError(f"Free up space first. HD import needs {required / 1e9:.1f} GB available.")
        with TemporaryDirectory(dir=library) as tmp:
            root = Path(tmp) / MOD
            written = 0
            for entry, relative in files:
                target = root.joinpath(*relative)
                target.parent.mkdir(parents=True, exist_ok=True)
                with entries.open(entry) as source, target.open("xb") as output:
                    while block := source.read(256 * 1024):
                        if cancelled():
                            return None
                        written += len(block)
                        output.write(block)
                        progress(written)
                    if output.tell() != entry.file_size:
                        raise ValueError("Incomplete HD archive.")
            if not locate(root):
                raise ValueError("Select the full D3HDP BFG Lite ZIP.")
            if cancelled():
                return None
            Path(tmp).rename(destination)
            return destination / MOD


def runtime(profile, engine):
    """Keep fs_basepath writes (generated images) out of the source port."""
    resources = engine / "Contents/Resources" if engine.suffix == ".app" else engine.parent
    base = resources / "base"
    if not base.is_dir():
        raise FileNotFoundError(f"Missing engine resources in {base}")
    root = profile / "HD Runtime"
    root.mkdir(exist_ok=True)
    link = root / "base"
    if link.is_symlink() and link.readlink() != base:
        link.unlink()
    if not link.is_symlink():
        link.symlink_to(base, target_is_directory=True)
    return root
