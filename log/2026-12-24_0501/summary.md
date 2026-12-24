# Battle Life log - 2026-12-24 05:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Nothing changed in the game since the previous log at 04:32. The backend 504 error came back in this run.

## What changed since the previous log (2026-12-24 04:32)
- No new commits, and no edited files in the game, backend or tools folders.

## Tests
Not run this time, because no code changed. The last run, on 2026-12-23 at 23:09, passed 221 of 221 (from the earlier logs).

## Unity
- **Backend error:** the `StartMatch` call failed with "504 Gateway Timeout" at 05:02:16 local time (03:02:16 UTC), about 30 seconds after Play Mode started. The game then warned "Match not registered, rewards won't be saved". The cause is not known.
- Zombies mode ran in Play Mode for the capture. Apart from the 504, the console showed only the warning "Deleting invalid font reference."
- Nobody was playing. The last screenshot shows stage 1 with 9 zombies closing in, 100 health and 0 kills.
- BattleForLife_Graybox was open with no unsaved changes before the run and was reopened afterwards.

## Media
- Game: `game/zombies_1.jpg`, `game/zombies_2.jpg`, `game/zombies_3.jpg` and `game/clip_050202.mp4` (10 seconds, with an audio track).
- UI: no separate captures. The HUD is visible in the game shots. The menu, pause, settings and other screens were not opened.
- Blender: connected, and the open file holds the project's models (208 objects), but the viewport is empty. No render was saved.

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
- **Backend 504 error** (seen in this run): please check the Cloud Code logs for the `StartMatch` call around 05:02 on 2026-12-24. Earlier cases were on 2026-12-23 around 19:02 and 20:02.
- **New soldier and assault rifle** (carried over, not rechecked): the soldier is in the game, but the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`. The rifle is not in the game yet.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there.
