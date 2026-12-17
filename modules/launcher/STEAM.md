# Steam integration requirements

## Account and data

Use the active desktop Steam account only when the player opts in. Verify the DOOM 3 entitlement (App ID 208200) separately from the engine's ability to read game files. Do not require a Steam library shortcut, collect credentials or start a session while the user is configuring the launcher. On failure, explain how to play locally. Never assume that owning another store's edition implies a Steam license.

Upstream documents GOG BFG data. The combination of GOG data and Steam entitlement is unverified. BFA also supports a 2019 edition. Check Epic data compatibility independently before advertising it.

## Acceptance criteria

1. Start the installed game directly, confirm the expected game in Steam, then confirm the session ends with the game. Check playtime before and after exit. Do not infer time tracking from presence.
2. Test overlay activation and dismissal in the target renderer. Loading the library alone does not establish that the overlay is visible. Do not make overlay support a condition of local play.
3. Keep achievements in a separate optional engine integration. Reuse gameplay triggers and counters, check the mapping against Steam achievement names, isolate debug commands and verify persistence after a real event. Never unlock from launcher startup or an old profile alone.
4. Check offline behavior, user changes, missing dependencies, engine startup failure and the transition to a second process. Do not double-count sessions or send events to a different account.

## Evidence and limits

Apple Silicon tests with isolated profiles established direct client recognition and a playtime increase in a launcher prototype. A separate in-process experiment initialized Steamworks before graphics startup and loaded the local renderer, then confirmed overlay activation visually. These are separate results. The Qt launcher test established client tracking, loading the renderer in the child process, local startup, preference persistence and settings recovery. The fork now forwards gameplay events to the [Steam achievement adapter](../achievements/README.md). On Apple Silicon, activating the RAGE brick in Hell Outpost triggered the Steam unlock for `ach_16`. Steam confirmed the save and a new session reported the achievement as unlocked. Multi-process handoff remains unverified.

On macOS the launcher passes SteamGameId and SteamOverlayGameId to the game process alongside SteamAppId when Steam features are enabled. Test Shift+Tab after startup and again after a resolution change. On one Apple Silicon display the full overlay opened in exclusive mode at 1440×900 and 2560×1600. At 1280×800 the full overlay failed even with both IDs set. If only Friends appears, try the desktop or native resolution, or switch to Borderless. Keep the player's display mode and resolution unchanged on launch.

References: [Valve API initialization](https://partner.steamgames.com/doc/sdk/api), [overlay](https://partner.steamgames.com/doc/features/overlay), [achievements](https://partner.steamgames.com/doc/features/achievements), [open source distribution](https://partner.steamgames.com/doc/sdk/uploading/distributing_opensource), [BFA implementation](https://github.com/MadDeCoDeR/Classic-RBDOOM-3-BFG).
