# Battle Life log - 2026-12-24 04:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Nothing changed in the game since the previous log at 04:04. This run adds fresh captures only.

## What changed since the previous log (2026-12-24 04:04)
- No new commits, and no edited files in the game, backend or tools folders.

## Tests
Not run this time, because no code changed. The last run, on 2026-12-23 at 23:09, passed 221 of 221 (from the earlier logs).

## Unity
- Zombies mode ran in Play Mode for the capture, with no console errors. There was one warning, "Deleting invalid font reference."
- Nobody was playing, so the idle player was killed in stage 1 with 0 kills. The last screenshot shows the "YOU DIED" results screen with $500 banked.
- That screen still said "Sending results to the server..." when the screenshot was taken. Play Mode was stopped right after, so this run does not show whether the server answered.
- BattleForLife_Graybox was open with no unsaved changes before the run and was reopened afterwards.

## Media
- Game: `game/zombies_1.jpg`, `game/zombies_2.jpg`, `game/zombies_3.jpg` (results screen) and `game/clip_043300.mp4` (10 seconds, with an audio track).
- UI: no separate captures. The HUD and the results screen are visible in the game shots. The menu, pause, settings and other screens were not opened.
- Blender: connected, and the open file holds the project's models (208 objects), but the viewport is empty and a test view of the soldier also came out blank. No render was saved.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.
- `Assets/_Recovery/`: a Unity backup, ignored by git on this PC.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,034 |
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
| Tests | 21 | 2,691 |
| **Total** | **128** | **20,882** |

Same as the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
All carried over from earlier logs, not rechecked in this run except the backup folder, which is still there:
- **New soldier and assault rifle:** the soldier is in the game, but the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`. The rifle is not in the game yet.
- **Backend 504 error** (last seen on 2026-12-23 at 20:02): cause still unknown. The Cloud Code logs for the `StartMatch` call around 19:02 and 20:02 may show it.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
