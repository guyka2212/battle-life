# Battle Life log - 2026-12-29 10:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-29 09:31)
gp committed fixes for four more of QA's 12 problems. The test results below are gp's own, from the commit messages; the logger did not repeat them.
- **QA #2, joining after a client crash (`0c79075`):** on LAN, players can join the host again after another player's game crashes. gp killed the client twice and it rejoined twice. Online play through Relay still uses Unity's standard network code.
- **QA #3, roll and shockwave (`d5eff68`):** a roll by a player who joined someone else's match now dodges the giant's shockwave. The rule has a test, and gp saw the roll reach the host in a live match. The commit does not mention a full live dodge.
- **QA #4, zombies shoving the player (`b0152b4`):** zombies now stop before they push into you. With 6 Walkers and a Tank around a still player for 20 s, the player moved 0 m (27 m in QA's test).
- **QA #5, the giant's entrance (`1eac1b9`):** he now arrives where the player can see him, with a roar from his direction and a camera shake when he lands.
- **md, new building set (`3a85c5c`):** simpler models for longer distances, four colour sets, glowing parts, two outposts, a watchtower, a ramp platform and room props. md reports that the overlap and walking checks passed. The set is still in the drafts folder, not in the game. Pictures: `log/blender/remake/buildings/kit_1_overview.jpg`, `kit_2_lods.jpg`, `kit_3_rooms.jpg`.

## Being worked on (not committed, not in this log's commit)
- **QA #7, spots where the giant never attacks:** gp is changing the giant so he can hit players on open platforms and leaves a spot he cannot attack from. **Not working yet at one spot:** gp's test at (-16, 16) logged 0 attacks, with the giant still chasing 50 s in. gp started another test right after.
- **Runner zombie:** md is writing its idle, attack, hit and death animations, and fixing the shirt and shorts cutting through each other.

## Seen in this log's screenshots
- Zombies at stage 10, the giant's stage ("The Colossus"), during gp's test: the player stands inside a building with two pistols, and the HUD shows health, ammo, minimap, money and the boss health bar. The giant himself is not in view.
- The Unity console had no errors or warnings when checked at 10:03.

## Media
- `game/shot_1.jpg`, `game/shot_2.jpg`: a few seconds apart. `ui/hud_zombies_stage10.jpg` is a copy of the first.
- No clip: gp was starting and stopping Play Mode for tests, so the logger only took screenshots and did not touch Play Mode.
- `blender/viewport.jpg`: the scene open in Blender (car wreck, street light, rubble), dark, and not md's current work. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.
- UI: only the HUD. Other screens were not captured.

Left out of this commit, still on the PC (only this log is committed, as in earlier logs):
- gp's and md's unfinished work above
- four `Assets/Resources/PerformanceTestRun*` files that show as deleted (cause not checked)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be temporary)
- older untracked media: `log/dual_pistol_ingame/`, `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

## Code stats (C# files / lines)

Includes uncommitted files. Since the previous log: 2 more files, 375 more lines.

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
| Scripts/Network | 11 | 1,240 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,571 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 8 | 2,058 |
| Tests | 40 | 4,702 |
| **Total** | **160** | **26,591** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): of QA's 12 problems, #1 to #5 have committed fixes that QA has not rechecked, and #7 is in progress. The remaining major one is #6, the giant being too weak.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** saving worked in the 07:31 log (not tested since), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
