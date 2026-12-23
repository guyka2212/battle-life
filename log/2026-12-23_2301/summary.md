# Battle Life log - 2026-12-23 23:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

md's remade soldier is now in the game: menu, shop, Zombies and Battle for Life. The remade assault rifle is not in yet. The game code for it is ready.

## What changed since the previous log (2026-12-23 22:32)
There were no new commits. Everything below was uncommitted work from other sessions and is included in this log's commit.

- **Soldier import (22:36 to 22:50):** the new soldier model, all skin textures and the six skin materials replaced the old ones. The materials now draw both sides, because the new armour plates have no inner faces.
- **Rifle code, waiting for the model:** skins baked for one specific gun, a portrait ammo counter with orange segmented digits and a row of magazine pips, and left-hand rotation taken from the gun's grip point.
- **Tests:** 8 new EditMode tests cover the points above.
- **md, new export at 23:01:** newer soldier and rifle files in `tools/blender_scripts/remake/final/`. The scripts now wrap the left glove around the handguard and correct the rifle's status light. The soldier in the game is still the 22:18 version, so it does not have the new grip.
- **Small material change:** 15 zombie and first-person arm materials were re-saved at 23:04 with one unused double-sided setting changed.

## Tests
221 of 221 EditMode tests passed, run during this log at 23:03.

## Unity
- Zombies mode ran in Play Mode for the capture. Nobody was playing: stage 1, 9 hostiles, 0 kills, full health.
- No errors were logged. There was one warning, "Deleting invalid font reference."
- BattleForLife_Graybox was open with no unsaved changes before the run and was reopened afterwards.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, and `game/clip_230213.mp4` (10 seconds, with an audio track).
- New soldier in the game: seven shots in `game/soldier/`, taken by another session between 22:46 and 22:50. The full-size originals are in `log/soldier_ingame/`. The 100000 health in them is not a normal player value.
- UI: `ui/lobby.jpg` and `ui/shop_preview_crimson.jpg`, from the same session. No other screens were captured.
- Blender: `blender/soldier_left_hand_grip.jpg` is md's new render from 23:03, converted to JPG. The left fingers now wrap around the rifle's handguard, which the last log listed as not fixed. The open Blender scene itself rendered empty, so no viewport render was saved.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.
- `Assets/_Recovery/`: a Unity backup, ignored by git on this PC.
- Two performance-test info files in `Assets/Resources/` (and their .meta files) are deleted on this PC. A build removed them once before and commit `2db0045` restored them, so the deletion was not committed.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,033 |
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
| Tests | 21 | 2,689 |
| **Total** | **128** | **20,879** |

309 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
- **New soldier and assault rifle:** earlier logs listed both as needing approval before going into the game. The soldier is now in; this log found no record of that approval. Please check the shots in `game/soldier/`.
- **Backend 504 error** (carried over, last seen at 20:02): cause still unknown. The Cloud Code logs for the `StartMatch` call around 19:02 and 20:02 may show it.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
