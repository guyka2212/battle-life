# Battle Life log - 2026-12-24 16:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-24 16:04)
Committed:
- **Dual M9 pistols, crouch, shell casings, lighter distant rifles** (`1d97d06`): this commit adds tests, clip speeds and captures; most of the code was already in the last two logs. Dual pistols stay off until the art is ready. Holding Ctrl while standing still now crouches. The commit reports 256 of 256 tests passing.
- **First-person shell casings** (`bc5d268`): they now leave low and backwards. The commit says none crosses the sight, measured in Play Mode.
- **Soldier animation speed** (`563b6b4`): the clips played at half speed in Unity, so they are now exported at 60 fps. The export stops if a clip has the wrong length.
- **Dual pistol animations** (`8e337f1`): work in progress, not in the game yet.

Work in progress from other sessions, saved in this log's commit:
- **Aiming while moving:** when a character fires while walking or running, the body now turns so the rifle points where they aim. Visual only: shots land where they did before.
- **Soldier clips in Unity:** the new export is imported, and the rifle set now has its own crouch idle, crouch walk and roll clips.
- **Gun grip:** Blender scripts that seat rifles and SMGs properly in the right hand.

Work in progress, only the pictures are in this commit:
- **New Walker zombie:** a much more detailed draft with torn clothes, plus toxic and drowned versions. It is not in the game yet.

## Tests
This log ran no tests. The latest saved Unity result (16:28, from another session) covers only the 5 new aiming tests: 5 passed.

## Unity
- The Editor was already in Play Mode, so this log only took screenshots and left it running. No clip was recorded.
- The shots show Battle for Life mode with a crouching third-person soldier: 13 alive, 13 teams, 0 kills. Health reads 100000, which looks like a test setting.
- Seen in the shots: with that value, the large health number overlaps the small maximum next to it.
- The console showed 0 errors and 0 warnings when checked at 16:33. It may have been cleared earlier.
- Zombies mode was not opened.

## Media
- Game: `game/shot_1.jpg`, `game/shot_2.jpg`, `game/shot_3.jpg`.
- UI: the Battle for Life HUD is visible in the game shots. The other screens were not captured.
- Blender: connected, but the open scene's viewport was empty, so nothing was rendered by this log. `blender/` holds 15 smaller copies of zombie renders the modeling work made between 16:21 and 16:29.

Left out of this commit, still on the PC:
- `tools/blender_scripts/remake/draft_zombies/` (32 MB of draft model files) and the full-size renders in `log/blender/remake/zombies/`
- `log/2026-12-16_2100/` (old screenshots over the 1 MB limit)
- Four deleted `Assets/Resources/PerformanceTestRun*` files: a QA build removed the same files on 2026-12-22 and they were restored then
- `ProjectSettings/EditorSettings.asset`: background shader compiling was switched off, which may be temporary

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,391 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,590 |
| Scripts/Fx | 13 | 2,561 |
| Scripts/Lobby | 2 | 788 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 605 |
| Scripts/UI | 16 | 3,550 |
| Scripts/Weapons | 9 | 1,553 |
| Scripts/Zombies | 2 | 482 |
| Tests | 26 | 3,442 |
| **Total** | **134** | **22,353** |

185 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): please check the Cloud Code logs for the `StartMatch` call. Match rewards are not saved when it happens.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
