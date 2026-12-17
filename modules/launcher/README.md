# RBDOOM Setup

Optional Qt 6 desktop launcher for an existing RBDOOM installation. It runs as a separate process and leaves the upstream engine build unchanged. The UI, preferences, process lifecycle and Steam session logic are shared across Windows, Linux and macOS.

## Mac setup

Quit any previous launcher. Double-click **Install RBDOOM.command** in the extracted repository. Terminal shows build output while uv prepares Python 3.11 and builds **RBDOOM Setup.app**. To rebuild, move the previous setup app out of the source folder first.

1. **Files** searches Steam libraries and local data folders. Select a detected copy or use **Browse…** to pick DOOM 3 BFG Edition or its **base** subfolder. Look for `_common.resources`, `_ordered.resources`, `_sound_pc.resources` and `maps/mars_city1.resources`. Setup checks these files without verifying every asset. Use **Get files from Steam** if you need a copy.
2. **Engine** defaults to **RBDOOM Fork** on Apple Silicon. Choose **Original RBDOOM** for the Mac Source Ports executable. Both use Mac Source Ports resources. If missing, click **Install engine…** and confirm the download. Allow about 3.2 GB for the disk image and installation. Setup remembers your selection. Each engine has separate saves. See the [engine build notes](../engine/README.md).
3. **Options** checks for Steam libraries locally. Steam features default to on for Steam copies and off for local copies. You can change this choice before finishing setup. The launcher checks your account and license when a Steam session starts. With **RBDOOM Fork** and **Use Steam features** enabled, [Steam achievements](../achievements/README.md) unlock automatically as you play.
4. **Finish** shows the selected files, engine, texture pack and Steam preference. On macOS, enter an app name without the .app extension. Renaming replaces the previous shortcut and keeps the same settings and saves. Choose a different name if another app already uses it. **Install to Applications** copies the launch app to Applications or your personal Applications folder and saves your settings. Keep the original engine and game data in place. External folders have separate save profiles. Moving a game folder changes its profile key.

Open the app in Applications (default **DOOM 3 BFG**) to play directly. The installed macOS launcher runs in the background. The bundled fork appears in the Dock with the selected name and game icon. Setup copies the selected Mac Source Ports icon locally for both Applications and the Dock, falling back to the bundled icon if unavailable. External engines retain their own Dock identity. Run **RBDOOM Setup.app** again to change settings. Missing files or a missing engine reopen setup.

### Optional HD textures

In **Options**, enable **Use HD textures**. H3llBaron's [D3HDP for DOOM 3 (2004)](https://www.nexusmods.com/doom3/mods/1672) targets a different game.

- Setup selects a detected local pack when you enable HD. Select **Change…** to switch packs. Use **Choose folder…** and select `mod_D3HDP_Lite` or its parent. Keep this folder in place.
- For a fresh install, download the full BFG Lite ZIP from [Nexus Mods](https://www.nexusmods.com/doom3/mods/1679?tab=files) or [ModDB](https://www.moddb.com/mods/d3hdp-bfg-lite/downloads/d3hdp-bfg-lite). Select **Import ZIP…**. Setup checks space and extracts visual assets under `HDPacks` in the launcher's application data. You can remove the ZIP after import.
- Finish setup as usual. The first launch generates a local image cache. HD profiles are separate per pack path, engine, game installation and language. Disable HD in Setup to return to your previous vanilla saves. Disabling HD keeps the imported files and saves. Remove unused imports manually only after switching away from them.

Setup mounts textures, materials, models, skins and environment maps. It skips scripts, settings, maps, shaders and saves from the selected pack. The separate legacy HD engine already supplies its own mod. No packs are bundled. The import uses Python's standard ZIP support. Local testing covered ZIP fixtures and an existing pack on Apple Silicon with the fork engine. Other platforms and a fresh full download remain unverified. HD requires permission to create directory symlinks.

### Getting files from Steam

Choose **Get files from Steam** to open the **Steam Download Guide**. Allow at least 8 GiB. Click **Open Steam Console** to reveal the hidden Console tab. Copy the game command, paste it into Steam and press Return. In step 3 select English, German, French, Italian, Spanish or Japanese. Repeat with the language command. A green check confirms each copy. Each downloaded language has its own save profile. Select installed languages under **Game files**. The launcher UI remains in English.
Wait for Steam to confirm both downloads before selecting **Use Steam files**. The counter checks for required files and pending transfers. It cannot verify the full installation. Keep the downloaded folders in place. Upstream reports incomplete downloads with this method.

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
- Run **Install RBDOOM.command** again if you removed **RBDOOM Setup.app**. From the command line, use `--settings`.
- If Steam is unavailable, turn off Steam features and play locally.

## Compatibility

| Target | Discovery and optional integration | Verification |
| --- | --- | --- |
| macOS | Finds the standard engine in Applications and the optional HD installation in Application Support. The HD preset retains the mod, audio config and zoom reticle. Uses Valve-signed libraries in the local Steam client and requests its overlay for the engine. | Apple Silicon, English Steam data, standard engine already installed, direct local launch. Missing-engine UI tested with simulated discovery. |
| Windows | Looks beside the launcher or on PATH. For Steam set RBDOOM_STEAM_API to the absolute path of a trusted compatible steam_api64.dll. | Requires native verification |
| Linux | Looks beside the launcher or on PATH. For Steam set RBDOOM_STEAM_API to the absolute path of a trusted compatible libsteam_api.so. | Requires native verification |

Sign in to an account licensed for DOOM 3 before enabling it. An incompatible interface or a missing library can prevent connection. Overlay availability depends on the platform and renderer. The original engine does not send achievement events. The launcher does not manage Steam Cloud or follow a replacement engine after the first child exits. It never requests credentials. See [integration requirements](STEAM.md).

## Verification

Run `python -m unittest -v` here with the dependencies installed. On macOS, run the installer with `--check` to test packaging without opening the app. Apple Silicon checks cover packaging, the language selector and copy feedback, split folder detection, process cancellation and directory selection. On Apple Silicon, both engine choices loaded Mars City with English Steam data. The installed fork also passed direct startup. Missing-engine selection was tested with simulated discovery. A full installation on a clean Mac remains unverified.

Test local play, connected play, missing dependencies, immediate launch, settings recovery, engine failure and a normal exit on each platform. Use isolated profiles. Check elapsed time after exit, game presence and overlay activation separately. Do not publish a signed release until platform distribution terms and third-party notices have been reviewed.
