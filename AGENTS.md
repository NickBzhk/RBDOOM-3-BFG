# Working on this RBDOOM-3-BFG fork

Keep the fork independently releasable and compatible with upstream. Use English for all new game and launcher text, errors, documentation, agent instructions, code comments, commits and release notes until another language is explicitly supported. Preserve existing upstream translations.

## Local instructions

Read this shared guide first. If `AGENTS.local.md` exists beside it, read that file before starting work and apply its checkout-specific instructions alongside this guide. If it is absent, continue with this guide alone. Keep local instructions out of commits, public issues, pull requests and release artifacts.

## Git workflow

- `origin` is NickBzhk/RBDOOM-3-BFG. `upstream` is RobertBeckebans/RBDOOM-3-BFG. Check the remotes, current branch, base commit and local changes before editing. Add the upstream fetch remote if missing. Preserve unrelated edits.
- Keep accepted fork changes on `master`. Use topic branches based on the current fork for new work. Never push directly to upstream.
- Fetch upstream/master and inspect divergence before merging into a dedicated sync branch. Verify the original build first, then enable the fork modules. Do not overwrite the fork's history to synchronize it.
- For upstream contributions, branch from upstream/master and cherry-pick only self-contained commits. Include the trigger, effect, tested platforms and limitations in the PR. Keep personal balance changes and local packaging separate. Reconcile merged upstream implementations on the next sync.

## Desktop platform policy

- Design for Windows, Linux and macOS. Choose languages, frameworks and libraries that support all three systems. Do not select Mac-only solutions for product features.
- Keep one shared implementation for the interface, settings, launch flow and feature logic. Limit platform adapters to unavoidable differences such as executable discovery, packaging and OS integration. Never require a platform-specific component to build or use the shared features on other systems.
- Document the build and test matrix for each module. Distinguish a portable implementation from a verified build on each OS. Record missing coverage explicitly.

## Module boundaries

- Put optional features in `modules/<name>/`. Document dependencies, build instructions, activation, verification and removal in each module. Separate UI, platform services and game logic. Prefer the engine's existing interfaces.
- Keep the default upstream build working without any fork modules, extra SDKs, accounts or network access. Each module must be independently optional. When a core change is necessary, isolate the smallest reusable extension point in a separate commit and explain why existing interfaces are insufficient.
- Isolate platform dependencies. Assess shared changes on Windows, Linux and macOS. Preserve native Apple Silicon support and the Vulkan/MoltenVK path. Report which configurations actually ran.
- Keep gameplay mods, custom balance, New Game+ and profiles separate from engine improvements. Document compatibility and migration before changing the save format.

## Steam and game data

- Build the launcher independently. Missing Steam, an unavailable license or an incompatible library must leave local play available. Explain failures and never collect passwords, authentication codes or tokens. Validate local assets independently from account entitlement.
- Connect only when requested and only for the game session. Verify presence, playtime, overlay and achievements separately. Use existing gameplay triggers. Automated tests must never award or reset real achievements.
- Keep retail assets, third-party HD packs, account data, personal logs, saves, credentials and proprietary service libraries out of Git. Verify redistribution rights and integration terms before release. Retain license and attribution notices.

## Verification and handoff

- Exercise enabled, disabled and missing-dependency paths. Use isolated profiles for runtime tests. Preserve the live game, settings and saves. Clean up temporary copies after verification.
- Benchmark equivalent scenarios on the same map. Separate first load from same-map reload. Distinguish source inspection, compilation and runtime evidence.
- Report the checkout, branch, changes, verification, remaining limitations and uncommitted files. Keep evidence free of private account details.
