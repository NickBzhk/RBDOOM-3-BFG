# Held aim and Immersive HUD

The fork's Apple Silicon runtime enables both features for single-player DOOM 3. They work with retail data and do not require an HD pack, Steam or a modified HUD movie.

| Action | Default | Effect |
| --- | --- | --- |
| Aim | Hold MOUSE2 | Narrow the field of view over 200 ms and show the game's own reticle. Release to return. |
| Show HUD | H or MOUSE3 | Reveal the HUD for 1.25 seconds, then fade it out over 3 seconds of game time. Press again to restart the reveal. |

**Settings → Game Options → Immersive HUD** starts enabled. Disable it for the normal HUD. Aim remains available. The existing master switch `g_showHud` must be on for HUD rendering.

**Settings → Controls → Key Bindings** lists every assignment. Select an action and press a new key to add it. Repeat with an assigned key to remove that binding. The menu asks before reassigning an occupied key. Space remains jump. Old profiles with the original Space/MOUSE2 jump pair, free H and MOUSE3, and no Aim or Show HUD bindings receive the new defaults. Other customized layouts keep their bindings. A previously saved Immersive HUD preference prevents reapplying the migration.

## Control hints

A compact prompt appears at the right edge for six seconds of gameplay. **Show HUD** appears after the Mars City introduction. When [Slow Walk](../immersive-movement/README.md) is enabled, its prompt follows separately. **Hold to aim** appears on first acquiring the pistol in Mars City Underground, even with automatic weapon switching off. Hints read the first keyboard and mouse bindings from Controls, fall back to a controller assignment, and direct players to Controls if unbound.

The player view draws hints independently of HUD visibility. A hint waits for 350 ms of uninterrupted control. Cinematics, screen fades and menus suspend it. The world entity stores pending and shown flags in its existing save dictionary. A save made before a hint remains eligible. Loading a save made after the hint started will not replay it.

## Engine integration

Configure CMake with `-DRBDOOM_IMMERSIVE_HUD=ON` and rebuild the [engine package](../engine/README.md). Source builds default to OFF. No new libraries or shaders are needed. The retail default script runs first, then the module adds bindings before user settings. The menu uses the engine's binding and profile systems.

Aim uses the existing zoom input. It scales FOV by 88/95, mouse sensitivity by 0.85 and ordinary walk speed by 0.70. It leaves sprint speed unchanged. Seven weapon definitions have cosmetic offsets for the submitted model, flash and smoke. The HUD renders the combat or grabber cursor through its original SWF transforms when hidden. The reveal timer is transient and does not change the save format.

To remove the module, rebuild with the flag off. Profiles retain their saved bindings. Reassign MOUSE2 as needed and clear unused Show HUD bindings before switching to a build without the command.

## Verification

Compile and run `test.cpp` as a standalone C++17 program. Test fresh, existing and customized profiles separately. Compare both HUD states, repeated reveals, aiming and release, binding changes and a restart. Check the last Game Options row after scrolling. Keep Steam disconnected and use copied saves.

Apple Silicon checks covered SDL input in a test room, aim and release with the pistol, shotgun, machine gun, chaingun, plasma gun and launcher, both reveal inputs in Alpha Labs Sector 2, the settings toggle, scrolling to Muzzle Flashes and saved rebindings. The English menu showed physical letter names with a Russian keyboard layout. The packaged helper also restored a copied HD campaign profile and reloaded an isolated autosave with the HUD hidden. Both enabled and disabled builds linked. The double-barrel pose, firing effects, stereo rendering, Windows and Linux still need visual verification.

Apple Silicon hint checks used an isolated profile. Skipping the Mars City cinematic with Escape showed H and MOUSE3 after control returned. In Underground, `give weapon weapon_pistol` showed MOUSE2. The packaged helper displayed V after rebinding with `g_showHud 0`. A quicksave taken during the hint restored without a repeat. The ordinary armory pickup remains untested.
