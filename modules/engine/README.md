# Apple Silicon engine for Setup

The macOS arm64 package includes the fork executable and matching SPIR-V shaders. The executable uses the installed Mac Source Ports RBDoom3BFG 1.6.0 libraries and resources. Keep that bundle installed. Game files come from the user's own BFG Edition installation. The original engine remains selectable.

## Build and update

- Build the bundled archive from the matching fork sources and pinned submodules. Enable [movement](../immersive-movement/README.md) (`-DRBDOOM_IMMERSIVE_MOVEMENT=ON`), [headphone audio](../headphone-audio/README.md) (`-DRBDOOM_HEADPHONE_AUDIO=ON`), [held aim and Immersive HUD](../immersive-hud/README.md) (`-DRBDOOM_IMMERSIVE_HUD=ON`), `-DRBDOOM_GAMEPLAY_EVENTS=ON`, [fast save reloads](../fast-reload/README.md) (`-DRBDOOM_FAST_RELOAD=ON`), [loose file lookup](../fast-lookup/README.md) (`-DRBDOOM_FAST_LOOKUP=ON`) and [batched compression progress](../texture-progress/README.md) (`-DRBDOOM_BATCH_TEXTURE_PROGRESS=ON`). The shader sources are unchanged and the package reuses the existing SPIR-V shaders. See the root license and exceptions. Initialize the recursive submodules and follow the [macOS build instructions](../../README.md#compile_macos).
- Build arm64 with MoltenVK, SDL 2.32.10 headers and the Mac Source Ports SDL 2.30.3 library, OpenAL Soft 1.23.1 and the corresponding Mac Source Ports libraries. The tested build used ISPC 1.27, CMake 3.31.6 and the shader compiler from Vulkan SDK 1.4.313.1. Check `otool -L` for the three @rpath library names in [fork_engine.py](../launcher/fork_engine.py). Avoid references to local Homebrew libraries.
- Stage the executable as `build/arm64/RBDoom3BFG` and the ShaderMake output from this revision under `build/arm64/base/renderprogs2/spirv`. Run `python3 modules/engine/pack.py` on Apple Silicon to refresh `macos-arm64/runtime.zip`. Keep the matching source revision and licensing information with any distribution. The helper is locally signed. This is a development build without notarization.
- Build Setup using the root installer. The packaged app contains the helper and shaders. Running the launcher from Python uses the local staging directory instead. Windows, Linux and Intel Mac builds retain executable discovery without this ARM64 helper.

## Verify or disable

Select each engine in Setup, install, and open the game directly. Confirm the selected executable and load Mars City. The fork uses its own ForkProfiles directory and links its shaders into that profile. Switching back to Original RBDOOM restores its own saves. No save migration is performed. To disable the fork, choose Original RBDOOM and finish setup again.
