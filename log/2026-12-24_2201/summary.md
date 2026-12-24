# Battle Life log - 2026-12-24 22:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-24 21:32, about 30 minutes ago)
All of this is modeling work. None of it is in the game yet, and no game code changed.
- **Walker zombie fixes** (fab0735), made by the modeler after the tester's review: the two lower-detail versions now have the glowing eyes, boils and collar, and the hands were moved clear of the clothes in the clips. A new check stops the export if a hand goes more than 2 mm into the clothes. This log did not run that check.
- **New first-person arms** (a95a773, 7e1db32): the model and animation files were exported again with the attachment points matching the arms now in the game. The modeler also added a review video, a sheet of the six skins and a sheet with the other guns. They are waiting for the tester's review.

Not committed by the modeler yet, saved in this log's commit as work in progress:
- **New pistol**: scripts that build a remade pistol, with one symmetrical model used in both hands (`wpn_pistol_v2.py`, `pistol_parts.py`, `pistol_hands.py`, `pistol_clay.py`, `pistol_sheet.py`). There is no finished pistol model in the staging folder yet.
- **Shared scripts** (`fp_view.py`, `wpn_rifle_lods.py`): now work with the new pistol as well as the rifle.

## Tests
This log ran no tests. After the Play Mode run the Unity console showed 0 errors.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg` and `game/clip_220909.mp4` (10 s, with an audio track), Zombies mode, stage 1. Nobody was playing, so the player stands still. The shots show the old arms and pistol.
- UI: the in-game HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but the viewport was empty, so there is no new render. `blender/` holds smaller copies of three sheets the modeler rendered: Walker hands, Walker heads at three detail levels, and the arm skins.

Unity did not answer some commands for a few minutes at the start of this run, then worked normally. After the capture, Play Mode was stopped and the Battle for Life scene that had been open was opened again.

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
