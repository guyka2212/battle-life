# Battle Life log - 2026-12-29 15:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Three zombie movement fixes went into the game: zombies no longer stand inside each other, and they can use the new outpost's stairs and the giant's alley.

## Since the previous log (2026-12-29 14:31)
- **Zombies keep apart (gp, `d587a39`):** zombies crowding a player now spread out around him and do not push him. In gp's test with four Tanks, none overlapped.
- **The giant's alley is open (gp, `2bf45e2`):** in the Zombies arena, a crate stack and a broken street light blocked the alley beside one building. The giant can now walk along that wall and reach its windows.
- **Zombies can climb the new outpost (gp, `af6ff3e`):** the new two-storey outpost's upper floor was cut off from zombies, so a player up there was out of reach on foot. gp saw a Walker follow a player upstairs in 12.5 seconds. The roof is still out of zombies' reach.
- **Giant's front weak spots (md `0493477`, mt `0abbae0`):** still a draft, not in the game. md corrected the shapes and hitboxes after mt's review, and mt added a recheck sheet.
- **Sniper scope (md, `ff2a6ba`):** a small fix to the far-distance model.
- **In progress, not committed:** the new sniper model (three detail levels) and 11 sniper pictures were copied into the Unity project at 14:59. They match md's draft files.

gp reports 376 of 376 tests passing after the alley fix, and added two more tests with the outpost fix. The logger did not rerun the tests.

No milestone changes: this improves work already counted as done.

## Media
- `game/zombies_1.jpg` to `zombies_3.jpg`: Zombies, stage 1. In the third, a Walker has reached the player (health 76).
- `game/clip_150146.mp4`: 10 seconds with sound. Nobody was playing, so it shows a still view while zombies approach on the minimap.
- These shots do not show the three fixes above.
- The Unity console showed no errors.
- UI: no separate screens captured. The HUD is visible in the game shots.
- `blender/viewport.jpg`: the scene open in Blender (car wreck and street lights), which has unsaved changes. The Blender MCP server timed out, so it was captured through the project's bridge script.

Only this log is committed, as in earlier logs. Left out, still on the PC:
- the sniper model and pictures, because that work is not finished
- `ProjectSettings/EditorSettings.asset` (async shader compilation off), which may be a temporary test setting
- `log/2026-12-29_1100/`, from the log run that failed at 11:00
- older untracked media: `log/dual_pistol_ingame/` (414 MB), `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

## Code stats (C# files / lines)

Since the previous log: 7 C# files changed, 219 lines added, 12 removed.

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
- **Main Battle Life session:** the Claude app marks it as waiting for your input (a question or an approval), as it did at 14:32. The logger did not open it to see what it asks.

Carried over:
- **Backend timeouts:** saving worked in the 07:31 log; this run did not finish a match, so it does not show whether saving works now. Earlier timeouts are unexplained: please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** he is in the game, but the logs have no record of your approval of his look. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
