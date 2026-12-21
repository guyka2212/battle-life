# Battle Life log - 2026-12-22 00:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

**No new work since the previous log.** There are no new commits, and no file under Assets, backend, tools, Packages or ProjectSettings was modified in the last 60 minutes.

## What changed since the previous log (2026-12-21 23:32)
- Commits: none.
- Uncommitted source changes: none.
- Milestones: none flipped.

The most recent work (effect art and audio, from 2026-12-16) is covered in [2026-12-21_2300](../2026-12-21_2300/summary.md).

## Media
No images or clips in this log.
- Game: **not captured** - the Unity Editor is not running (only Unity Hub is open).
- UI: **not captured** - needs the Unity Editor.
- Blender: **no renders** - could not connect to Blender (localhost:9876), and its MCP add-on is reported outdated.

Left out of this commit for size, still on the PC: `log/audio_vfx/audio_vfx_showcase.mp4` (34 MB, over the 20 MB limit), `log/audio_vfx/showcase_tiles.png` (3 MB) and three screenshots in `log/2026-12-16_2100/` (over 1 MB each). Compressed copies are in the 23:00 log.

## Code stats (C# files / lines, unchanged)
| Folder | Files | Lines |
|---|---|---|
| Scripts/Audio | 6 | 781 |
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 796 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,466 |
| Scripts/Debug | 3 | 971 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 11 | 2,115 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 664 |
| Scripts/Player | 6 | 567 |
| Scripts/UI | 12 | 2,328 |
| Scripts/Weapons | 6 | 905 |
| Scripts/Zombies | 2 | 352 |
| Tests (EditMode) | 11 | 1,527 |
| backend/ | 6 | 941 |
| **Total** | **108** | **16,907** |

## Milestones still open
- `lobby` (8), `qa` (6), `release` (2).

## Blocked / waiting
- Lobby: online play over Relay still needs a test.
- Backend live use: no evidence yet that the owner steps are done (schema.sql and seed.sql in Turso, Cloud Code secrets, module deployed).
- New captures need the Unity Editor open with this project.
- Blender renders need Blender open and its MCP add-on updated (`uvx mcp-for-blender install-addon`, then re-enable it in Blender).
