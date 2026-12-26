# Battle Life log - 2026-12-26 14:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged: no open milestone was finished)

## Since the previous log (13:32)
- **Colossus boss fixes (gp, `3cf6acc`):** the boss is better at telling whether the player is in the open or out of reach, such as inside a building. If a spot turns out not to work for an attack, he tries another one. If nothing works, he waits as close as he can get. He should also no longer keep turning back and forth on the spot.
- gp also added debug controls to hold the boss still and trigger a chosen attack, for tests and videos.

**Still in progress, not committed:**
- **Brood zombie (md):** a wider stance in every animation so its arms and front legs do not pass through each other, plus a left shoulder adjustment and new camera positions for its video. Not in the game yet.

## Unity check
- **Backend error:** the Cloud Code call that registers the match failed with `504 Gateway Timeout` at 14:03, so rewards for that match would not have been saved. This is the only error in the console from this run.
- Zombies mode ran for about 30 seconds with nobody playing. It opened normally at stage 1 with $500 and 9 hostiles; the 13:32 run had opened at stage 10.
- The boss did not appear (he arrives at stage 10), so this run did not check gp's fixes.
- The arms and Dual M9 were missing in the first screenshot and present afterwards, the same as at 13:05 and 13:32.

## Tests
The logger did not run the tests. gp's full run at 13:44 passed 329 / 329, read from the result file. It finished just before the boss fixes were committed.

## Media
- `game/shot_1.jpg`, `game/shot_2.jpg`: Zombies mode at stage 1. A third screenshot, the first one attempted, failed with an error from the Unity command (HTTP 400).
- `game/clip_140328.mp4`: 10 s of the same match. The logger checked four still frames, not the sound.
- UI: only the HUD, in the game shots. No other screens were captured.
- Blender: connected, but the viewport shows nothing, so no render was saved and the logger did not change it.

Left out of this commit, still on the PC:
- the unfinished Brood scripts listed above
- the untracked files in `log/dual_pistol_ingame/`, including gp's boss video (34 MB) and two other videos over the 20 MB limit
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)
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
| Scripts/Network | 10 | 967 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,567 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 7 | 1,801 |
| Tests | 36 | 4,412 |
| **Total** | **152** | **25,697** |

## Milestones still open (carried over)
- `lobby` (8): play between two separate PCs is untested.
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner
- **Backend errors after the hour:** it happened again at 14:03 today. Earlier cases were between 18:02 on 2026-12-25 and 08:02 on 2026-12-26. Please check the Cloud Code logs for `StartMatch` around those times. When it happens, match rewards are not saved.
- **Runner zombie (carried over):** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender (carried over):** to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier (carried over):** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup (carried over):** decide whether to keep or delete `Assets/_Recovery/`.
