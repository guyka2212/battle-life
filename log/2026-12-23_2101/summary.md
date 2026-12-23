# Battle Life log - 2026-12-23 21:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No game code has changed since the 20:32 log. This log adds new screenshots, a 10-second clip and two model renders. No errors were logged in this run.

## What changed since the previous log (2026-12-23 20:32)
- Commits: none.
- Uncommitted: nothing new. `Assets/_Recovery/` and `log/2026-12-16_2100/` were already there.
- Last change to the game: `d83453f` (12:39 today), which removed a 530 KB memory hitch on the first hits.

## Unity
- Zombies mode ran in Play Mode for about 45 seconds. Stage 1 ran with 9 zombies. The screenshots show no shots fired and no damage taken. The view turned slightly between shots; the cause was not checked.
- **Backend error:** no "504 Gateway Timeout" in this run. It was last seen at 20:02 (20:01 log). The game logs nothing when a match registers, so this does not prove that rewards are saved. The cause is still not known.
- One "Deleting invalid font reference" warning appeared at Play Mode start, as in earlier logs. The cause was not looked into.
- BattleForLife_Graybox was open with no unsaved changes before this run. It was reopened afterwards.

## Tests
Not run in this log. The code has not changed since the last commit.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, and `game/clip_210227.mp4` (10 seconds, with an audio track).
- UI: no separate screen captures. The HUD is visible in the game shots; see the 13:32 log for the menus.
- Blender: `blender/watch_tower.jpg` and `blender/shotgun.jpg`. These are existing models, not new work. They come from the Blender file as last saved on 2026-12-21, rendered in a separate background Blender with simple lighting added, so they look dark. The bottom of the watch tower is slightly cropped. The file was not changed.

Left out of this commit, still on the PC:
- `Assets/_Recovery/`: a Unity backup, for the owner to keep or delete.
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.

## Code stats (C# files / lines, unchanged)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,521 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,442 |
| Scripts/Lobby | 2 | 768 |
| Scripts/Network | 9 | 869 |
| Scripts/Player | 6 | 594 |
| Scripts/UI | 16 | 3,528 |
| Scripts/Weapons | 7 | 1,028 |
| Scripts/Zombies | 2 | 482 |
| Tests | 20 | 2,365 |
| **Total** | **126** | **20,088** |

## Milestones still open
- `lobby` (8): the disconnect message fix is not in the game yet, and play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): the Battle for Life memory spikes are open (carried over from the 14:01 log).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
- **Backend 504 error:** check the Cloud Code logs for the `StartMatch` call around 19:02 and 20:02. `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Whether these are done was not checked, and they may or may not be the cause.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. The 14:01 log says gp's session suggested not restoring it, because it was made during its test.
- **New soldier and assault rifle:** drafts are waiting for approval before export into the game (carried over from the 14:01 log).
