# Battle Life log - 2026-12-29 08:03

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-29 08:00)
This run came only about three minutes after the previous one, so there is little to report.
- No new commits, and no C# code changed.
- **In progress, only on the PC (not committed):** md changed the Brood zombie's death pose (the skirt, one hook and the right hand rest differently on the ground) and re-exported its model and animation files at about 08:02. The logger did not look at the result.

## Unity check
Unity was already in Play Mode with someone else's test, so the logger only took screenshots and read values. It did not start, stop or change anything, and recorded no clip.
- It is a Zombies match with two players on this PC: the Editor as host, and one joined player. The `BattleLifeQA` game build is also running, and is probably that second player. The match uses the debug start at stage 10 with the Colossus boss, and preview mode is on (nothing is saved).
- **To check: the host player is under the map.** The screenshots show no ground, only sky colour and streaked guns. Read several times over about 20 seconds, the host's height was between about -3,100 and -20,000 m. It keeps falling, then jumps back up and falls again, always at x -52.5, z -14. Health stays at 100.
- The joined player and the boss were at normal ground height at the same time.
- The cause is not known. The test itself may be moving the host there on purpose, or it may be a real bug. No code that puts the player back after falling was found in a quick search. If it is a bug, it belongs to `lobby` / `qa`.
- 0 errors in the Unity console. "2 audio listeners in the scene" was logged repeatedly each time the match loaded, as in the previous log.

## Tests
The logger did not run any tests.

## Media
- `game/shot_1.jpg`, `shot_2.jpg`: the host's view while falling, with the HUD. No clip in this log.
- `blender/viewport.jpg`: the scene open in Blender (car wreck, street lights, rubble). It is not the current md work. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.
- UI: only the HUD, in the game shots. Other screens were not captured because a test was running.

Left out of this commit, still on the PC (as in earlier logs, only this log is committed, not everything):
- the unfinished Brood change above
- the untracked files in `log/dual_pistol_ingame/`, including three videos over the 20 MB limit
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)

No C# file changed since the previous log.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,582 |
| Scripts/Core | 16 | 1,536 |
| Scripts/Debug | 4 | 1,169 |
| Scripts/Editor | 9 | 1,968 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 10 | 998 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,567 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 7 | 1,801 |
| Tests | 37 | 4,464 |
| **Total** | **153** | **25,780** |

## Milestones still open (carried over)
- `lobby` (8): play between two separate PCs is untested.
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** saving worked in the 07:31 log (not tested in this one), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
