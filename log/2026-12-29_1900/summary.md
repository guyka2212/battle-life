# Battle Life log - 2026-12-29 19:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Four changes went into the game between 15:10 and 15:26. Nothing has been committed since: the main Battle Life session hit its Claude usage limit, which was due to reset at 19:00.

This log covers almost four hours, because the logger runs between 15:31 and 18:31 failed. In the last 25 minutes there was no new work.

## Since the previous log (2026-12-29 15:04)
- **Loot upstairs in battle royale (gp, `6515832`):** every upper floor that a stair reaches now gets a loot crate. On the map gp checked, that is 39 of 120 crates. Bots can also reach more stairs: 32 of 39, up from 26 of 35. The other 7 are still cut off for them.
- **The giant can hit you anywhere on the platform (gp, `8a20a34`):** a low wall cut him off from the north of the map, so the middle and north edge of the platform were safe spots. They no longer are.
- **Steadier aim (gp, `0aa2b58`):** when aiming, recoil no longer throws the scope a quarter of the screen sideways. It now moves about a fifth as much. Recoil from the hip is unchanged.
- **New sniper scope (gp, `9977a32`):** md's new scope is in the game, with new sniper pictures. mt approved it.
- **QA test build:** gp's session started a build at 15:31, and new files are in `Builds/QA` (not in git). The logger did not check that it finished or runs.

Tests: the Unity console shows 385 of 385 passing at 15:26. The logger did not rerun them.

No milestone changes: this improves work already counted as done.

## Problem seen in this run
- **Backend timeout again:** starting a match at 19:01 failed with "504 Gateway Timeout", so rewards for that match would not be saved. This was the only error in the Unity console.

## Media
- `game/zombies_1.jpg`, `zombies_2.jpg`: Zombies, stage 1, 9 hostiles. The first was taken before the pistols appeared on screen. There are two shots instead of three because the first capture was refused (HTTP 400).
- `game/clip_190144.mp4`: 10 seconds with sound. Nobody was playing, so it is a still view while zombies approach on the minimap.
- These do not show the four changes above.
- UI: no separate screens captured. The HUD is visible in the game shots.
- `blender/viewport.jpg`: identical to the picture in the 15:04 log. The open scene has unsaved changes. The Blender MCP server timed out, so it was captured through the project's bridge script.

Only this log is committed, as in earlier logs. Left out, still on the PC:
- `ProjectSettings/EditorSettings.asset` (async shader compilation off), which may be a temporary test setting
- four deleted `Assets/Resources/PerformanceTestRun*` files (test-run data and their .meta files); the deletion is not committed
- `log/2026-12-29_1100/`, from the log run that failed at 11:00
- older untracked media: `log/dual_pistol_ingame/`, `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

## Code stats (C# files / lines)

Since the previous log: 6 C# files changed, 257 lines added, 4 removed.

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
- **Main Battle Life session:** it stopped at the usage limit. Your last "Try again" there was refused, so send it again now that the limit should have reset.
- **Backend timeouts:** please check the Cloud Code logs for `StartMatch` around 19:01 on 2026-12-29, and around 14:03 on 2026-12-26 for an earlier one. The cause is not known.

Carried over:
- **Runner zombie:** he is in the game, but the logs have no record of your approval of his look. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
