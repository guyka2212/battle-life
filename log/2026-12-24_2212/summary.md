# Battle Life log - 2026-12-24 22:12

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-24 22:01, about 10 minutes ago)
There are no new commits since the previous log, and no game code changed. The modeler is still working on the **new pistol**. These script edits are not finished work, and are saved in this log's commit:
- `pistol_parts.py`: the trigger guard shape was changed, small cut details are now left out of the lower-detail version, and the frame and magazine have lower triangle targets (1,500 to 1,380 and 640 to 420).
- `wpn_pistol_v2.py`: the fine surface texture on the body and metal parts was made weaker.
- `pistol_held.py` (new): renders the soldier holding a pistol in each hand, to compare the shipped pistol with the new one.

There is still no finished pistol model in the staging folder, and the new pistol is not in the game.

## Tests
This log ran no tests. After the Play Mode run the Unity console showed 0 errors.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg` show Zombies mode, stage 1, with the old arms and pistol.
- Clip: `game/clip_221418.mp4` (10 s, with an audio track). Nobody was playing, so the zombies had killed the player by the time it was recorded. The frames checked all show the "You died" results screen with zombies behind it, not gameplay.
- UI: the HUD is visible in the screenshots and the results screen in the clip. Other screens were not captured.
- Blender: connected, but the viewport was empty (grid only), so there is no render. `blender/` and `ui/` are empty, so they do not appear on GitHub.

The results screen listed a reward of +$60 and +6 Fight Pass XP for this unattended run. Whether that was saved to the local profile was not checked.

After the capture, Play Mode was stopped and the Battle for Life scene that had been open was opened again.

Left out of this commit, still on the PC (same as last time):
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset`: background shader compiling is switched off, which may be temporary

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,450 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,594 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 605 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,576 |
| Scripts/Zombies | 2 | 482 |
| Tests | 28 | 3,558 |
| **Total** | **136** | **22,558** |

Unchanged from the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
