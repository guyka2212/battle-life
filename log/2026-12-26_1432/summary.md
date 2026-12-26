# Battle Life log - 2026-12-26 14:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged: no open milestone was finished)

## Since the previous log (14:07)
- **Brood zombie (md, `28d6bc2`):** the final look, skeleton and 4096 textures are committed, with review sheets and a walk video. According to md, the new stance no longer has body parts passing through each other. It is not in the game yet.
- **New building kit review (mt, `171ded3`):** mt asks for two fixes:
  1. The invisible collision of the stair rails reaches 54 cm past the rail, so an 8 x 8 m building has no way up.
  2. Loose bolts hang in the air in the broken wall.

  mt also notes that four sample buildings all have the same colours and the same "07", and that the leaves look faceted. The corner between storeys is clean. The new buildings are not in the match yet.

- **Tank zombie (md, `5a138d6`):** script fixes for the strap, nozzle and holes, lower-detail versions, and idle, attack, hit and death clips that keep the hands out of the clothes. md marks this as in progress.

**Still in progress, not committed:**
- **Boss in co-op (gp):** a boss animation and its start time now reach other players together, and health updates are applied only after the whole network message has arrived. This is meant to stop wrong animation timing and wrong health values on the other players' screens. 4 new tests cover the animation part.
- **Brood animation (md):** scripts for his clips and a checker for them.

## Unity check
- Zombies mode ran for about half a minute with nobody playing. It opened at stage 1 with $500 and 9 hostiles.
- The zombies reached the idle player, whose health was down to 40 in the last screenshot. The run was stopped before the match ended, so saving results to the backend was not checked.
- No errors, warnings or backend timeouts were found in the Editor log for this run.
- The Colossus boss did not appear (he arrives at stage 10), so gp's boss fixes are still unchecked by the logger.

## Tests
The logger did not run any tests. The latest Unity result file (14:32) shows gp's 4 new `NetBossTests` passed. It covers only those 4, not the full suite, and a real two-player check of the boss is not recorded.

## Media
- `game/shot_1.jpg`, `shot_2.jpg`, `shot_3.jpg`: the match, from the start to health 40.
- `game/clip_143344.mp4`: 10 s of the same match. The logger checked four still frames, not the sound.
- `blender/brood_final_views_by_md.jpg` and `blender/building_kit_review_by_mt.jpg`: copies of md's and mt's own pictures, not captures by the logger.
- UI: only the HUD, in the game shots. The other screens were not captured.
- Blender: connected, but the viewport shows nothing, so no live render was saved.

Left out of this commit, still on the PC:
- gp's boss network changes and tests, and md's unfinished Brood scripts (their own commits will bring them)
- the untracked files in `log/dual_pistol_ingame/`, including videos over the 20 MB limit
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)
- the removal of `PerformanceTestRunInfo.json` and `PerformanceTestRunSettings.json` in `Assets/Resources/`. They disappeared around the time of the 14:32 test run; the logger did not remove them.

## Code stats (C# files / lines, including uncommitted work)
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
- **Backend timeouts:** please check the Cloud Code logs for `StartMatch` around 14:03 today. Earlier cases were between 18:02 on 2026-12-25 and 08:02 on 2026-12-26. When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender:** to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
