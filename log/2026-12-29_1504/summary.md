# Battle Life log - 2026-12-29 15:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Nothing new since the previous log: it was committed at 15:03, one minute before this run started.

## Since the previous log (2026-12-29 15:00)
- **Commits:** none.
- **Uncommitted changes:** the same as in the previous log. The new sniper model (three detail levels) and 11 sniper pictures, copied into the Unity project at 14:59, are still waiting to be committed.

The main work of the last 25 minutes is described in the [15:00 log](../2026-12-29_1500/summary.md): zombies keep apart, the giant's alley is open, and zombies can climb the new outpost.

No milestone changes. The logger did not run the tests.

## Media
- `game/zombies_1.jpg` to `zombies_3.jpg`: Zombies, stage 1, 9 hostiles.
- `game/clip_150537.mp4`: 10 seconds with sound. Nobody was playing; a zombie walks up and attacks, and health drops from 100 to 52.
- The Unity console showed no errors.
- UI: no separate screens captured. The HUD is visible in the game shots.
- `blender/viewport.jpg`: identical to the picture in the 15:00 log, so the Blender view has not changed. The open scene has unsaved changes. The Blender MCP server timed out, so it was captured through the project's bridge script.

Only this log is committed, as in earlier logs. Left out, still on the PC:
- the sniper model and pictures, because that work is not finished
- `ProjectSettings/EditorSettings.asset` (async shader compilation off), which may be a temporary test setting
- `log/2026-12-29_1100/`, from the log run that failed at 11:00
- older untracked media: `log/dual_pistol_ingame/`, `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

## Code stats (C# files / lines)

No C# files changed since the previous log.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,616 |
| Scripts/Core | 19 | 1,961 |
| Scripts/Debug | 4 | 1,170 |
| Scripts/Editor | 9 | 2,218 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 826 |
| Scripts/Network | 11 | 1,297 |
| Scripts/Player | 6 | 625 |
| Scripts/UI | 16 | 3,571 |
| Scripts/Weapons | 9 | 1,872 |
| Scripts/Zombies | 9 | 2,751 |
| Tests | 47 | 5,402 |
| **Total** | **169** | **28,705** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): of QA's 12 problems, #1 to #5 and #9 have committed fixes, and #7 and #12 are partly fixed (count from the 14:31 log); QA has not rechecked them. The remaining major one is #6, the giant being too weak.
- `release` (2): no GitHub release yet.

## Waiting on the owner
- **Main Battle Life session:** the Claude app still marks it as waiting for your input (a question or an approval). The logger did not open it to see what it asks.

Carried over:
- **Backend timeouts:** saving worked in the 07:31 log; this run did not finish a match, so it does not show whether saving works now. Earlier timeouts are unexplained: please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** he is in the game, but the logs have no record of your approval of his look. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
