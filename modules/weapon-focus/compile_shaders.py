"""Rebuild only the Apple Silicon weapon focus shaders with glslang and SPIR-V Tools."""
import itertools
from pathlib import Path
import re
import struct
import subprocess
from tempfile import TemporaryDirectory

root = Path(__file__).resolve().parents[2]
src = root / "neo/shaders"
post = src / "builtin/post"
out = root / "build/arm64/base/renderprogs2/spirv/builtin/post"


def compile_shader(work, name, stage, defines=()):
    binary = work / "shader.spv"
    cmd = ["glslangValidator", "-D", "--target-env", "vulkan1.2", "-V",
           "-S", stage, "-e", "main", "-DSPIRV=1", f"-I{work}", f"-I{src}"]
    if defines:
        cmd.extend(["-Os", "--hlsl-offsets", "--shift-ubo-binding", stage, "256",
                    "--shift-sampler-binding", stage, "128", "--shift-image-binding", stage, "384"])
    subprocess.run([*cmd, *("-D" + d for d in defines), work / (name + ".hlsl"), "-o", binary], check=True)
    subprocess.run(["spirv-val", "--target-env", "vulkan1.2", binary], check=True)
    return binary.read_bytes()


def variants(work, name, stage, **params):
    blob = bytearray(b"NVSP")
    for values in itertools.product(*params.values()):
        defines = [f"{k}={v}" for k, v in zip(params, values)]
        key = " ".join(defines).encode("ascii")
        data = compile_shader(work, name, stage, defines)
        blob.extend(struct.pack("<II", len(key), len(data)) + key + data)
    return blob + bytes(8)


def main():
    with TemporaryDirectory() as directory:
        work = Path(directory)
        # glslang treats float1 as float and rejects a register on a push constant.
        for path in [src / "global_inc.hlsl", src / "renderParmSet2.inc.hlsl", src / "renderParmSet13.inc.hlsl",
                     post / "postprocess.ps.hlsl", post / "taa.cs.hlsl",
                     post / "weaponDefocus.vs.hlsl", post / "weaponDefocus.ps.hlsl"]:
            text = re.sub(r"static \w+ (?:texelFetch|textureSize)\( Texture2D<float1>[^\n]*\n\{\n.*?\n\}\n",
                          "", path.read_text(), flags=re.S)
            text = re.sub(r"(VK_PUSH_CONSTANT ConstantBuffer<\w+> \w+)\s*:\s*register\( b0 \)", r"\1", text)
            (work / path.name).write_text(text)
        shaders = {
            "weaponDefocus.vs": variants(work, "weaponDefocus.vs", "vert", FOCUS_MSAA=(0, 1), USE_PUSH_CONSTANTS=(0, 1)),
            "weaponDefocus.ps": variants(work, "weaponDefocus.ps", "frag", FOCUS_MSAA=(0, 1), USE_PUSH_CONSTANTS=(0, 1)),
            "postprocess.ps": variants(work, "postprocess.ps", "frag", USE_PUSH_CONSTANTS=(0, 1)),
            "taa.cs": variants(work, "taa.cs", "comp", SAMPLE_COUNT=(1, 2, 4, 8),
                               USE_CATMULL_ROM_FILTER=(0, 1), USE_PUSH_CONSTANTS=(0, 1)),
        }
        out.mkdir(parents=True, exist_ok=True)
        for name, data in shaders.items():
            (out / (name + ".bin")).write_bytes(data)


if __name__ == "__main__":
    main()
