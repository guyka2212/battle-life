# Battle Life log - 2026-12-22 19:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

No new commits since the 19:04 log. Two things happened on the PC: a set of QA screenshots was saved, and a Windows player build was running.

## What changed since the previous log (2026-12-22 19:04)
- **QA screenshots:** 22 images were saved to [`log/qa/2026-12-22/`](../qa/2026-12-22/) at 19:30. They show the main menu, join party, shop, settings, map, pause, armory, F2/F3, damage numbers, low health, and the win/lose/death results in both modes. There is no written QA report with them yet.
- **Windows build:** the Unity Editor was compiling shaders for a player build during this log. It had not finished, so its result is unknown.
- No C# code changes. No milestone flipped: `qa` has screenshots but no report, and `release` has no finished build.
- No tests were run by this log.

## Seen in the QA screenshots
- `f3.jpg` shows 31 FPS (31.9 ms) at 1920x1080 on a GTX 1650.
- `ads_compare.jpg`: in the left panel the round scope lens is solid orange and hides the target; the two square sights are see-through. It may be a before/after comparison, so this needs checking.

## Media
- Game: no new screenshots or clip. The Editor did not respond because of the build, and it was left alone.
- UI: no new captures by this log, for the same reason. The QA screenshots above cover most screens.
- Blender: `blender/BL_SK_Player_Soldier.jpg` (player soldier) and `blender/BL_SM_Wpn_Sniper.jpg` (sniper rifle). These are existing models, not new work, rendered from the saved file in a separate background Blender with lights, camera and exposure set only for the render.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).
- `ProjectSettings/ProjectSettings.asset`: one preloaded-asset entry, changed while the build was running and probably temporary.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 781 |
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 796 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,473 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,441 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 692 |
| Scripts/Player | 6 | 567 |
| Scripts/UI | 12 | 2,332 |
| Scripts/Weapons | 6 | 905 |
| Scripts/Zombies | 2 | 352 |
| Tests | 12 | 1,690 |
| **Total** | **112** | **17,621** |

## Milestones still open
- `lobby` (8), `qa` (6), `release` (2).

## Blocked / waiting
- Lobby: online play over Relay still needs a test.
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked live in this run.
