# Battle Life log - 2026-12-26 13:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (13:01)
Nothing new. This run started about four minutes after the previous one. There are no new commits apart from that log, and no game, backend or Blender script file has changed since 10:34. The work from this morning is described in [the 13:01 log](../2026-12-26_1301/summary.md).

**Still in progress, not committed** (carried over from 13:01):
- **Colossus boss fight (gp):** Unity has still not compiled this code. The new script files have no `.meta` files and the game code was last built at 17:21 on 2026-12-25. It is untested and was not part of the match below.
- **Brood zombie (md):** build script changes.
- **Building corner pillar (md):** a small fix to the script and model.

## Unity check
- Zombies mode ran for about 30 seconds with nobody playing. The player died in stage 1.
- The arms and Dual M9 were missing in the first screenshot, about 10 s after Play Mode was started. They were there in the clip and the second screenshot. In the 13:01 run they were visible from the first screenshot.
- **Match rewards not confirmed this time:** the results screen still said "Sending results to the server..." in the last screenshot, and the logger stopped Play Mode right after it. This is not evidence of a fault. Rewards did arrive in the 13:01 run.
- No console errors, only the usual "Deleting invalid font reference" warning.

## Tests
The logger did not run the tests. The latest result on record is gp's 318 / 318 in `7d349dc`, from before the boss code.

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start, no arms visible yet.
- `game/clip_130627.mp4`: 10 s of the same match, with an audio track. Nobody is playing. The logger checked five still frames, not the sound.
- `game/shot_2.jpg`: after the clip, a zombie close to the player.
- `game/shot_3.jpg`: the "You died" results screen, rewards still being sent.
- UI: only the HUD and the results screen, in the game shots. No other screens were captured.
- Blender: connected, but nothing is visible in the scene, so no render was saved and the logger did not change it.

Left out of this commit, still on the PC (same as at 13:01):
- the unfinished boss code and Colossus files, the Brood scripts and the corner pillar fix
- `log/2026-12-26_1032/` (pictures from an unfinished run)
- `log/dual_pistol_ingame/`: the untracked full-size originals and long videos
- `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines, including the uncommitted boss code, unchanged since 13:01)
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
| Scripts/Network | 10 | 966 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,567 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 7 | 1,757 |
| Tests | 35 | 4,248 |
| **Total** | **151** | **25,488** |

## Milestones still open (carried over)
- `lobby` (8): play between two separate PCs is untested.
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend errors after the hour:** they happened several times between 18:02 on 2026-12-25 and 08:02 on 2026-12-26. Please check the Cloud Code logs for `StartMatch` around those times. When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender:** to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
