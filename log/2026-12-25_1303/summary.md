# Battle Life log - 2026-12-25 13:03

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log
No new project work. This run started about two minutes after the 13:01 log, and the only commit since the 12:32 log is the 13:01 log itself (`3a1cd5f`). No files under `Assets/`, `backend/`, `ProjectSettings/`, `Packages/` or `tools/` changed after 12:55. The latest real work is described in `../2026-12-25_1201/summary.md`.

## Seen in this run
- Unity is still in Play Mode on the same "You died" screen as in the earlier logs today (stage 1, 0 kills, total $1,690). Zombies are still moving behind the panel. This run only took screenshots and did not stop Play Mode.
- Blender: found why its views come out empty. Every model collection is hidden in the viewport (0 of 208 objects visible). The models are still in the file.

## Media
- UI: `ui/results_1.jpg` and `results_2.jpg`, the results screen.
- Game: no live gameplay to capture, so `game/` is empty.
- Clip: not recorded, because it would only show the same results screen.
- Blender: connected, but no render saved because everything is hidden. The open scene was not changed.

Left out of this commit, still on the PC (same as the previous log):
- `log/dual_pistol_ingame/`: `sniper_check/`, `shotgun_check/tp_1` to `tp_9`, `sniper_and_shotgun_pump.mp4`, `sniper_fp_then_tp_front_side.mp4` (large originals or long clips)
- `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Tests
Not run for this log. The last EditMode result noted in the logs is 301 passed, 0 failed at 07:29 today.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,480 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,606 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,756 |
| Scripts/Zombies | 2 | 482 |
| Tests | 33 | 3,974 |
| **Total** | **141** | **23,200** |

Recounted in this run; same as the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (carried over).

## Waiting on the owner
- **Play Mode:** if you are not using it, stop Play Mode in Unity. While it is on, the log can only take screenshots.
- **Blender:** to get renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **Backend 504 error** (carried over): please check the Cloud Code logs around 07:02 and 09:02 (local time) on 2026-12-25 for the `StartMatch` call.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there.
