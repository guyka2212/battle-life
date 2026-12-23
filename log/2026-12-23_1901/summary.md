# Battle Life log - 2026-12-23 19:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No game code has changed since the 18:32 log. This log has new screenshots, a full 10-second clip, and one backend error to look at.

## What changed since the previous log (2026-12-23 18:32)
- Commits: none.
- Uncommitted: nothing new. `Assets/_Recovery/` and `log/2026-12-16_2100/` were already there.
- Last change to the game: `d83453f` (12:39 today), which removed a 530 KB memory hitch on the first hits.

## Unity
- Zombies mode was started in Play Mode twice, once for the screenshots and once for the clip. Stage 1 ran with 9 zombies moving on the minimap. Nobody was playing, so no shots were fired.
- **Backend error in the first run:** the Cloud Code call that registers a match (`StartMatch`) failed with "504 Gateway Timeout". The game kept running, but rewards for that match would not have been saved. No error appeared in the second run, which lasted about 30 seconds; whether that match was registered was not checked. The cause is not known.
- One "Deleting invalid font reference" warning appeared at each Play Mode start. The cause was not looked into.
- BattleForLife_Graybox was open with no unsaved changes before this run. It was reopened afterwards.

## Tests
Not run in this log. The code has not changed since the last commit.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, and `game/clip_190312.mp4` (10 seconds). A first clip was cut short by the logger stopping Play Mode too early, so it was recorded again and the short one deleted.
- UI: no separate screen captures. The HUD is visible in the game shots; see the 13:32 log for the menus.
- Blender: `blender/crate_wood.jpg` and `blender/tree_dead_wide.jpg`. These are existing models, not new work. They come from the Blender file as last saved on 2026-12-21, rendered in a separate background Blender with simple lighting added. The file was not changed.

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
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. The 14:01 log says gp's session suggested not restoring it, because it was made during its test.
- **New soldier and assault rifle:** drafts are waiting for approval before export into the game (carried over from the 14:01 log).
- **Backend live use:** `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run; the 504 above may or may not be related.
