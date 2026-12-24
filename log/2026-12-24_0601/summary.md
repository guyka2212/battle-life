# Battle Life log - 2026-12-24 06:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Nothing changed in the game since the previous log at 05:32. The backend 504 error came back in this run.

## What changed since the previous log (2026-12-24 05:32)
- No new commits, and no edited files in the game, backend or tools folders.

## Tests
Not run this time, because no code changed. The last run, on 2026-12-23 at 23:09, passed 221 of 221 (from the earlier logs).

## Unity
- Zombies mode ran in Play Mode for under a minute for the capture.
- **Backend 504 error (06:02):** about 30 seconds in, the backend call timed out with "504 Gateway Timeout", and the game logged "Match not registered, rewards won't be saved".
- Nobody was playing, so the zombies killed the player on stage 1 with 0 kills. The results screen opened and showed "You would earn $60" and "Offline - not saved: link Unity services to save rewards". That text points to unlinked services, but the console shows a server timeout.
- The only other new console warning was "Deleting invalid font reference."
- There were no unsaved scene changes before the run. BattleForLife_Graybox was open at the start and was reopened afterwards.

## Media
- Game: `game/zombies_1.jpg`, `game/zombies_2.jpg`, `game/zombies_3.jpg` and `game/clip_060203.mp4` (10 seconds, with an audio track).
- UI: `game/zombies_3.jpg` shows the results screen, and the other shots show the HUD. The menu, pause, settings and other screens were not opened.
- Blender: connected, and the open file holds the project's models, but no model is visible in the viewport. No render was saved.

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

Recounted in this run; same as the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
- **Backend 504 error** (06:02 on 2026-12-24; also seen at 05:02 the same day): please check the Cloud Code logs for the `StartMatch` call around those times. Match rewards are not saved when it happens.
- **New soldier and assault rifle** (carried over, not rechecked): the soldier is in the game, but the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`. The rifle is not in the game yet.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there.
