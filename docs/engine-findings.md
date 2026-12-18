# Engine findings

## Loading

Identify the slow phase first. These historical M1 measurements used Mars City with D3HDP Lite, 960×540 windowed and Steam disabled. Each row describes a different experiment. Do not add the timings or treat them as launch-to-play times.

| Scenario | What mattered | Recorded comparison and reproduction |
| --- | --- | --- |
| Empty image cache | The scalar DXT encoder reported progress every 16 pixels. Batching clock checks preserved all 1,687 generated files byte for byte. | [Initial map timer, 125.569 → 27.375 s](../modules/texture-progress/README.md). The earlier preload stage fell from 26.3 to 5.4 s. |
| New process, existing disk cache | A missing file could trigger metadata checks on every sibling. Matching names first reduces that work on POSIX. | [Map timer, 38.442 → 11.034 s](../modules/fast-lookup/README.md). Keep the disk cache identical. |
| Restore a save on the same map | The engine can restore the world while retaining recently referenced images in memory. A different map follows normal purging. | [Reload, 35.972 → 2.359–2.999 s](../modules/fast-reload/README.md). Disable reuse when editing assets in place. |

The first two comparisons had one run per configuration. Repeat before generalizing. Compare image counts, warnings and a copied save alongside timings. Next check for reloads: measure peak memory and retained image counts across repeated restores and a map transition.

Code entry points include [loading progress](../neo/framework/Common_load.cpp) and [file lookup](../neo/framework/FileSystem.cpp). Build defaults and packaged flags differ. Check the [runtime recipe](../modules/engine/README.md).

## Steam achievements

The generic unlock path also receives debug commands. The fork hooks gameplay completion in [Achievements.cpp](../neo/d3xp/Achievements.cpp). The launcher handles Steam delivery. A visible overlay alone does not prove an event reached Steam. Check the [eligibility rules and verification steps](../modules/achievements/README.md) before diagnosing a missed award. Keep automated tests offline.

## Controls and HUD

A fresh profile may execute default.cfg twice. Expansion initialization can undo startup bindings, and loading a saved profile restores even its empty key slots. Apply new defaults after the retail script, then check an old profile separately. See [binding migration](../modules/immersive-hud/bindings.h).

The Game Options movie has eight visible rows. Use the scrolling system options list and select by data source field so inserting a control does not redirect a neighboring setting. On macOS with a Russian layout the English SWF displayed asterisks for letters. The fork falls back to physical key names. Verify the [menu and bindings](../modules/immersive-hud/README.md) after restarting the game.

## Crouch speed can stall below the configured cap

In the Apple Silicon test room, a crouch cap of 60 produced about 10 units/s. The minimum ground friction (100 × 6) cancelled the full acceleration (60 × 10). Limiting the friction floor to the active speed cap for Quiet Crouch restored approximately 60 units/s. With s_showStartSound enabled, consecutive steps were 800 ms apart at steady speed. Test with sustained input on level ground. A cvar readout alone cannot verify actual movement.

## Adding a finding

Use the symptom as a heading. State the observed behavior, evidence type, conditions, relevant code, reproduction steps and remaining uncertainty. Label hypotheses explicitly. Link to the owning module for detailed results.
