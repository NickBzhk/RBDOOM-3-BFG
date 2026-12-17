# RBDOOM Launcher

Optional Qt 6 desktop launcher for an existing RBDOOM installation. It runs as a separate process and leaves the upstream engine build unchanged. The UI, preferences, process lifecycle and Steam session logic are shared across Windows, Linux and macOS.

## Mac setup

1. Quit any previous launcher. Double-click **Install RBDOOM.command** in the extracted repository. Terminal shows build output while uv prepares Python 3.11 and builds the app. Open **RBDOOM Launcher.app** directly on subsequent runs. To rebuild, first move the old app out of the source folder.
2. **Install to Applications** copies the built launcher to Applications (or your personal Applications folder if needed). If the standard engine is missing, **Install engine** fetches the signed Mac Source Ports build. Allow space for a 1.5 GB disk image and the installed engine. Neither action requires Steam.
3. Choose **RBDoom3BFG.app** for the standard game. Under **Game files**, select a detected copy or use **Browse…** to pick the DOOM 3 BFG Edition folder or its **base** subfolder. Look for `_common.resources`, `_ordered.resources`, `_sound_pc.resources` and `maps/mars_city1.resources`. The launcher checks for these files without verifying every asset. External folders get separate save profiles under the launcher's application data directory. Moving a game folder changes its profile key.
4. Choose **Get files from Steam**. Allow at least 8 GiB and choose one method.
   - **Do it yourself in Steam** uses your current desktop session. Click **Open Steam Console** to reveal the hidden Console tab. Copy the game command, paste it into Steam and press Return. In step 3 select English, German, French, Italian, Spanish or Japanese. Repeat with the language command. A green check confirms each copy. Each downloaded language has its own save profile. Select installed languages under **Game files**. The launcher UI remains in English. Wait for Steam to confirm both downloads before selecting **Use Steam files**. The counter checks for required files and pending transfers. It cannot verify the full installation. Keep the downloaded folders in place. Upstream reports incomplete downloads with this method. If necessary, use the Terminal option for a separate verified copy.
   - **Open Steam download in Terminal** downloads and verifies automatically. The setup script asks for your Steam account name in Terminal. Enter only the account name there. Valve’s [SteamCMD](https://developer.valvesoftware.com/wiki/SteamCMD) handles the password and Steam Guard prompts. It may require a separate sign-in even with the desktop client open. The launcher only reads setup status and local game files. Valve’s tool may cache its own login.
5. For the Terminal option, follow progress in Terminal. The script installs the Windows data from your licensed copy into `~/Library/Application Support/RBDOOM Launcher/Steam/DOOM 3 BFG Edition` and requests validation. Press Control-C in Terminal to interrupt. Closing the launcher leaves the download running. After a failed sign-in, click **Try again** and complete sign-in in Terminal. For other errors check the message there. Once complete, select **Use Steam files** or **Search again**. You can also run **Download DOOM 3.command** separately. Intel SteamCMD builds may require Rosetta on Apple Silicon.
6. Press **Play**. **Use Steam features** is optional and independent of file discovery.

These are source setup scripts. macOS may require approval to open downloaded files. The launcher is locally signed. To remove it, move the launcher app to Trash. The engine, game data and profiles remain separate.

## Build and run

Use a 64-bit Python 3.11 environment on the target OS. From this directory, create and activate a virtual environment, then run:

```sh
python -m pip install -r requirements.txt
python launcher.py
python package.py
```

Packaging replaces the generated bundle in `build/dist`. On macOS open the .app. On Windows and Linux keep the executable and its accompanying directory together. Remove the launcher to return to direct engine startup. No game data is bundled.

## Controls

- Select an installed RBDoom3BFG executable if automatic discovery does not find it. Select game files separately. The launcher searches Steam libraries and the engine directory.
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

Run `python -m unittest -v` here with the dependencies installed. On macOS, run the installer with `--check` to test packaging without opening the app. Apple Silicon checks cover packaging, SteamCMD startup without login, simulated sign-in failure and retry, split folder detection, process cancellation and directory selection. A complete Steam download, installation on a clean Mac and campaign startup from that download still need verification.

Test local play, connected play, missing dependencies, immediate launch, settings recovery, engine failure and a normal exit on each platform. Use isolated profiles. Check elapsed time after exit, game presence and overlay activation separately. Do not publish a signed release until platform distribution terms and third-party notices have been reviewed.
