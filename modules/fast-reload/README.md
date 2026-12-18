# Fast save reloads

Configure CMake with `-DRBDOOM_FAST_RELOAD=ON` to enable the module. It adds no dependencies. In a build with the module, `com_fastReload` defaults to `1`. Set it to `0` before loading a save to restore normal purging. Rebuild with the option off (the source default) to omit the policy and console variable.

The engine checks the active map before shutting it down. When restoring a single-player save on that map, it keeps loaded level images. It still resets references, loads missing assets and restores the world from the save. A new game, a different map or a multiplayer session uses the original purge path. Each reload retains only level images referenced during the preceding load. The usual rules still apply to generated and persistent images. Disable the feature when editing assets in place. Saves and profiles need no migration.

## Reproduce

Use an isolated profile with a copy of a quicksave from the selected map. Keep the engine, profile, graphics settings and on-disk image cache the same between runs. With Steam disabled, append these arguments to the normal game command.

```text
+set com_fastReload 1 +map game/mars_city1 +wait 120 +loadgame quick +wait 150 +loadgame quick +wait 150 +quit
```

- Verify two `Game Map Init SaveGame` entries. Compare the corresponding `msec to load` lines against a run with `com_fastReload 0`. Report the initial map load separately. These timers exclude time outside the map change.
- Check that only the enabled save restores report retained resources. The manifest's preload count includes already resident images.
- Repeat with a save from a different map. The first restore must purge old level assets. The second should reuse the new map's resources.
- Check the restored location and inventory, look for missing materials and compare memory after several reloads. Verify an ordinary map transition and a return to the main menu.

## Apple Silicon checks

Measured on an M1 Mac at 960×540 in windowed mode with Steam disabled and isolated copies of retail data and saves. Each row compares the same save within one process. The control reload ran last.

| Map | Reload enabled (seconds) | Reload disabled (seconds) |
| --- | --- | --- |
| Mars City, D3HDP Lite | 2.999, 2.382, 2.359, 2.447 | 35.972 |
| Hell Outpost, vanilla | 1.882 | 2.995 |

The HD run used the packaged executable. The initial map load took 41.787 seconds. The four reloads retained 4280, 4279, 4279 and 4279 level images. The final image stage loaded 15 on each reload and 4256 with reuse disabled. The vanilla run used the same build before packaging. Loading Hell Outpost from Mars City followed the normal purge path. A separate build without the module linked successfully.

These are engine timings for loading a save, not end-to-end measurements from the death screen. Initial loads, multiplayer, visual parity, long-session memory usage, Windows and Linux need separate testing.
