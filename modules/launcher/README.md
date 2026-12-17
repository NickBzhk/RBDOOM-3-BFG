# RBDOOM Launcher

Optional Qt 6 desktop launcher for an existing RBDOOM installation. It runs as a separate process and leaves the upstream engine build unchanged. The UI, preferences, process lifecycle and Steam session logic are shared across Windows, Linux and macOS.

## Build and run

Use a 64-bit Python 3.11 environment on the target OS. From this directory, create and activate a virtual environment, then run:

```sh
python -m pip install -r requirements.txt
python launcher.py
python package.py
```

Packaging replaces the generated bundle in `build/dist`. On macOS open the .app. On Windows and Linux keep the executable and its accompanying directory together. Remove the launcher to return to direct engine startup. No game data is bundled.

## Controls

- Select an installed RBDoom3BFG executable if automatic discovery does not find it. The engine must already be able to locate its game data.
- Both checkboxes default to off. **Play** saves the selection when the process starts. **Use Steam features** requests a session for the duration of that process.
- **Don’t show this launcher again** launches immediately next time. Hold **Alt** (Mac **Option**) while opening the launcher to restore the window. The command-line option `--settings` also restores it. Clear the checkbox and press Play to persist the change.
- If Steam is unavailable, turn off Steam features and play locally.

## Compatibility

| Target | Discovery and optional integration | Verification |
| --- | --- | --- |
| macOS | Looks for the HD installation in Application Support, then /Applications/RBDoom3BFG.app. The HD preset retains the mod, audio config and zoom reticle. Uses Valve-signed libraries in the local Steam client and requests its overlay for the engine. | Apple Silicon development build |
| Windows | Looks beside the launcher or on PATH. For Steam set RBDOOM_STEAM_API to the absolute path of a trusted compatible steam_api64.dll. | Requires native verification |
| Linux | Looks beside the launcher or on PATH. For Steam set RBDOOM_STEAM_API to the absolute path of a trusted compatible libsteam_api.so. | Requires native verification |

Steam is experimental. Sign in to an account licensed for DOOM 3 before enabling it. An incompatible interface or a missing library can prevent connection. Overlay availability depends on the platform and renderer. The launcher does not forward achievements, manage Steam Cloud or follow a replacement engine after the first child exits. It never requests credentials. See [integration requirements](STEAM.md).

## Verification

Test local play, connected play, missing dependencies, immediate launch, settings recovery, engine failure and a normal exit on each platform. Use isolated profiles. Check elapsed time after exit, game presence and overlay activation separately. Do not publish a signed release until platform distribution terms and third-party notices have been reviewed.
