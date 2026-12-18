# Fork feature register

Compare with retail DOOM 3 BFG Edition on a clean profile. Track what this fork adds or restores on macOS. Upstream RBDOOM provides the modern renderer. Mac Source Ports provides compatible libraries and resources. The HD artwork belongs to its creators.

## Playing with the fork

Choose **RBDOOM Fork** in Setup. The gameplay improvements work with the original game files. HD textures are optional.

- Hold **Mouse 2** to aim. Press **H** or **Mouse 3** to check your HUD, or **X** to slow down.
- Open **Game Options** to adjust movement, weapon handling and the HUD. **Keep Bodies** is off by default.
- Open **System** to adjust headphone spatial audio and weapon depth of field. Both are on by default.
- Choose your campaign difficulty to set supply levels. Marine falls between the original Recruit supplies and the leaner Veteran and Nightmare settings.

## Availability

**Master** means present in the fork's default branch, not a published release. **Preview** means implemented in a development build only. The reference builds below target Apple Silicon.

| Feature | Difference from retail play | How to use or verify | Status |
| --- | --- | --- | --- |
| Guided installation | Setup discovers existing data, accepts a folder or guides Steam Console downloads in six game languages. | [Setup](../modules/launcher/README.md) → Get files from Steam | Master |
| Engine selection | Use our native Apple Silicon package or switch to Original RBDOOM while sharing local resources. | [Select the engine](../modules/engine/README.md) in Setup. | Master |
| Direct Mac launch | Install a named app with a Dock icon. Later launches skip Setup. | Open the installed app in Applications. Rerun [Setup](../modules/launcher/README.md) to change settings. | Master |
| Optional HD visuals | Mount D3HDP BFG Lite visuals with separate profiles. No pack is bundled. | [Choose a folder or import a ZIP](../modules/launcher/README.md). | Master |
| Steam session | Restore retail playtime, presence and overlay through the Mac launch path for either engine. | Enable [Steam features](../modules/launcher/README.md) with a licensed account. Check each function separately. | Master |
| Steam achievements | Forward earned gameplay awards to Steam from the fork. Retail already has achievements. | Select the fork and enable Steam. See [eligibility](../modules/achievements/README.md). | Master |
| Faster save reloads | Reuse resident images when restoring a single-player save on the current map. | [Compare reloads](../modules/fast-reload/README.md) with com_fastReload on and off. | Master |
| Held aim | Narrow the view, adjust weapon alignment and show the original reticle with the rest of the HUD hidden. | Hold MOUSE2. Rebind [Aim](../modules/immersive-hud/README.md) in Key Bindings. | Master |
| Immersive HUD | Hide the HUD by default and briefly reveal it on demand. | Press H or MOUSE3. Toggle [Immersive HUD](../modules/immersive-hud/README.md) in Game Options. | Master |
| Control hints | A small right-edge prompt shows the current bindings even with the HUD hidden. | Start Mars City and regain control, then collect the first pistol in Mars City Underground. | Master |
| Slow Walk | Toggle a slower pace with matching animation and bob. | Press X or rebind [Slow Walk](../modules/immersive-movement/README.md). | Master |
| Quiet Crouch | Quieter surface footsteps and steadier movement. | Crouch and walk. Compare Quiet Crouch in Game Options. | Master |
| Relaxed weapon pose | Lower a firearm in slow walk mode after a two-second pause. | Set Relax Weapon Pose while walking and Weapon Lowering Time (1–10 s) in Game Options. | Master |
| Wall clearance | Pull firearms back near obstacles regardless of the walk setting. | Approach a closed door with a shotgun. | Master |
| Headphone Spatial Audio | Request HRTF on supported devices by default. | Toggle [Headphone Spatial Audio](../modules/headphone-audio/README.md) in System. | Master |
| Security camera feeds | Restore the live views on security terminals that showed a black screen in upstream RBDOOM. | In CPU Complex, switch between Lab A Meeting Room and SecMon Entrance. | Master |
| Weapon Depth of Field | The first 10% near the shoulder gets full blur, fading toward the muzzle. Reloads bring the weapon into focus and soften distant scenery. | [System](../modules/weapon-focus/README.md), enabled by default. Compare walls at 2 and 10 m. | Master |
| Keep Bodies | Retain ordinary enemy bodies for up to an hour. Closing doors burn obstructing bodies. | [Game Options](../modules/keep-bodies/README.md), disabled by default. Enable before killing an enemy. | Master |
| Difficulty-based supplies | Recruit keeps retail pickups and reserves. Marine sits midway between retail and the HD values used on Veteran and Nightmare. | Compare [pickup amounts](../modules/campaign-balance/README.md) in the main campaign. | Master |
| Pistol timing | Faster fire, draw and reload on all four campaign difficulties. | Hold fire and reload the [pistol](../modules/campaign-balance/README.md#pistol). | Master |
| Faster texture generation | Reduce progress-check overhead when creating missing textures. | [Compare empty-cache runs](../modules/texture-progress/README.md) and generated image bytes. | Master |
| Faster file lookup | Reduce filesystem work when locating loose assets on POSIX systems. | [Compare cached launches](../modules/fast-lookup/README.md) with fs_fastLookup on and off. | Master |

## Outside the fork build

See the [HD migration plan](hd-migration.md) for the inventory, implementation order and acceptance checks.

The scripted New Game+ mode remains in the legacy HD prototype. Selecting HD textures does not install that mode. The [encounter director](new-game-plus-director.md) is a proposal.

## Maintenance

Update one row per player-visible capability when it lands, changes or is removed. Include the baseline difference, activation or verification path and availability. Check the default branch and packaged runtime before promoting a preview. Keep proposals in plans and measurements in [engine findings](engine-findings.md).
