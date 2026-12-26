# Battle Life log - 2026-12-26 10:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (09:32)

**Tank zombie: new look committed (md, `be5d0f5`, `60edfda`).** The Tank is now a giant zombie firefighter with about 28k triangles (md's figure).
- Three looks: base (tan suit, red helmet), irradiated (pale suit, green glow) and rotten (dark mossy suit, blue helmet).
- It has one animation so far, a walk at 1.6 m/s. It is a draft and is not in the game yet.
- Look: [three looks](../blender/remake/zombies/tank_variants_base_irradiated_rotten.png), [old and new](../blender/remake/zombies/tank_old_top_new_bottom.png), [walk video](../blender/remake/zombies/tank_walk_1_6mps.mp4)

**Colossus: md changed the animations that failed the 09:27 check (`a4d27cf`).**
- Walk, both turns and the hind legs in Entrance were smoothed, to remove the elbow jump and the knee flip. A joint speed test was added.
- mt has not committed a recheck yet, so the faults are not confirmed as fixed.
- Sheets: [walk and turns](../blender/remake/zombies/monsters/colossus_fix_walk_turns.jpg), [entrance](../blender/remake/zombies/monsters/colossus_fix_entrance.jpg)

**Colossus, simpler versions for distance (mt, `360cb59`).** A [comparison sheet](../blender/remake/review/colossus_lods_check.jpg) at 18 m and 40 m was added. It has no written verdict. To the logger, the versions look nearly the same at those distances.

**Brood (md, `aa49d78`).** The build scripts for this new zombie are committed as work in progress. No pictures or model yet.

**In progress, not committed:** new scripts for rebuilding the building pieces, last saved at 10:00. The logger did not run them.

**Unity:** no game code (C#) was committed.
- **Guns missing at the start again:** the first screenshot has no arms and no Dual M9. They are visible from the first sampled frame of the clip. The same thing happened at 09:01, but not at 09:05 or 09:32.
- Zombies reached the player in this match, and health was down to 64 in the last screenshot.
- No console errors, only the usual "Deleting invalid font reference" warning.

**Backend:** no 504 error during this match, which ran for well under a minute. It was stopped before the end, so saving the rewards was not checked.

## Tests
No new test run. The latest on record is still EditMode **317 passed, 0 failed** from 17:21 on 2026-12-25 (carried over, not run by the logger).

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start, without arms or guns.
- `game/clip_100216.mp4`: 10 s of the same match, recorded with an audio track. Nobody is playing. The logger checked five still frames, not the sound.
- `game/shot_2.jpg`: after the clip, two zombies walking towards the player.
- `game/shot_3.jpg`: a few seconds later, zombies at the player, health 64.
- UI: only the HUD, visible in the game shots. No other screens were captured.
- Blender: connected, but the viewport is empty, so no render was saved and the logger did not change the scene.

Left out of this commit, still on the PC:
- `tools/blender_scripts/remake/buildings/` (unfinished building scripts)
- `log/dual_pistol_ingame/`: the untracked full-size originals and long videos
- `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,582 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,696 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 9 | 882 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,843 |
| Scripts/Zombies | 2 | 525 |
| Tests | 34 | 4,212 |
| **Total** | **142** | **23,798** |

Same as the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (carried over).

## Waiting on the owner
- **Backend errors after the hour** (carried over): not seen at 09:02, 09:05, 09:33 or 10:02, but they happened at 18:02 and 23:01 on 2026-12-25 and at 00:02, 01:02, 02:02, 03:01, 05:02, 06:02, 07:02 and 08:02 on 2026-12-26. Please check the Cloud Code logs for `StartMatch` around those times. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
