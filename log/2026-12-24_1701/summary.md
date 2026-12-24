# Battle Life log - 2026-12-24 17:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-24 16:32)
Committed:
- **Gun grip and dual pistol animations** (`96c7b2a`): the soldier's right glove now closes on the rifle, SMG and pistol grips, and the dual pistol clips are finished in Blender.
- **Closed left glove for the second pistol** (`d7646d7`): a separate glove model. It is waiting in the staging folder, not in the game yet.
- **Aiming while moving, lobby speeds, glove switch** (`3e089b6`): most of the aiming code was already in the last log. New here: the lobby soldiers take their walk and run speeds from the animation data, and the game can swap to the closed left glove once the new soldier model is imported.
- **New Walker zombie draft** (`b46aeeb`): 36 separate parts, 3 detail levels, and normal, toxic and drowned versions. Staging only, not in the game yet.

Work in progress from other sessions, saved in this log's commit:
- **First-person arms:** Blender scripts for dual pistols in first person, a new inner forearm plate, and clips exported at 60 fps.
- **Walker zombie:** a small fix to the torn trouser knee when the leg bends.

## Tests
This log ran no tests. The latest saved Unity result (16:54, from another session) is 263 of 263 passed.

## Unity
- This log opened Zombies mode, played it for under a minute with nobody at the controls, then stopped and reopened the Battle for Life scene that was open before.
- The idle player died in stage 1 before the first screenshot, so the screenshots and the clip show the "YOU DIED" results screen, not normal gameplay.
- **Match rewards worked this time:** the results screen went from "Sending results to the server..." to "+$60 +6 FIGHT PASS XP, Total money: $1,210". This is one success, so it does not prove the earlier 504 error is gone.
- **Side effect:** that $60 and 6 XP came from this automatic run and were added to the account signed in on this PC.
- The console showed 0 errors.

## Media
- Game: `game/zombies_death_screen.jpg`, `game/clip_170439.mp4` (10 s, 1.3 MB).
- UI: `ui/results_screen_rewards.jpg`. The other screens were not captured.
- Blender: connected, but the open scene's viewport was empty, so this log rendered nothing. `blender/` holds 18 smaller copies of renders the modeling work made. Five of the zombie pictures date from 16:29 and also appear in the previous log.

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
| Scripts/Characters | 5 | 1,427 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,594 |
| Scripts/Fx | 13 | 2,561 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 605 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,553 |
| Scripts/Zombies | 2 | 482 |
| Tests | 27 | 3,485 |
| **Total** | **135** | **22,438** |

85 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): rewards were saved in this run, but the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
