# Battle Life log - 2026-12-23 22:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

New renders of the remade soldier and assault rifle are ready to look at, shown next to the current models. They are not in the game yet. Nothing new was committed since the 21:32 log; everything below was still uncommitted work.

## What changed since the previous log (2026-12-23 21:32)
- **Soldier and rifle remake:** md exported a "final" version of both models (21:55) with textures for every skin, and rendered comparison sheets. The rifle has a small ammo display. md was rebuilding the rifle again during this log, so the renders may not match the finished version.
- **Remake scripts** (`tools/blender_scripts/remake/`, included in this commit): all rifle skins now share one mask texture, and the left-hand grip position on the rifle was moved.
- **Performance check switch** (`FxPools.cs`, included in this commit): development builds can be started with `-bl-noprewarm` to turn off the effect preloading added at 21:28, so gp can compare memory spikes with and without it. gp was running that comparison during this log; results are not in yet.

## Tests
No tests were run by this log. The previous log reported 213 EditMode tests passed; the `FxPools.cs` change came after that.

## Unity
- Zombies mode ran in Play Mode for the capture. Nobody was playing: stage 1, 9 hostiles, 0 kills, full health.
- No game errors, exceptions or warnings were logged. The match did not finish, so rewards and the backend were not checked.
- BattleForLife_Graybox was open with no unsaved changes before the run and was reopened afterwards.
- **For gp:** the capture ran from about 22:04:30 to 22:05:20 and overlapped a `BattleLifeQA.exe` performance run that had just started. Repeat that run before trusting its numbers.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, and `game/clip_220504.mp4` (10 seconds, with an audio track).
- UI: no separate screen captures. The HUD is visible in the game shots.
- Blender: six of md's own renders from 21:50 to 21:57, converted to JPG in `blender/`. In the files named `old_top_new_bottom`, the current model is on top and the remake below. No new render was made of the open Blender scene.

Left out of this commit, still on the PC:
- `tools/blender_scripts/remake/final/` (85 MB): model files md was still rebuilding. Left for md to commit when finished.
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

Up 5 lines from the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): the Battle for Life memory spike fix is being measured now.
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over from earlier logs)
- **New soldier and assault rifle:** need approval before they go into the game. The new renders are in `blender/`.
- **Backend 504 error** (last seen at 20:02): cause still unknown. The Cloud Code logs for the `StartMatch` call around 19:02 and 20:02 may show it.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
