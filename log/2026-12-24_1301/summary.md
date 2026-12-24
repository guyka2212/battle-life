# Battle Life log - 2026-12-24 13:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

The new assault rifle is now visible in the game, with a working ammo counter on the gun. The soldier's rifle animations were remade and committed. Another session was still working during this log, so this commit contains unfinished work.

## What changed since the previous log (2026-12-24 12:34)
Committed (`b344f47`, 12:54), as described by its commit message:
- **Soldier rifle animations remade in Blender:** stance, walk, run, fire, crouch idle, crouch walk and roll, with an old/new comparison video in `log/blender/remake/anims/`. The new clips are in the `final/` folder of the Blender scripts, not yet in the Unity assets.

Not committed before this log, and included in it as work in progress:
- **Rifle ammo counter** (`AmmoDisplay.cs`): the glow no longer depends on camera exposure. A code comment says it was black in daylight before.
- **Soldier animation scripts:** the rifle is held lower and rolled outwards in the ready poses, plus roll adjustments. The clips file was re-exported at 13:02, during this log, and the scripts were still being edited after that.
- **Zombie Walker scripts:** changed detail budgets for clothes and body parts, a stricter check for which cloth is visible, and a new script (`zsheet.py`) for old/new comparison sheets.

## Tests
Not run by this log, because the other session was using the Editor. The last full run in the logs, on 2026-12-23 at 23:09, passed 221 of 221.

## Unity
- The Editor was already in Play Mode, not started by this log, so it only took screenshots and did not start or stop anything.
- Battle for Life mode was running: 16 alive, 16 teams, 0 kills. Shots 1 and 2 show the M9 pistol; shot 3 shows the new Vanguard AR with "30" lit on its counter, matching the HUD.
- Health was 100,000, which looks like a test setting. At that size the current and maximum health numbers overlap on the HUD.
- **Backend 504 error:** not checked this time.

## Media
- Game: `game/shot_1.jpg`, `game/shot_2.jpg`, `game/shot_3.jpg`. No clip, because the Editor was in use.
- UI: the HUD is visible in the game shots. No other screens were opened.
- Blender: connected, but the viewport was empty and there is no active camera. No render was saved.

Left out of this commit, still on the PC:
- `log/rifle_ingame/`: about 75 MB of new rifle and skin shots plus a video. The video was still being written, and most images are over the 1 MB limit.
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.
- `Assets/_Recovery/`: a Unity backup, ignored by git on this PC.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,081 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,541 |
| Scripts/Fx | 13 | 2,511 |
| Scripts/Lobby | 2 | 780 |
| Scripts/Network | 9 | 872 |
| Scripts/Player | 6 | 598 |
| Scripts/UI | 16 | 3,543 |
| Scripts/Weapons | 8 | 1,352 |
| Scripts/Zombies | 2 | 482 |
| Tests | 22 | 2,758 |
| **Total** | **129** | **21,031** |

Same number of files and 10 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
- **Backend 504 error** (last seen 2026-12-24 at 12:02): please check the Cloud Code logs for the `StartMatch` call. Match rewards are not saved when it happens.
- **New soldier** (carried over, not rechecked): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there.
