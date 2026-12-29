# Battle Life log - 2026-12-29 14:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

**Work has started again.** The Brood, listed as unfinished in the 14:00 log, is now committed and in the game. This log comes only 5 minutes after the last one.

## Since the previous log (2026-12-29 14:00)
- **The Brood, a new big zombie (gp, `d3e4872`):**
  - Comes from wave 7 at the edge of the arena, not on waves 10, 20 or 30. One per wave up to wave 14, then two.
  - Attacks: a club smash, a stab that reaches through doors and the windows of 4 m walls, and a charge that throws the player aside.
  - 3000 health at wave 7, growing with later waves and with more players. Killing him pays every player $500, plus $25 more each wave.
  - Has his own pathfinding and his own attack sounds.
  - gp reports 10 new tests for him and the full test suite passing (360 of 360). The logger did not rerun the tests.

No milestone changes: he adds to zombie work already counted as done.

## Media
- `game/play_1.jpg` to `play_3.jpg`: Zombies, stage 1. The game was already running in Unity when the log started, so the logger only took screenshots.
  - `play_3.jpg` shows what looks like the Brood, on the left. He normally starts at wave 7, so he was probably spawned for a test.
  - The Unity console showed no errors.
- No gameplay clip: recording changes the game's speed and could disturb the running test.
- UI: no separate screens captured, for the same reason. The HUD is visible in the game shots.
- `blender/viewport.jpg`: the scene open in Blender (car wreck and street light), the same as in the 14:00 log. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.

Left out of this commit, still on the PC (only this log is committed, as in earlier logs):
- `ProjectSettings/EditorSettings.asset` (async shader compilation off), which may be a temporary test setting
- `log/2026-12-29_1100/`, from the log run that failed at 11:00
- older untracked media: `log/dual_pistol_ingame/` (some clips over 20 MB), `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

## Code stats (C# files / lines)

Since the previous log: 12 C# files changed, 1,080 lines added, 92 removed.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,609 |
| Scripts/Core | 18 | 1,617 |
| Scripts/Debug | 4 | 1,169 |
| Scripts/Editor | 9 | 2,136 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 11 | 1,297 |
| Scripts/Player | 6 | 625 |
| Scripts/UI | 16 | 3,571 |
| Scripts/Weapons | 9 | 1,872 |
| Scripts/Zombies | 9 | 2,704 |
| Tests | 43 | 5,068 |
| **Total** | **164** | **27,887** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): of QA's 12 problems, #1 to #5 and #9 have committed fixes, and #7 and #12 are partly fixed; QA has not rechecked them. The remaining major one is #6, the giant being too weak.
- `release` (2): no GitHub release yet.

In review: md's Runner zombie and the building set fixes are waiting for mt's check and are not in the game yet.

## Waiting on the owner
- **Main Battle Life session:** at 14:07 the Claude app marked it as waiting for your input (a question or an approval). The logger did not open it to see what it asks.

Carried over:
- **Backend timeouts:** saving worked in the 07:31 log (not tested since), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
