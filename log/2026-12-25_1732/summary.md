# Battle Life log - 2026-12-25 17:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (17:02)

**In the Unity project (gp, the programmer).** Not committed by gp yet, so it is saved with this log as a snapshot:
- **Remade LMG, energy rifle and SMG** are in the game, with lighter versions for distance and new skins and shop icons (Arctic Camo, Carbon Weave, Ember Wasp, Neon Pulse, Riftline, Tiger Stripe).
- **Reloads:** each of these guns can now use its own first-person reload, and the LMG's top cover opens during its reload.
- **Remade Walker zombie:** new model, textures and walk, plus its own idle, attack swing and hit flinch. Its damage now lands when the claw does, not instantly.
- **Zombie head hit areas** are now measured from each model.
- 14 new tests cover this work (`RemadeGunsAndWalkerTests.cs`).

**Committed:**
- **Giant boss "Colossus"** (mt, the model tester, `dff322a`): review sheets added in `log/blender/remake/review/colossus_*.jpg`. Result: the shoulder weights need a fix.
- **Runner zombie remake** (md, the modeler, `6f8b586`): build, paint, animation and preview scripts, marked work in progress.

**In progress by md:** Colossus build, rig and animation scripts. They were still being edited during this run and are saved as they were, not run or tested by the logger.

## Tests
EditMode: **317 passed, 0 failed** at 17:21 today (read from Unity's results file, not run by the logger). The earlier figure was 301.

## Media
- `game/shot_1.jpg` to `shot_3.jpg`: Zombies mode, stage 2, taken in this run. Remade Walkers attack the player and health drops from 100 to 28.
- `game/gp_*.jpg`: smaller copies of gp's check shots from 17:15 to 17:31 (reloads, third-person guns, main menu).
- `game/gp_walker_clip.mp4`, `game/gp_reloads_clip.mp4`: the first 14 s of gp's own recordings from 17:28 and 17:29, made smaller.
- New clip by the logger: not recorded. Another session entered Play Mode while this run was starting, so the logger only took screenshots and did not stop it.
- UI: no separate captures. The HUD is in the game shots and the main menu is in `game/gp_lobby_diorama_1.jpg`.
- Blender: connected, but its viewport shows an empty grid, so there is no render.

Left out of this commit, still on the PC:
- `log/dual_pistol_ingame/`: full-size originals in `remade_guns_check/` and `sniper_check/`, `shotgun_check/tp_1` to `tp_9`, and four full-length videos
- `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)
- `claw_short.cs` in the project root (an empty file)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,582 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,696 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 9 | 882 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,843 |
| Scripts/Zombies | 2 | 525 |
| Tests | 34 | 4,212 |
| **Total** | **142** | **23,798** |

That is 1 file and 598 lines more than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (carried over).

## Waiting on the owner
- **Blender:** to get renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **Backend 504 error** (carried over): please check the Cloud Code logs around 07:02 and 09:02 (local time) on 2026-12-25 for the `StartMatch` call.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
