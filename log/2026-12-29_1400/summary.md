# Battle Life log - 2026-12-29 14:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

**Nothing changed in the last 25 minutes.** The last work on the game was at about 11:00. The main work session shows as failed in the app and has been idle since 11:03, and the log runs after 10:35 failed too, so this log covers 10:35 to 14:00. The logger does not know why they failed.

## Since the previous log (2026-12-29 10:31)
Check results below are md's own, from the commits; the logger did not repeat them.
- **Runner zombie finished by md, ready for mt's review (`a28e25d`, `fb02aa3`):** idle, run, attack, hit and death animations checked, with a video of all clips and review sheets. He is not in the game yet.
- **Building set, fixes after mt's review (`510c052`):** the stair flicker is gone, roof strips and lamps keep their colour at a distance, and the tower steps are wider. mt has not rechecked it, and the set is not in the game yet.

## Unfinished (not committed, not in this log's commit)
- **The Brood, a new big zombie (gp), last edited 10:57:** from wave 7, not on boss waves, one per wave and two from wave 15. Since the last log he got a charge that throws the player aside. The project compiles with him in it. Unity's console shows two test runs at 10:36 (8 and 15 tests), all passed, but his code changed after that and no later test run is in the console.

## Media
- `game/zombies_1.jpg` to `zombies_3.jpg`, `game/clip_140138.mp4`: Zombies, stage 1, start of the match. The player stands still and no zombie comes into view. This ran with the uncommitted Brood code present; he does not appear before wave 7. The Unity console showed no errors.
- `ui/main_menu.jpg`: the main menu. The HUD is visible in the game shots. Pause, settings, results, shop, Fight Pass and locker were not captured.
- `blender/viewport.jpg`: the scene open in Blender (car wreck and street light), not md's current work. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.
- md's Runner: `log/blender/remake/zombies/runner_all_clips.mp4` and `log/blender/remake/review/runner_final_1.jpg`.

Left out of this commit, still on the PC (only this log is committed, as in earlier logs):
- gp's unfinished Brood work above
- `ProjectSettings/EditorSettings.asset` (async shader compilation off), `ProjectSettings/ProjectSettings.asset` (run in background on) and `ProjectSettings/NavMeshAreas.asset` (an extra agent type); the first two may be temporary test settings
- four deleted `Assets/Resources/PerformanceTestRun*` files, made by the test tools
- `log/2026-12-29_1100/`, pictures from the log run that failed at 11:00
- older untracked media: `log/dual_pistol_ingame/` (some clips over 20 MB), `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

## Code stats (C# files / lines)

Committed code only. No C# changes since the previous log.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,609 |
| Scripts/Core | 18 | 1,617 |
| Scripts/Debug | 4 | 1,169 |
| Scripts/Editor | 9 | 1,968 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 11 | 1,290 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,571 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 8 | 2,123 |
| Tests | 42 | 4,857 |
| **Total** | **162** | **26,899** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): of QA's 12 problems, #1 to #5 and #9 have committed fixes, and #7 and #12 are partly fixed; QA has not rechecked them. The remaining major one is #6, the giant being too weak.
- `release` (2): no GitHub release yet.

## Waiting on the owner
- **Work has stopped:** open the main Battle Life session in the Claude app and tell it to continue. The Brood is half done.

Carried over:
- **Backend timeouts:** saving worked in the 07:31 log (not tested since), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
