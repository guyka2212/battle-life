# Battle Life log - 2026-12-29 07:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-29 06:31)
No game work was done in these 29 minutes. The only new commit is the previous log, and no game code or tool files were edited.

**Still waiting to be committed, only on the PC (files last edited 2026-12-26):**
- **Boss in co-op (gp):** changes in `NetBoss.cs`, `NetHealth.cs` and the EditMode test assembly file, plus a new test file, `NetBossTests.cs`.
- **Brood zombie (md):** changes to its build and motion scripts, plus new scripts for its clips, checks, hits, pictures and lower-detail versions.

This work has no backup on GitHub until it is committed.

## Unity check
- Zombies mode ran for about 30 seconds with no input from the logger: stage 1, $500, 9 hostiles, 0 kills.
- The zombies reached the player and attacked. Health was 100 in shot 2 and 4 in shot 3, a few seconds later. That fits 8 hits of 12 damage, the default zombie damage in `ZombieAI.cs`.
- The low-health effect (red edges, grey picture) showed. The player had also moved from the starting spot by shot 3, with no input from the logger; the cause was not checked.
- The arms and pistols were there in all three shots and in the clip frames checked.
- The Unity console had 0 errors and 1 warning ("Deleting invalid font reference").
- The run was stopped before the player died. Not checked: player death, the Colossus boss, the co-op boss changes and saving match results.

## Tests
The logger did not run any tests.

## Media
- `game/shot_1.jpg`, `shot_2.jpg`, `shot_3.jpg`: the match, in time order (the clip was recorded between shots 1 and 2).
- `game/clip_070105.mp4`: 10 s of the same match. Four still frames were checked, not the sound.
- `blender/viewport.jpg`: the scene open in Blender, in plain grey shading: a wrecked car, street lights and rubble. The Blender MCP server timed out, so the view was drawn offscreen through the project's own bridge script. Shading was switched to solid for the picture, then back to rendered. That Blender scene has unsaved changes.
- UI: only the HUD, in the game shots. The UI Toolkit screens (settings, pause, results, update popup, F3 overlay) were not captured.

Left out of this commit, still on the PC (as in earlier logs, only this log is committed, not everything):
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
