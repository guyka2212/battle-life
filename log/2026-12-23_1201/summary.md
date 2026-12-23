# Battle Life log - 2026-12-23 12:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

The shop's 3D item preview got a polish pass, the Sniper and LMG have new shop icons, and drafts of the new soldier and assault rifle models are finished and waiting for approval. The drafts are not in the game yet.

## What changed since the previous log (2026-12-23 11:32)
- `eb60a79` Shop preview (`ItemPreviewStage.cs`, `StoreScreen.Preview.cs`):
  - The teleport effect sits on a darker, better-sized floor and repeats with a shorter pause.
  - The BUY button is greyed out for a moment when the confirm box opens, so a double click cannot buy by accident. Moving to another item closes an open confirm box.
  - The controls hint moved to the top right of the preview.
  - 47 pictures and one clip of the shop, Fight Pass and Locker added in `log/shop_preview/`.
- `20efd4d` New shop icons for the Longbow Sniper and Bulwark LMG.
- `296b6f8`, `323d3d8` New soldier and assault rifle: draft models, textures and old/new comparison pictures (`log/blender/remake/`, drafts in `tools/blender_scripts/remake/draft/`). The lower-detail versions of the soldier are now reduced piece by piece. The second commit restores texture links in the draft files.

There were no uncommitted project changes when this log was written.

## Tests
Not run by this log, because the Editor went into Play Mode during the run. The newest saved result on this PC (11:59 today) is 200 EditMode tests passed, 0 failed. It is newer than the last edits to the two shop scripts above. Only the two icons changed after it.

Unity: no compile failure, 0 errors in the console.

## Media
- UI: `ui/shop_list.jpg`, the shop list with the new Sniper and LMG icons (preview mode, nothing is saved). Only this screen was captured.
- Game: no gameplay shots or clip. Someone started Play Mode on the shop screen while this log was starting, so it was left alone.
- Blender: `blender/soldier_v2_draft.jpg`, the new soldier draft. Rendered from the committed draft file in a separate background Blender with a camera and lights added. The draft file and the scene open in Blender were not changed.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

## Code stats (C# files / lines)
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
| Scripts/UI | 16 | 3,471 |
| Scripts/Weapons | 7 | 1,028 |
| Scripts/Zombies | 2 | 482 |
| Tests | 20 | 2,365 |
| **Total** | **126** | **20,031** |

Since the previous log: same number of files, +4 lines.

## Milestones still open
- `lobby` (8): carried over from earlier logs: the fixes for the host leaving and pausing need a re-test, and two separate PCs are untested.
- `qa` (6): carried over from earlier logs: fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet (checked in this run).

## Blocked / waiting
- New soldier and assault rifle: drafts are waiting for approval before export into the game.
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
