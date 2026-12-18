# New Game+ encounter director

**Status** — Design proposal. The existing HD prototype remains separate and playable.

See the [HD migration plan](hd-migration.md) for the legacy mechanics under consideration.

## Goal

Make repeat playthroughs feel different while preserving the campaign's authored encounters, objectives and scripts. An optional director should choose when to intervene based on how the player is doing. It must work without hand-authored rules for individual maps.

## Decision loop

1. **Observe** health, usable ammunition for equipped weapons, recent damage, combat, movement and revisits to familiar areas. Track recent history locally. Slow exploration alone is weak evidence that the player wants more action.
2. **Estimate pressure** from several signals. Allow recovery after intense combat or when resources are low. Distinguish exploring a new space from backtracking through a cleared one.
3. **Check safety** before considering an event. Defer during cinematics, scripted sequences, active fights and transitions. Skip when safety is uncertain. A cooldown limits frequency. Its expiry never triggers an encounter.
4. **Choose** from eligible events and the option to do nothing. Vary choices across runs, penalize repetition and limit concurrent threats. Keep the first version to one optional encounter type.
5. **Validate and observe the outcome.** Reuse the pursuit prototype's placement checks where practical. Require clearance, a position outside the player's view and a traversable route to the player. Recheck before spawning. Skip if navigation, assets or suitable positions are missing. Never queue missed events for later.

## Implementation milestones

- [ ] Add an optional portable module with minimal engine hooks. Start in observation mode. Log decisions and reasons locally without changing gameplay.
- [ ] Compare quiet exploration, backtracking and post-combat recovery. Tune the policy before enabling encounters. Test with repeatable inputs and a fixed seed.
- [ ] Enable one encounter type in an isolated New Game+ profile. Persist the random state, recent events and cooldown across saves so reloading cannot duplicate an event.
- [ ] Test across multiple campaign maps and a custom map without map-specific edits. Expand event variety only after the baseline is reliable.

## Acceptance criteria

- Identical elapsed time can lead to different decisions depending on player state. A quiet player can finish exploring without an interruption.
- Story progression remains intact. Missing navigation or an unsafe placement produces no encounter. Turning the module off preserves normal play.
- Use only locally installed content. Ship original logic and configuration without retail maps, mod assets or personal saves.
- Verify vanilla and HD separately on Apple Silicon with isolated profiles. Keep Windows and Linux supported by design and record their test status separately.
