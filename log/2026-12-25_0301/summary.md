# Battle Life log - 2026-12-25 03:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-25 02:32)
**New shotgun model (`31ca183`):**
- Remade shotgun with separate parts, a pump that moves, a slimmer stock, two lighter versions for distance, and nine skins.
- New Shop icons for the shotgun, and redone pistol icons with a stronger glow.

**Review sheets (`bd67f73`):** the shotgun's look, pump, skins, distance versions, third-person hold and first-person position. The first-person sheet recommends a position, and the game code now uses it. The commit does not say whether the model was approved.

**In progress, committed by this log as it was:**
- Putting the shotgun into Unity: model, textures, icons, the skin and weapon lists, the first-person position, and updated tests. It was being worked on while this log ran.
- An updated soldier model file (`SK_Player_Soldier.fbx`).
- Blender scripts for a remade sniper (`sniper_parts.py`, `sniper_clay.py`, `sniper_sheet.py`, `wpn_sniper_v2.py`), unfinished.

## Tests
**Not run on the new shotgun work.** The last EditMode result is from 02:23 (288 passed), before these changes. The code compiles, and the Zombies scene ran with no errors in the Editor log.

## Media
- Game: `game/zombies_1.jpg` and `game/zombies_2.jpg`, Zombies stage 1 with the dual pistols. The new shotgun was not equipped, so it is not shown in the game.
- Clip: `game/clip_030229.mp4` (10 s, same scene). Nobody is controlling the player.
- **To check:** `zombies_1.jpg`, taken soon after the scene started, has no first-person arms or pistols. They are there in the clip and in `zombies_2.jpg` a few seconds later. The cause was not looked into.
- UI: the HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but the open view and a test view of the soldier both came out empty, so there is no new render. The five `blender/shotgun_*.jpg` images are copies of the review sheets committed in this period.

This log used Play Mode in the Zombies scene, which was already open, and stopped it afterwards. No scene had unsaved changes.

Left out of this commit, still on the PC (same as the last log):
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,470 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,604 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,671 |
| Scripts/Zombies | 2 | 482 |
| Tests | 31 | 3,764 |
| **Total** | **139** | **22,893** |

7 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
