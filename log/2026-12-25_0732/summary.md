# Battle Life log - 2026-12-25 07:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-25 07:04)
- **New sniper rifle is in the game** (`b13c67a`): the remade model with two lower-detail versions for distance, nine skins, and new icons.
- **Shotgun pump now moves** (`72266e4`, `b13c67a`): the shotgun's fire animation is now 0.5 s with a slower pump, and the pump part on the gun follows it. The left hand was also moved clear of the gun in the shotgun and rifle reloads.
- **New LMG model is finished, but not in the game yet** (`82696bd`): separate moving parts, a visible ammo belt that leaves with the box, a hinged cover, two lower-detail versions, nine skins and icons.
- **Model review** (`6093ecb`): the model tester added review sheets for the pump stroke and the reload.

- **In progress, not committed:** the modeler has started on the energy rifle (two new scripts appeared during this run).

No backend files changed.

## Tests
EditMode: **301 passed, 0 failed**, up from 295. The game programmer ran them at 07:29, just before committing the sniper and pump work; this log read the results file and did not run them again.

## Backend 504 error
The previous log reported a 504 Gateway Timeout at 07:02. No error appeared in this run's console. That does not prove it is fixed: the results screen still said "Sending results to the server..." when Play Mode was stopped, so whether the results were saved is unknown.

## Media
- Game: `game/zombies_1.jpg` and `game/zombies_2.jpg`, Zombies stage 1 with the dual M9 pistols.
- Clip: `game/clip_073316.mp4`, 10 s with an audio track. The player stands still and does not shoot.
- Sniper and pump: `game/sniper_check_sheet.jpg`, a contact sheet made from the game programmer's check pictures taken between 07:10 and 07:25. This run did not play with the sniper or shotgun itself.
- UI: `game/zombies_3.jpg` shows the "You died" results screen (nobody was playing, so the zombies won). The HUD is visible in the other two shots. Other screens were not captured.
- Blender: connected, but the view showed only an empty grid, so no new picture was taken. `blender/lmg_skins.jpg` is a smaller copy of the modeler's own LMG skin sheet.

Left out of this commit, still on the PC:
- `tools/blender_scripts/remake/energy_clay.py` and `energy_parts.py` (being worked on)
- `log/dual_pistol_ingame/sniper_check/` (31 MB of originals; see the contact sheet)
- `log/dual_pistol_ingame/sniper_and_shotgun_pump.mp4` (24 MB, over the 20 MB limit) and `sniper_fp_then_tp_front_side.mp4` (18 MB, longer than a log clip)
- `log/dual_pistol_ingame/shotgun_check/tp_1` to `tp_9` (large originals; contact sheet is in the 03:32 log)
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,480 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,606 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,756 |
| Scripts/Zombies | 2 | 482 |
| Tests | 33 | 3,974 |
| **Total** | **141** | **23,200** |

One file and 201 lines more than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
- **Backend 504 error** (carried over): please check the Cloud Code logs around 07:02 on 2026-12-25 for the `StartMatch` call.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
