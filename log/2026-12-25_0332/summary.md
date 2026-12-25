# Battle Life log - 2026-12-25 03:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-25 03:05)
- **Shotgun round finished in the game** (`c28f9f1`). When you shoot in third person, the gun now comes up to aim at once instead of lagging for about a tenth of a second, and it follows the camera further up and down. New tests cover the shotgun model, its skins and its moving pump. There is a 21 s video in first and third person: `log/dual_pistol_ingame/shotgun_fp_then_tp_front_side.mp4`.
- **New sniper modelled** (`e5d86d3`, review sheets in `e955fbf`): separate parts, moving bolt, slim stock, two lower-detail versions, nine skins and Shop icons. It is **not in the game yet**; the files are waiting in `tools/blender_scripts/remake/final/`.
- **New first-person left hand** (`8260922`): the hand now sits properly on the shotgun pump and the rifle-type guns, and moves with the pump on each shot. Also **not in the game yet**; waiting in `final/next_fp_hands/`.

## Tests
EditMode: **295 passed, 0 failed**, from the 03:14 results file. This log did not rerun them. The game code has not changed since that run.

## Follow-up on the last log's shotgun questions
- Third person: retaken in the open at 03:08. The gun is now visible, but the front views are dark against the sun, so the skins are hard to judge there.
- Pump: covered by the new model tests. This log did not confirm the movement by eye in the game.

## Media
- Game: `game/zombies_1.jpg` (taken before the guns were drawn) and `game/zombies_2.jpg`, Zombies stage 1 with the dual M9 pistols.
- Clip: `game/clip_033251.mp4`, 10 s with an audio track. The player stands still and does not shoot; the zombies only show on the minimap.
- `game/shotgun_third_person.jpg`: contact sheet of the nine 03:08 third-person shots, not a new capture.
- UI: the HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but the open scene is empty, so there is no render. Renders of the new sniper are in `log/blender/remake/review/`.

Left out of this commit, still on the PC:
- `log/dual_pistol_ingame/shotgun_check/tp_1` to `tp_9` (full-size originals, most over the 1 MB limit; see the contact sheet)
- `tools/blender_scripts/remake/sniper_bolt_check.py` (appeared during this run, probably still being worked on)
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
| Scripts/Editor | 8 | 1,604 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,671 |
| Scripts/Zombies | 2 | 482 |
| Tests | 32 | 3,860 |
| **Total** | **140** | **22,999** |

Since the previous log: +1 file, +106 lines.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
