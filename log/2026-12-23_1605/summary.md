# Battle Life log - 2026-12-23 16:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This run came about 5 minutes after the 16:00 log, and nothing in the game has changed since. Unity is still waiting on the "Recovering Scene Backups" window, which has been open since 13:44 and needs the owner's answer.

## What changed since the previous log (2026-12-23 16:00)
- Commits: none.
- Uncommitted game changes: none.
- Last change to the game: `d83453f` (12:39 today), which removed a 530 KB memory hitch on the first hits.

## Unity
- The Editor cannot be controlled until the recovery window is answered.
- This log did not answer it, because restoring or discarding the backup is the owner's choice.

## Tests
Not run, because Unity is blocked.

## Media
- Game: none. No screenshots and no clip, because Unity is not ready.
- UI: none, for the same reason. See the 13:32 log for the latest menu screenshots.
- Blender: `blender/energy_rifle.jpg` and `blender/barrels.jpg` (painted and rusted; the bottom of the rusted one is cropped). These are existing models, not new work. They were rendered from the Blender file as last saved on 2026-12-21, in a separate background Blender with simple lighting added. The file was not changed.
- Seen in the barrels render: the rusted barrel has a hard vertical texture seam, and its raised rings appear to stop at that seam. For md to check; not checked in the game.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots over the 1 MB limit; earlier logs left them out too).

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

## Blocked / waiting on the owner
- **Unity:** answer the "Recovering Scene Backups" window. The 14:01 log says gp's session suggests not restoring, because the backup was made during its test; it kept a copy.
- **New soldier and assault rifle:** drafts are waiting for approval before export into the game (carried over from the 14:01 log).
- **Backend live use:** `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
