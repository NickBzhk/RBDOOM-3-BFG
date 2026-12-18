# Single-player movement

Enable `-DRBDOOM_IMMERSIVE_MOVEMENT=ON` in the [fork build](../engine/README.md). It works with retail assets. The following Game Options default to enabled.

- **Slow Walk** makes X toggle between the player's normal speed and a cap of 95. Change the key in Controls → Key Bindings. Existing custom X bindings are preserved. The walking animation runs at 65% speed and vertical bob scales to 70%. Sprint temporarily overrides slow walk. With [control hints](../immersive-hud/README.md), Mars City introduces X after Show HUD.
- **Quiet Crouch** caps speed at 60, reduces camera and weapon bob to 15% and plays a surface step every 48 units at 10 dB below the shader volume. The friction adjustment only applies during single-player crouch.
- **Relax Weapon Pose while walking** lowers supported firearms in slow walk mode after two seconds. **Weapon Lowering Time** adjusts the transition from 1 to 10 seconds (default 5). Aim, firing, reloading and sprint interrupt the pose.

Wall clearance works independently of these settings. A forward trace uses a shorter distance for pistols. Only the first-person model, muzzle flash and smoke receive the pose transform. The feature adds no map data or save fields. Loading a save starts in normal walk mode.

## Verification

Compile and run test.cpp with C++17. On Apple Silicon, check X against the normal cadence, crouch while holding forward and compare sound timestamps. Use a fresh or isolated profile. With the pose disabled, approach a wall and confirm the weapon still pulls back. Change the lowering time and restart. Verify that the hint reads the current binding. Also test multiplayer exclusion, bindings on custom profiles and the long weapons at doors before release.

Rebuild with the option off to remove the module. Rebind X if the old profile retains the slowWalk command.
