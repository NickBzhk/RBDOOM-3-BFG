# Legacy HD migration plan

**In progress.** Held aim and Immersive HUD are in [development builds](../modules/immersive-hud/README.md). Target the fork's single-player DOOM 3 campaign. The [feature register](features.md) tracks what actually ships. Installing an HD texture pack must never silently change controls, combat or saves.

## Evidence and scope

The original port discussion, installation notes, saved bindings, runtime settings, engine strings and surviving scripts describe a separate prototype. Bindings and symbols establish presence, not correct behavior. The historical patch folders for aiming, HUD and focus were missing from the inspected backup directory. Search for recoverable source before each port. Otherwise use the old executable as a behavioral reference and implement on the fork's current interfaces. See the module verification notes for subsequent runtime tests.

Keep the old app and profiles intact. Use our source build and optional modules with small upstream hooks. Enable held aim and Immersive HUD by default in the fork. Keep other proposed enhancements opt-in unless specified. Preserve the upstream build and existing custom bindings. Support vanilla assets without Steam or the HD pack. Ship only original or appropriately licensed code and shaders. Never copy retail definitions, HUD movies, maps, saves, third-party packs or patched executables into a module.

## 1. First playable slice — aim and HUD

### Approved defaults for the fork

| Action in Controls | Fresh profile and Reset to Defaults | Behavior |
| --- | --- | --- |
| Aim | `MOUSE2` | Hold to aim. Show the reticle even when the HUD is hidden. Release to restore the previous view. |
| Show HUD | `H` and `MOUSE3` | Either input temporarily reveals the HUD. Both are active at once. |

- [x] **Game Options → Immersive HUD** defaults to **On**. Hide the HUD during ordinary play. Show HUD reveals it for 1.25 seconds, then fades it over 3 seconds. Repeated taps restart the reveal. Off cancels the fade and restores normal HUD behavior without changing aim or deleting bindings. Persist the setting across restarts and save restores. Keep menus, subtitles and interactive screens usable. The legacy J toggle is outside this scope.
- [x] **Controls → Key Bindings.** Show both actions and all their current keyboard and mouse assignments. Let players independently replace or clear either Show HUD binding, rebind Aim and resolve conflicts through the normal menu. Update labels immediately and persist changes. Keep an explicitly unbound action unbound. Preserve custom profiles on upgrade. On fresh profiles move the redundant jump binding from MOUSE2 to Aim and keep Space for jump.
- [x] **Held aim** is enabled by default. Reference tuning is 95° to 88° over 200 ms, 0.85× sensitivity and 0.70× walking speed. Derive changes from the current settings. Leave sprint intact. Restore the latest HUD preference and movement after release, death, reload, menu entry and focus loss.
- [x] **Weapon alignment.** Tune visual offsets for the pistol, both shotguns, machine gun, chaingun, plasma gun and launcher. Keep stock poses elsewhere. Check muzzle flash, smoke, lights and near-wall clipping. Never move projectile origins or alter hits for a cosmetic pose.

### On-screen control hints

- [x] Show the current Show HUD bindings when control returns in Mars City and Aim on first pistol acquisition in Mars City Underground. Render independently of HUD opacity. See [timing and checks](../modules/immersive-hud/README.md#control-hints).
- [ ] Verify an ordinary armory pickup, uninterrupted intro, cleared bindings and overlapping HUD fades.

### Implementation and acceptance

The [input table](../neo/framework/UsercmdGen.cpp) already maps `_zoom` to a held input. The [bindings screen](../neo/d3xp/menus/MenuScreen_Shell_Bindings.cpp) combines keyboard and mouse labels but lacks rows for Aim and Show HUD. Reuse that path and add the persistent toggle to [Game Settings](../neo/d3xp/menus/MenuScreen_Shell_GameOptions.cpp).

- [ ] Capture reference behavior in an isolated test room and a campaign save. Record baseline FOV, sensitivity, speed, HUD state and existing bindings.
- [ ] Test fresh, customized and reset profiles. Rebind Aim, replace H while preserving MOUSE3, then clear MOUSE3 and verify the keyboard action still works after restart. Verify Space still jumps. Toggle Immersive HUD mid-fade and while aiming. Switch weapons mid-transition, restore a copied save and verify fast reload. Test with and without HD assets. Package and verify the installed build before marking it available.

## 2. Movement, audio and weapon handling

The fork includes [movement and weapon handling](../modules/immersive-movement/README.md) and [headphone audio](../modules/headphone-audio/README.md). The movement options and HRTF default to enabled. The wall response is independent of the slow walk pose. The timing control changes the lowering duration only. Player shadows, tempo and display shortcuts remain separate proposals.

| Legacy behavior | Port and acceptance check |
| --- | --- |
| Slow walk and bob | Separate walk toggle (legacy X, 95 vs 175) with scaled bob and slower footstep animation. Check cadence against movement, aim, crouch and unchanged sprint. |
| Crouch | Reproduce the quieter, less frequent footsteps, 60 speed and reduced camera and hand sway. Check material-specific sounds and avoid changing AI awareness by accident. |
| Low-ready pose | Lower the weapon gradually during slow movement and near obstacles. Aim, firing, reload and sprint take precedence. Test transitions alongside weapon alignment. |
| Audio and immersion presets | Offer headphone HRTF where supported, player shadows and the existing classic flashlight setting. Respect user audio configuration. Check fallback with no HRTF support. |
| Tempo and display shortcuts | Keep optional speed steps and window switching as remappable conveniences. Never force the old 0.96× clock, a specific display resolution or personal keys on a clean profile. Check menu and overlay behavior. |

## 3. Visual effects

- [ ] **[Weapon depth of field](../modules/weapon-focus/README.md).** One saved toggle controls both gradients. Verify the full-strength shoulder region and sharp sights in motion. On reload, sharpen the weapon immediately and shift blur to the scene over 120 ms. Restore over 220 ms. Check alpha-tested cutouts, particles, outlines, temporal history, chromatic aberration, HUD clarity and performance. Build matching shaders. Verify native resolution and scaled rendering.
- [ ] **World effects.** Separate options for longer-lived casings, impact particles, persistent decals and temporary light failures. Bound object counts and durations. Restore original light values and skip scripted lights. Compare frame time and memory in sustained combat and after a reload.
- [ ] **[Bodies](../modules/keep-bodies/README.md).** Test bounded persistence with exclusions for scripted deaths, resurrection targets and bosses. Preserve short-lived enemy cleanup and unblock closing doors safely. Check traversability and save size. Avoid blanket edits to map entity files.

## 4. Campaign balance

[Campaign balance](../modules/campaign-balance/README.md) uses skill-based supplies and a single pistol timing profile. Checked pickups on all four skills, a save reload above the cap and pistol timing in the test room. Verify inventory across a campaign transition and an older campaign save. Keep authored challenges and one-off save edits separate.

## 5. New Game+ redesign

Follow the [director plan](new-game-plus-director.md). Start in observation mode. Evaluate the prototype's navigation checks, off-screen placement, audio warnings, variation, patrols and recovery periods as reusable ideas. Replace timer-driven pursuit with pressure-based decisions. Defer bespoke encounters, terminals, environmental incidents and companion behavior until a general rule is justified. Preserve authored campaign events. Do not port map overrides, hardcoded placements, automatic save imports or a second-engine handoff. Use an isolated profile and test deterministic save restoration before exposing the mode.

## Independent fixes and deferred experiments

- **Door synchronization.** Reproduce split door halves on a copied save. Test locked, scripted and interlocked doors as negative controls. Keep separate from corpse handling.
- **Security camera feeds.** Ported to the fork and submitted as [upstream PR #1111](https://github.com/RobertBeckebans/RBDOOM-3-BFG/pull/1111). See [verification notes](engine-findings.md#security-camera-feeds).
- **Mip generation.** The old multi-view crash involved exhausting 16 constant-buffer versions. The [current pass](../neo/renderer/Passes/MipMapGenPass.h) uses 32. Measure peak use in a multi-view scene before considering the legacy increase to 128. Submit reproducible general fixes independently.
- **MetalFX.** Park the spatial upscaling experiment. Motion artifacts and a platform-specific implementation make it unsuitable as a shared requirement. Revisit only with a portable fallback and repeatable visual comparisons.

## Delivery gates

For each slice, compare disabled and enabled builds on clean vanilla data, then with HD visuals. Use isolated saves and no live achievement writes. Verify a campaign map, same-map restore, map change, settings persistence and resource usage on Apple Silicon. Record Windows and Linux coverage separately. Check the packaged runtime and shaders, update the [register](features.md) and link test evidence in [engine findings](engine-findings.md). A development build alone does not imply availability on master.

**Next check:** exercise the double-barrel pose, inspect muzzle effects near walls and test interrupted aim. Keep the control legend independent of HUD visibility.
