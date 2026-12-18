# Campaign balance

Build with `-DRBDOOM_CAMPAIGN_BALANCE=ON` for the DOOM 3 single-player campaign. Disable the build option to restore upstream behavior. No HD pack, map edits or extra settings are required. Expansions and multiplayer keep their own rules.

## Pickups and reserves

Marine uses the midpoint rounded up. Paired amounts are small and large pickups.

| Item | Recruit | Marine | Veteran and Nightmare |
| --- | ---: | ---: | ---: |
| Pistol bullets | 24 / 48 | 18 / 42 | 12 / 36 |
| Shells | 12 / 24 | 8 / 16 | 4 / 8 |
| Machine gun rounds | 60 / 90 | 38 / 57 | 15 / 23 |
| Chain gun belt | 90 | 60 | 30 |
| Grenades | 8 | 7 | 5 |
| Rockets | 5 / 20 | 5 / 15 | 5 / 10 |
| Plasma cells | 50 / 75 | 38 / 63 | 25 / 50 |
| BFG cells | 6 | 5 | 4 |
| Shotgun pickup | 4 | 3 | 2 |
| Double barrel pickup | 8 | 6 | 4 |
| Machine gun pickup | 10 | 8 | 5 |
| Chain gun pickup | 30 | 23 | 15 |
| Armor vest / shard | 50 / 5 | 38 / 4 | 25 / 3 |
| Pistol reserve limit | 360 | 240 | 120 |
| Shared shell reserve limit | 320 | 214 | 107 |

The game reads skill at pickup time and when checking a reserve limit. The rule recognizes stock and HD item quantities. Other values and unlisted items pass through. Existing reserves above a cap remain usable. Pickups resume below the cap. Armor protection and maximum armor are unchanged.

## Pistol

All four difficulties use a 260 ms minimum shot interval. Fire and raise animations run at 1.5× and reload at 1.4×. Only the first-person animation and the pistol script's attack timer change.

## Verification

Compile and run `test.cpp` as a standalone C++17 program. In an isolated profile, compare inventory deltas from ordinary pickups at each skill. Account for ammo automatically moved into the magazine. Save with reserves above a cap and check that loading and touching a pickup preserve the surplus. Fire continuously, reload and compare timing across skills.

Apple Silicon test room checks covered all four pickup tiers, an over-cap save reload, and pistol timing. Check campaign transitions, expansion gameplay, Windows and Linux separately.
