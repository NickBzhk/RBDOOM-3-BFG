# Fork guide

Check the current branch, working tree and selected executable. Local builds, packaged runtimes and installed apps can be different revisions.

| Question | Start here |
| --- | --- |
| What changes for players compared with retail BFG? | [Fork feature register](features.md) |
| Which engine, shaders and data are in use? | [Setup](../modules/launcher/README.md) and [Apple Silicon runtime](../modules/engine/README.md) |
| Why is a map slow to load? | [Loading](engine-findings.md#loading) |
| Why did an achievement fail to unlock? | [Gameplay events](engine-findings.md#steam-achievements) |
| Why did we choose this architecture? | [Decisions and tradeoffs](decisions.md) |
| Which legacy HD features should move to the fork? | [Migration plan](hd-migration.md) |
| What is planned for New Game+? | [Encounter director proposal](new-game-plus-director.md) |

## Keeping context across sessions

Follow the [contributor guide](../AGENTS.md). Keep one source of truth for each result. Link to module tests. Update findings when later evidence changes their scope. Mark superseded decisions and link to replacements.

For unfinished work, leave a short handoff in the relevant plan or module. Record what ran, the revision, platform, flags and profile conditions, what remains uncertain and the next test. Keep machine-specific notes in the ignored local guide.
