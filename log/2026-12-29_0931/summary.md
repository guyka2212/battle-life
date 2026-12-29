# Battle Life log - 2026-12-29 09:31

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-29 09:03)
- **gp (`402d467`):** fix for QA's blocker (#1), hosting a match alone with no HUD and no menus. Players now spawn only after the network scene load has finished, and the HUD connects to the player whichever appears first. gp reports testing it by hosting alone in Zombies and Battle for Life: HUD and pause screen there, no "already been spawned" errors. It was started from code, not through the menu buttons. The logger did not retest it.
- **qa (`deea018`):** round 2 report finished, `log/qa/2026-12-29/report.md`. New since the first version:
  - The missing winning kill in Battle for Life is confirmed (seen in both wins), and the same short number is sent for the reward.
  - LAN lobby on the client: after joining it still says "connecting" and does not list the client itself.
  - Battle for Life solo, PLAY AGAIN and all gun skins work.
- **md (`74122b1`):** Tank zombie: heavier strike, and gaps closed in the boots, straps and coat of its far model.

## Being worked on (not committed, not in this log's commit)
- **QA #2, nobody can join a LAN host after a client crashes:** gp has written a replacement network socket (`LanUdp.cs`) with tests (`LanUdpTests.cs`). According to the notes in the code, each packet sent to the dead client used up a receive buffer until the host heard nothing. The logger did not run the tests or check the fix.
- **Building models:** md is reducing detail in the middle-distance models of the ready-made buildings.

## Seen in this log's screenshots
- The Zombies results screen, in Preview mode: stage 1, 0 kills, $500.
- Zombies keep walking around behind the results screen.
- Small UI flaw: BACK TO LOBBY and MAIN MENU touch each other, while PLAY AGAIN has a gap.
- The Unity console had no errors or warnings when checked at 09:32.

## Media
- `game/shot_1.jpg`, `game/shot_2.jpg`: results screen, about 10 s apart. `ui/results_zombies.jpg` is a copy of the first.
- No clip: Play Mode was already in use by someone else, so the logger only took screenshots and did not stop it.
- `blender/viewport.jpg`: the scene open in Blender (car wreck, street light, rubble), same as the last log and not md's current work. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.
- UI: only the results screen. Other screens were not captured.

Left out of this commit, still on the PC (only this log is committed, as in earlier logs):
- gp's and md's unfinished work above, including two changed `.asmdef` files and `NetBootstrap.cs`
- four `Assets/Resources/PerformanceTestRun*` files that show as deleted (cause not checked)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be temporary)
- older untracked media: `log/dual_pistol_ingame/`, `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

## Code stats (C# files / lines)

Includes uncommitted files. Since the previous log: 5 more files, 436 more lines.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,582 |
| Scripts/Core | 18 | 1,606 |
| Scripts/Debug | 4 | 1,169 |
| Scripts/Editor | 9 | 1,968 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 11 | 1,220 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,571 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 7 | 1,801 |
| Tests | 39 | 4,604 |
| **Total** | **158** | **26,216** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested, and QA #2 is still being fixed. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): of QA's 12 problems, #1 has a committed fix and #2 is in progress. The next major ones are a client's roll not dodging the giant's shockwave, Walkers shoving the player, the giant's entrance being out of view, and the giant being too weak.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** saving worked in the 07:31 log (not tested since), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
