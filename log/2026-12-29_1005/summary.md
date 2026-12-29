# Battle Life log - 2026-12-29 10:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-29 10:00)
gp committed fixes for two more of QA's 12 problems. The live results are gp's own, from the commit messages; the logger did not repeat them.
- **QA #7, spots where the giant never attacks (`4e4a42d`), partly fixed:** he now walks up beside the open ramp platform and hits you from there (gp's live test: 5 hits in 75 s, 0 before). If he stays near a player indoors for 6 s without attacking, he gives that spot up. **Still open:** inside the building at (-16, 16) he cannot reach you, because crates and the platform block the only alley to that window.
- **QA #9, the winning kill (`0beff42`):** the Battle for Life end screen and the saved match result now include the kill that ends the match. The 2 new tests passed at 10:09. The commit does not mention a check in a live match.

## Being worked on (not committed, not in this log's commit)
- **Runner zombie:** md is writing its idle, attack, hit and death animations, simpler models for longer distances, and fixes for hands and shorts cutting through the clothes.

## Seen in this log's clip
- **The giant's entrance (QA #5):** in this one run he climbed over the far wall in view, straight ahead, then dropped down behind the ramp platform. From the start position the platform hid his landing. Worth a look by gp.
- Zombies at stage 10, "The Colossus". The player stands still, so there is no fighting in the clip.

## Problem caused by this log run
The logger entered Play Mode when the Editor looked free, but gp was still working. Two of gp's test runs failed at 10:08 because the game was playing, and about 2,000 console errors appeared after gp's new code reloaded mid-game. These errors do not point to a game bug: they stopped when the game restarted. gp's tests passed at 10:09. One screenshot with menus drawn over each other came from the same reload and was deleted.

## Media
- `game/clip_100844.mp4`: 10 s, the giant's entrance. Recorded on the second try.
- `game/shot_1.jpg`, `game/shot_2.jpg`: start of the match. `ui/hud_zombies_stage10.jpg` is a copy of the second.
- `blender/viewport.jpg`: the scene open in Blender (car wreck, street light, rubble), the same as last time and not md's current work. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.
- UI: only the HUD. Other screens were not captured.

Left out of this commit, still on the PC (only this log is committed, as in earlier logs):
- md's unfinished work above, and a small edit to md's overlap check script
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be temporary)
- older untracked media: `log/dual_pistol_ingame/` (some clips over 20 MB), `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

The four `Assets/Resources/PerformanceTestRun*` files that showed as deleted in the last log are back.

## Code stats (C# files / lines)

Since the previous log: 1 more file, 52 more lines.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,582 |
| Scripts/Core | 18 | 1,606 |
| Scripts/Debug | 4 | 1,169 |
| Scripts/Editor | 9 | 1,968 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 11 | 1,248 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,571 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 8 | 2,058 |
| Tests | 41 | 4,746 |
| **Total** | **161** | **26,643** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): of QA's 12 problems, #1 to #5 and #9 have committed fixes and #7 is partly fixed; QA has not rechecked them. The remaining major one is #6, the giant being too weak.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** saving worked in the 07:31 log (not tested since), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
