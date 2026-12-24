# Battle Life log - 2026-12-24 13:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Since the last log, the game gained support for real crouch and roll animations, and work started on carrying the M9 as a pair of pistols. Other sessions were still working during this log, so this commit contains unfinished work.

## What changed since the previous log (2026-12-24 13:04)
Committed:
- **Rifle soldier animations** (`5c2d93f`, `a6d4352`, review frames in `6f0c28e`): the gun is held at chest height in idle, walk and crouch. Elbows, the running knee and the stock position were corrected, and the gun cuts into the body less during the roll (31 mm down to 5 mm, per the commit message). A new old/new comparison video is in `log/blender/remake/anims/`.
- **Crouch and roll clips in the game** (`55234b2`): characters can play proper crouch and roll clips, with the old poses kept as a fallback. Other players can see your roll, and walking backwards plays the run in reverse. Includes a new test file and in-game rifle captures.
- **New first-person arms** (`17d5ad6`): the Blender scripts are in. The commit says the build has not been run yet.

Uncommitted work in progress, included in this log's commit (described from the code, not seen in the game):
- **Dual M9 pistols:** one gun in each hand, with shots alternating right and left. Damage, fire rate and the 12 shared rounds stay the same as the single M9. It stays switched off until the left-hand firing animation is delivered, so the game still shows one pistol.
- **Crouching while standing still:** holding Ctrl without moving now lowers the body and its hitbox too.
- **Zombie Walker scripts:** the shirt should no longer turn inside out under the arms, hair in the low-detail models is cleaner, and there are two new check scripts.

The remade rifle clips are still only in the Blender scripts folder. The Unity animation file dates from 2026-12-16.

## Tests
Not run by this log. The latest saved result, from 13:30 today, is 11 of 11 passed, but it covers only the new dual pistol and crouch tests. The last full run noted in these logs was 225 of 225 at 12:29, before these code changes.

## Unity
- The Editor was already in Play Mode, so this log only took screenshots and left it running. No clip was recorded.
- Battle for Life was running: 16 alive, 16 teams, health 100, M9 pistol, grace period counting down.
- **Console errors:** about 590 and rising while this log ran. Only one recent error was read: a missing-object error from a temporary script run inside the Editor (`eval.cs:42`), not from the game's own code. The rest were not checked.

## Media
- Game: `game/shot_1.jpg`, `game/shot_2.jpg`, `game/shot_3.jpg`.
- UI: the HUD is visible in the game shots. No other screens were opened, because the Editor was in use.
- Blender: connected, but the viewport was empty. No render was saved.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.
- Four deleted `PerformanceTestRun*` files in `Assets/Resources/`. A QA build removed them once before and they were restored on 2026-12-22 (`2db0045`), so the deletion was not committed.

`log/rifle_ingame/` (74 MB, left out last time) is now in the repo through `55234b2`. Most of its images are over the 1 MB limit.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,322 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,580 |
| Scripts/Fx | 13 | 2,518 |
| Scripts/Lobby | 2 | 788 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 605 |
| Scripts/UI | 16 | 3,550 |
| Scripts/Weapons | 9 | 1,534 |
| Scripts/Zombies | 2 | 482 |
| Tests | 24 | 3,297 |
| **Total** | **132** | **22,067** |

Up 3 files and 1,036 lines since the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): please check the Cloud Code logs for the `StartMatch` call. Match rewards are not saved when it happens.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there.
