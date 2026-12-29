# Battle Life log - 2026-12-29 19:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This run came four minutes after the 19:00 log. No game work has been committed since then, and the uncommitted project files are the same ones.

## Last 25 minutes
- Only the 19:00 log itself was committed. The last game change is still `6515832` from 15:26 (loot crates upstairs in battle royale). The 19:00 log describes the four changes made this afternoon.
- No milestone changes. No tests were run for this log.

## Seen in this run
- Zombies mode started and ran for about 40 seconds with no new errors in the Unity console.
- **Backend timeout:** the "504 Gateway Timeout" from 19:01 did not show up this time. That does not prove the match was registered, because the run was short and the console shows no success message either way.
- **One round used:** the ammo counter went from 12 to 11 between the first and third screenshots, though the logger sent no input. The cause was not checked; it may have been a mouse click on the PC.

## Media
- `game/zombies_1.jpg` to `zombies_3.jpg`: Zombies, stage 1, 9 hostiles. The first was taken before the pistols appeared on screen.
- `game/clip_190550.mp4`: 10 seconds with sound. Nobody was playing, so it is a still view while zombies approach on the minimap.
- UI: no separate screens captured. The HUD is visible in the game shots.
- `blender/viewport.jpg`: identical to the picture in the 19:00 log. The open scene has unsaved changes. The Blender MCP server timed out, so it was captured through the project's bridge script.

Only this log is committed, as in earlier logs. The uncommitted files listed in the 19:00 log are still on the PC and still left out.

## Code stats (C# files / lines)

No C# changes since the previous log.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 6 | 963 |
| Scripts/Characters | 5 | 1,616 |
| Scripts/Core | 19 | 1,963 |
| Scripts/Debug | 4 | 1,170 |
| Scripts/Editor | 9 | 2,218 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 826 |
| Scripts/Network | 11 | 1,297 |
| Scripts/Player | 6 | 625 |
| Scripts/UI | 16 | 3,571 |
| Scripts/Weapons | 9 | 1,880 |
| Scripts/Zombies | 9 | 2,751 |
| Tests | 49 | 5,483 |
| **Total** | **172** | **28,958** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): of QA's 12 problems, #1 to #5 and #9 have committed fixes, and #7 and #12 are partly fixed (count from the 14:31 log). The logs have no QA recheck of them. The remaining major one is #6, the giant being too weak.
- `release` (2): no GitHub release yet.

## Waiting on the owner
- **Main Battle Life session:** the 19:00 log found it stopped at the usage limit, which was due to reset at 19:00. If it has not continued, send "Try again" there. This run did not check it again.
- **Backend timeouts:** please check the Cloud Code logs for `StartMatch` around 19:01 on 2026-12-29, and around 14:03 on 2026-12-26 for an earlier one. The cause is not known.

Carried over:
- **Runner zombie:** he is in the game, but the logs have no record of your approval of his look. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
