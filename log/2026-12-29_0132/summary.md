# Battle Life log - 2026-12-29 01:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-29 01:05)
No game work was done. The only new commit is the previous log, and no code, script or asset files have changed.

**Still waiting to be committed, only on the PC (same as last time; files last edited 2026-12-26):**
- **Boss in co-op (gp):** changes in `NetBoss.cs`, `NetHealth.cs` and the EditMode test assembly file, plus a new test file, `NetBossTests.cs`.
- **Brood zombie (md):** changes to its build and motion scripts, plus new scripts for its clips, checks, hits, pictures and lower-detail versions.

This work has no backup on GitHub until it is committed.

## Unity check
- Zombies mode ran for about 30 seconds with nobody playing: stage 1, $500, 9 hostiles.
- Zombies reached the player and attacked: health is 64 of 100 in the last screenshot, with a zombie at the left edge of the view.
- The player's position shifted between shots 2 and 3 with no input. The cause was not checked; zombies pushing the player is one possibility.
- The arms and Dual M9 pistols are visible in all three screenshots.
- The Unity console had 0 errors and 1 warning ("Deleting invalid font reference").
- Not checked: the Colossus boss (it arrives at stage 10), the co-op boss changes and saving match results (the backend was in preview mode).

## Tests
The logger did not run any tests.

## Media
- `game/shot_1.jpg`, `shot_2.jpg`, `shot_3.jpg`: the match, in time order (the clip was recorded between shots 1 and 2).
- `game/clip_013316.mp4`: 10 s of the same match. Four still frames were checked, not the sound.
- `blender/viewport.jpg`: the scene open in Blender (a car, street lights and debris), in plain grey shading. The Blender MCP server timed out, so the project's own bridge script was used. The view was switched to solid shading for the picture and then switched back. That Blender file has unsaved changes; the logger did not save it.
- UI: only the HUD, in the game shots. The UI Toolkit screens (settings, pause, results, update popup, F3 overlay) were not captured.

Left out of this commit, still on the PC:
- the gp and md work above
- the untracked files in `log/dual_pistol_ingame/`, including videos over the 20 MB limit
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)
- the removal of `PerformanceTestRunInfo.json` and `PerformanceTestRunSettings.json` in `Assets/Resources/`

## Code stats (C# files / lines, including uncommitted work)
Same as in the previous log.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,582 |
| Scripts/Core | 16 | 1,536 |
| Scripts/Debug | 4 | 1,169 |
| Scripts/Editor | 9 | 1,968 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 10 | 998 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,567 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 7 | 1,801 |
| Tests | 37 | 4,464 |
| **Total** | **153** | **25,780** |

## Milestones still open (carried over)
- `lobby` (8): play between two separate PCs is untested.
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26. Earlier cases were between 18:02 on 2026-12-25 and 08:02 on 2026-12-26. When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
