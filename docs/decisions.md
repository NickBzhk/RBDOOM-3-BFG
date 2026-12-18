# Decisions and tradeoffs

## Accepted — Keep fork features optional

Small upstream hooks delegate to [independent modules](../AGENTS.md#module-boundaries). This simplifies upstream merges and lets contributors test the original path. A module compiled out of the executable cannot be enabled by changing a setting. Verify both builds when changing a hook.

## Accepted — Share resources, select one executable

On Apple Silicon, Setup can select the original engine or the fork. The fork runs its own executable with matching shaders and reuses compatible Mac Source Ports libraries and resources. It reads retail data from the user's installation. This keeps updates small but requires a compatible resource provider. Verify the [runtime package](../modules/engine/README.md) and installed app after rebuilding. Existing shortcuts do not pick up a new checkout automatically.

## Proposed — Direct encounters without editing campaign maps

The [New Game+ plan](new-game-plus-director.md) preserves authored scripts and lets a portable module respond to player state. It avoids per-map authoring at the cost of skipping encounters when safe placement cannot be established. The next decision depends on observation-only tests across different maps.

## Recording a decision

Give the decision a status, explain the constraint, choice and cost, then link the relevant code or plan. State what evidence would justify revisiting it.
