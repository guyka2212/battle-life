# Battle Life log - 2026-12-23 23:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

A short log, a few minutes after the 23:01 one. The game now knows how the left hand should hold the remade assault rifle. The rifle itself is still not in the game.

## What changed since the previous log (2026-12-23 23:01)
- **md, commit `d51eda1` (23:07):** eight review images of the remade soldier were rendered again after the left-hand grip and rifle material fixes. The model files were already in the 23:01 log.
- **gp, commit `ae38291`, left-hand grip:** `CharacterAnimMath.cs` now uses md's measured hand rotation for the rifle's grip point, replacing a placeholder. It only affects remade guns, so nothing looks different in the game yet. The matching test was updated.
- **Same commit, materials:** one double-sided setting was put back on 15 zombie and first-person arm materials. The 23:01 log had included them with that setting changed.

## Tests
221 of 221 EditMode tests passed, run during this log at 23:09. One test (`GripRotation_AppliedOnlyWhereAuthored`) had failed at 23:08, after the grip change and before its test was updated.

## Unity
- Zombies mode ran in Play Mode for the capture. Nobody was playing: stage 1, 9 hostiles, 0 kills, full health.
- The first capture run broke when another session's test file edit made Unity reload its code during Play Mode. The clip was not recorded, and the console filled with "NullReferenceException" errors from the HUD and effects scripts. The second run had no errors or warnings.
- BattleForLife_Graybox was open with no unsaved changes before the run and was reopened afterwards.

## Media
- Game: `game/zombies_1.jpg` and `zombies_2.jpg` (first run, before the reload), `zombies_3.jpg` and `game/clip_230802.mp4` (second run, 10 seconds, with an audio track).
- UI: no separate screen captures this time. The HUD is visible in the game shots.
- Blender: three of md's renders from 23:04 to 23:06, converted to JPG: `soldier_holding_rifle_old_top_new_bottom.jpg`, `soldier_skins.jpg` and `rifle_slots_top_baked_bottom.jpg`. Blender was connected, but its open scene rendered empty again, so there is no viewport render.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.
- `Assets/_Recovery/`: a Unity backup, ignored by git on this PC.

The two performance-test info files in `Assets/Resources/` that the last log reported missing disappear when the EditMode tests run. They were restored from git after this log's run.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,034 |
| Scripts/Core | 15 | 1,521 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,540 |
| Scripts/Fx | 13 | 2,504 |
| Scripts/Lobby | 2 | 768 |
| Scripts/Network | 9 | 872 |
| Scripts/Player | 6 | 594 |
| Scripts/UI | 16 | 3,543 |
| Scripts/Weapons | 8 | 1,342 |
| Scripts/Zombies | 2 | 482 |
| Tests | 21 | 2,691 |
| **Total** | **128** | **20,882** |

3 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
- **New soldier and assault rifle** (carried over): the soldier is in the game, but the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Backend 504 error** (carried over, last seen at 20:02): cause still unknown. The Cloud Code logs for the `StartMatch` call around 19:02 and 20:02 may show it.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
