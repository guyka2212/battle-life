# Battle Life log - 2026-12-23 22:07

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

A quiet log: this run started one minute after the 22:01 log was committed, so no code or model files changed in between. It adds more renders of the remade soldier and rifle, which are still not in the game.

## What changed since the previous log (2026-12-23 22:01)
- **Commits:** none.
- **Uncommitted work:** the same three folders as last time, with nothing new in them (listed under Media).
- **Still in progress:** md's rifle rebuild, started at 22:01, was still running in the background. A `BattleLifeQA.exe` run with effect preloading turned off (`-bl-noprewarm`) ran from 22:06:45 to about 22:07:50; its results are not in the repo.

## Tests
No tests were run by this log. The last reported result is 213 EditMode tests passed, before the 21:32 log. The `FxPools.cs` change in the 22:01 commit came after that.

## Unity
- Zombies mode ran in Play Mode for the capture. Nobody was playing: stage 1, 9 hostiles, 0 kills, full health.
- No errors were logged. There was one warning, "Deleting invalid font reference."
- BattleForLife_Graybox was open with no unsaved changes before the run and was reopened afterwards.
- The capture waited for the `BattleLifeQA.exe` run to end and ran from 22:08:08 to 22:08:53, so it did not overlap that run.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, and `game/clip_220837.mp4` (10 seconds, with an audio track).
- UI: no separate screen captures. The HUD is visible in the game shots.
- Blender: five of md's own renders from 21:56 to 21:59 that were not in the last log, converted to JPG in `blender/`: soldier details, left-hand grip, exploded views and part colours. They were made before the current rifle rebuild finished.
- A viewport render of the open Blender scene came out empty (only the grid in view), so it was not kept.
- **For md to check:** in `blender/soldier_left_hand_grip.jpg`, a rounded shape, probably the thumb tip, shows through the rifle's handguard openings.

Left out of this commit, still on the PC:
- `tools/blender_scripts/remake/final/` (85 MB): exported models and textures. Left for md to commit when finished.
- `log/blender/remake/final/` (25 MB): full-size render sheets, many over the 1 MB limit.
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.
- `Assets/_Recovery/`: a Unity backup, ignored by git on this PC.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,021 |
| Scripts/Core | 15 | 1,521 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,504 |
| Scripts/Lobby | 2 | 768 |
| Scripts/Network | 9 | 872 |
| Scripts/Player | 6 | 594 |
| Scripts/UI | 16 | 3,543 |
| Scripts/Weapons | 8 | 1,231 |
| Scripts/Zombies | 2 | 482 |
| Tests | 21 | 2,546 |
| **Total** | **128** | **20,570** |

Unchanged from the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over from earlier logs)
- **New soldier and assault rifle:** need approval before they go into the game. Renders are in `blender/` here and in the 22:01 log.
- **Backend 504 error** (last seen at 20:02): cause still unknown. The Cloud Code logs for the `StartMatch` call around 19:02 and 20:02 may show it.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
