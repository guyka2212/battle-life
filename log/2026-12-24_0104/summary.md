# Battle Life log - 2026-12-24 01:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Nothing changed in the game since the previous log, which was committed at 01:03, about a minute before this run started. This run adds fresh captures only.

## What changed since the previous log (2026-12-24 01:01)
- No new commits, and no edited files in the game, backend or tools folders.
- For the last 25 minutes, the only commit is the previous log itself (`57262b9`), which also committed md's three work-in-progress scripts for the first-person arms.

## Tests
Not run this time, because no code changed. The last run, on 2026-12-23 at 23:09, passed 221 of 221.

## Unity
- Zombies mode ran in Play Mode for the capture, with no console errors. There was one warning, "Deleting invalid font reference."
- Nobody was playing. Stage 1 started with 9 zombies, and the minimap shows them closing in on the player. Play Mode was stopped before they arrived.
- BattleForLife_Graybox was open with no unsaved changes before the run and was reopened afterwards.

## Media
- Game: `game/zombies_1.jpg`, `game/zombies_2.jpg`, `game/zombies_3.jpg` and `game/clip_010554.mp4` (10 seconds, with an audio track).
- UI: no separate captures. The HUD is visible in the game shots. The menu, pause, settings and other screens were not opened.
- Blender: connected, but the viewport is empty, so there is no render.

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
All carried over from earlier logs, not rechecked in this run:
- **New soldier and assault rifle:** the soldier is in the game, but the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`. The rifle is not in the game yet.
- **Backend 504 error** (last seen on 2026-12-23 at 20:02): cause still unknown. The Cloud Code logs for the `StartMatch` call around 19:02 and 20:02 may show it.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
