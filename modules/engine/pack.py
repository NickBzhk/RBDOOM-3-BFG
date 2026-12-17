# SPDX-License-Identifier: GPL-3.0-or-later
"""Package a local arm64 build and its matching SPIR-V files for Setup."""
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZIP_DEFLATED

root = Path(__file__).resolve().parents[2]
build = root / "build/arm64"
output = root / "modules/engine/macos-arm64/runtime.zip"
shaders = build / "base/renderprogs2/spirv"
if not (shaders / "builtin/post/taa.cs.bin").is_file():
    raise SystemExit("Build the matching shaders first.")
with TemporaryDirectory() as folder:
    binary = Path(folder) / "RBDoom3BFG"
    data = (build / binary.name).read_bytes()
    # Anonymize absolute source paths in assertion strings without moving offsets.
    prefix = bytes(root) + b"/neo/"
    binary.write_bytes(data.replace(prefix, b"RBDOOM/neo/".rjust(len(prefix), b".")))
    binary.chmod(0o755)
    subprocess.run(["lipo", "-verify_arch", "arm64", binary], check=True)
    subprocess.run(["codesign", "--force", "--sign", "-", binary], check=True)
    subprocess.run(["codesign", "--verify", binary], check=True)
    archive = Path(folder) / output.name
    with ZipFile(archive, "w", ZIP_DEFLATED) as z:
        z.write(binary, binary.name)
        for shader in sorted(shaders.rglob("*.bin")):
            z.write(shader, shader.relative_to(build / "base"))
    output.parent.mkdir(parents=True, exist_ok=True)
    archive.replace(output)
