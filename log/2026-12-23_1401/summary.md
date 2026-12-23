# Battle Life log - 2026-12-23 14:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No game changes were committed since the previous log. The Unity Editor crashed at about 13:43 during a gp test. It was reopened, but is waiting on a "Recovering Scene Backups" window that needs the owner's answer.

## What changed since the previous log (2026-12-23 13:32)
- Commits: none.
- Uncommitted game changes: none. The fix for the disconnect message mentioned in the 13:32 log was taken back out of the project by gp at 13:45, because the crash stopped it from being tested. gp saved it as a patch on this PC.
- Last change to the game: `d83453f` (12:39 today).

## Unity crash
- The crash was in Unity's own D3D12 graphics code (`D3D12MemoryManager::MarkUsed`).
- gp had just switched off an effects object in Play Mode, so gp treats that test as the likely trigger. The cause is not proven.
- gp reports there were no unsaved scene changes before its Play Mode tests, so no owner work should be lost.
- This log did not answer the recovery window, because restoring or discarding the backup is the owner's choice.

## Results reported by gp at 13:46 (not re-checked by this log)
- The stutter when zombies hit the player is fixed. Worst garbage frame with 9 zombies: 635 KB before, 38 KB after.
- Average frame time is about 18 ms (roughly 55 FPS) at 1920x1080 on High, limited by the graphics card.
- Battle for Life still has memory spikes when the bots start fighting and at the first death.
- If the host's game crashes, the other player returns to the menu after about 20-24 seconds. If the other player's game crashes, the host keeps playing.

## Tests
Not run by this log, because Unity is blocked. The newest saved result on this PC (12:39 today) is 200 EditMode tests passed, 0 failed.

## Media
- Game: none. Unity is not ready, so there are no screenshots and no clip.
- UI: none, for the same reason. See the 13:32 log for the latest menu screenshots.
- Blender: `blender/zombies.jpg` (Walker, Runner, Tank) and `blender/fp_arms.jpg` (first-person arms). These are existing models, not new work. They were rendered from the saved file in a separate background Blender with simple lighting added. The file was not changed.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, left out by earlier logs for being over the 1 MB per image limit).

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
- `qa` (6): the Battle for Life memory spikes are open, and fixes are not all re-tested.
- `release` (2): no GitHub release yet (checked in this run).

## Blocked / waiting on the owner
- **Unity:** answer the "Recovering Scene Backups" window. Nobody can work in Unity until then. gp's session suggests not restoring, because the backup was made during its test; it kept a copy.
- **New soldier and assault rifle:** drafts are waiting for approval before export into the game.
- **Backend live use:** `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
