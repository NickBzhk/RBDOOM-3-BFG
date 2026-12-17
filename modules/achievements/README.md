# Gameplay achievements

Enable `-DRBDOOM_GAMEPLAY_EVENTS=ON` when configuring the fork with CMake. It defaults to off. Rebuild the engine and [package the arm64 runtime](../engine/README.md). In Setup select **RBDOOM Fork** and **Use Steam features**. Switch off Steam features or select the original engine to disable forwarding.

The platform unlock function also handles debug commands, so the hook runs at the two gameplay completion sites in `neo/d3xp/Achievements.cpp`. The engine retains its counters and save format. Single-player uses the master user even when a lobby user is missing. Developer maps, demo mode and active god mode or noclip do not publish DOOM 3 events. Debug unlock and reset commands are disabled during forwarding. Only run trusted mods. Map triggers are part of the game and this interface is not an anti-cheat system.

The launcher creates a private 66-byte file for each game session. The engine marks a byte at the completed ID. Steam's DOOM 3 schema maps IDs 1 through 65 to `ach_1` through `ach_65`. ID 0 is a console trophy. The launcher checks the account, app and license, reads the current unlock state and submits only new awards. It waits for [UserStatsStored_t](https://partner.steamgames.com/doc/api/ISteamUserStats#UserStatsStored_t) and rechecks the affected keys. Transient errors retry in the current session. Losing authorization stops forwarding. No pending awards are carried into another session or account.

## Verification

Run `python -m unittest` in `modules/launcher` with its dependencies. Tests use fake Steam interfaces. Never connect synthetic events to a live account. For an engine smoke test, use a separate profile with a local test map, an empty 66-byte file in `RBDOOM_GAMEPLAY_EVENTS` and no Steam session. Activate a target with ID 14 once, ID 13 fifty times and ID 9 nineteen times. Only offsets 13 and 14 should be set. Repeat with devmap and a new file. It should remain empty.

Verified on Apple Silicon with the packaged fork engine and a live Steam account. After teleporting to the secret wall in Hell Outpost (The Lost Mission), the player activated the RAGE logo. Steam unlocked **RAGE** (`ach_16`) automatically and retained it after reconnecting. Other achievements, classic campaigns, multiplayer, Windows and Linux still need live verification. No proprietary Steam libraries are bundled.
