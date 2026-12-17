# RBDOOM Launcher

Optional Qt 6 desktop launcher for an existing RBDOOM installation. It runs as a separate process and leaves the upstream engine build unchanged. The UI, preferences, process lifecycle and Steam session logic are shared across Windows, Linux and macOS.

## Mac setup

1. Quit any previous launcher. Double-click **Install RBDOOM.command** in the extracted repository. Terminal shows the setup prompts. Press Return to install in Applications or type **n** to keep the app beside the script. Setup uses uv to prepare Python 3.11 and build the app. It installs the signed Mac Source Ports engine in Applications if missing. Allow extra space for the engine and build tools.
2. If you have a copy, skip the download. Otherwise choose **y** and confirm the English download. Reserve 8 GiB for the game files. The separate **Download DOOM 3.command** also works for retries and verification. It uses [SteamRE DepotDownloader](https://github.com/SteamRE/DepotDownloader) with a pinned archive checksum. This third-party client signs in to Steam. Scan its QR code in Steam Mobile and approve only your own request with an account licensed for the game. Enlarge Terminal if the code wraps. The script does not request a password or enable remembered login. It downloads data and audio to `~/Library/Application Support/RBDOOM Launcher/Steam/DOOM 3 BFG Edition`. This does not register an installation in the Steam library.
3. For the standard game select **RBDoom3BFG.app** and the **Steam download** entry. Use **Search again** after a separate download. **Browse…** accepts the game folder or its **base** subfolder. Look for `_common.resources`, `_ordered.resources`, `_sound_pc.resources` and `maps/mars_city1.resources`. These checks identify candidates. They do not verify the entire game. External folders get separate save profiles under the launcher's application data directory. Moving a game folder changes its profile key.
4. Press **Play**. Steam features are optional and independent of the download.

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

Run `python -m unittest -v` here. On macOS, run each root script with `--check` to test packaging and the downloader version without starting a game download. Apple Silicon checks cover those steps and simulated directory selection. QR login, a full download, installation on a clean Mac and campaign startup from that download still need verification.

Test local play, connected play, missing dependencies, immediate launch, settings recovery, engine failure and a normal exit on each platform. Use isolated profiles. Check elapsed time after exit, game presence and overlay activation separately. Do not publish a signed release until platform distribution terms and third-party notices have been reviewed.
