# Weapon Depth of Field

Build with `-DRBDOOM_WEAPON_FOCUS=ON`. System → Weapon Depth of Field controls both single-player effects (`g_weaponFocus`, default 1).

- The first 10% of the projected weapon nearest the shoulder gets full blur (7 px radius at 1080p). A smooth curve drops to zero at 60% toward the sights. This is a screen-space estimate from the weapon silhouette, not a per-model bone measurement.
- Reloading immediately protects the weapon. Over 120 ms the background softens according to camera distance. The first 2 m stay clear and the blur reaches full strength at 10 m. Recovery takes 220 ms.
- The render pass uses the weapon silhouette to avoid sampling the background into the gun. The HUD is drawn separately.

For the Apple Silicon package, stage the matching shader tree and run `python3 modules/weapon-focus/compile_shaders.py` with glslangValidator and spirv-val on PATH. Repackage the engine and shaders together. Compare stationary shotgun frames before and during reload at near, medium and far distances. Also check alpha-tested weapons and scaled resolutions before release.
