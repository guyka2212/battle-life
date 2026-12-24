# Battle Life log - 2026-12-24 17:07

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-24 17:01)
This run started about a minute after the previous log was committed, so little is new. There are no new commits.

Work in progress from other sessions, saved in this log's commit:
- **New soldier model and pistol animations are now in the game project:** two-handed pistol idle, fire (left and right), walk, run, crouch and roll clips. The model file was also replaced.
- **Dual pistols switch on in two steps:** other players' bodies can hold two pistols as soon as the soldier clips are in. The first-person view, weapon name and shop preview stay on one pistol until the first-person arms support a second one.
- **Left glove and shadow fixes:** the open/closed glove switch no longer clashes with the skin system, and each glove uses its own simpler shadow mesh.
- **New tests** for the dual pistol switch and the glove shadows.
- **Walker zombie:** the draft model was exported again (staging, not in the game). A new Blender script checks the soldier's elbows and arm clearance.

## Tests
This log ran no tests. Unity compiled the changed scripts without errors, but the new tests and the new pistol animations have not been checked here.

## Unity
- This log opened Zombies mode, played it for under a minute with nobody at the controls, then stopped and reopened the Battle for Life scene that was open before.
- The screenshots and clip show live gameplay in stage 1: full health, 9 zombies closing in on the minimap.
- They were taken before the new soldier model was imported, so they do not show it.
- The player was still alive in the last screenshot, and no results screen was seen.
- The console showed 0 errors.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, `game/clip_170751.mp4` (10 s, 1.4 MB).
- UI: the HUD is visible in the game shots. The other screens were not captured.
- Blender: connected, but the open scene's viewport was empty, so there is no render. The latest zombie pictures are in the previous log.

Left out of this commit, still on the PC:
- Full-size zombie renders in `log/blender/remake/zombies/` (32 MB)
- `log/2026-12-16_2100/` (old screenshots over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset`: background shader compiling is switched off, which may be temporary

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,435 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,594 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 605 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,576 |
| Scripts/Zombies | 2 | 482 |
| Tests | 28 | 3,546 |
| **Total** | **136** | **22,531** |

93 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): rewards were saved in the previous log's run, but the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
