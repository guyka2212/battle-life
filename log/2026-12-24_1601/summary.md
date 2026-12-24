# Battle Life log - 2026-12-24 16:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

A quiet period: the previous log was 2 h 29 min ago, and since then there has been one commit and one small uncommitted edit. No game code changed.

## What changed since the previous log (2026-12-24 13:32)
Committed:
- **Lighter rifle models** (`d386d07`): two simpler versions of the assault rifle for viewing at a distance (6,000 and 2,000 triangles, per the commit message), with the script that makes them and a comparison image. They are in the Blender scripts folder and are not imported into Unity yet.

Uncommitted work in progress, included in this log's commit (described from the code, not seen in Blender):
- **Zombie Walker build script:** keeps the inside of the trousers and the leg around the left knee, so the torn knee should not show a gap when the leg bends. The body also gets a slightly larger triangle budget (1,800 to 1,850).

New pictures from another session (taken 13:35, just after the previous log):
- **Dual M9 pistols** seen on the soldier in the game, one in each hand: standing, walking, crouching and firing. By default this stays off until the left-hand firing animation is delivered, so normal play still shows one pistol.
- **Rifle soldier** standing, and crouched while not moving.

## Tests
Not run by this log. No C# files changed since the previous log.

## Unity
- The Editor was idle with nothing unsaved. This log opened `Zombies_Graybox`, played it for about 30 seconds, stopped, and reopened `BattleForLife_Graybox`, which was open before.
- Zombies mode ran: stage 1, 9 hostiles, health 100, $500, M9 with 12 rounds. Nobody was controlling the player, so no shooting was tested.
- Console: 0 errors and 0 warnings during the run. The previous log saw about 590 errors in Battle for Life; that mode was not run this time, so they are not confirmed fixed.
- Seen in the shots: the first-person forearms look like cut-off tubes with open ends close to the camera. New first-person arms are in progress (`17d5ad6`).

## Media
- Game: `game/shot_1.jpg`, `game/shot_2.jpg`, `game/shot_3.jpg`, and the 10-second clip `game/clip_160244.mp4`.
- Dual pistol and crouch pictures: `game/dual_pistol/` (small JPG copies).
- UI: the zombies HUD is visible in the game shots. The other screens were not captured.
- Blender: connected, but the viewport is empty and a close-up of the soldier also came out blank. No render was saved.

Left out of this commit, still on the PC because the images are mostly over the 1 MB limit:
- `log/dual_pistol_ingame/` (full-size originals of the pictures above)
- `log/2026-12-16_2100/` (old screenshots)

The four `PerformanceTestRun*` files that were missing from `Assets/Resources/` in the previous log are back and match the repo.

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

Unchanged since the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): please check the Cloud Code logs for the `StartMatch` call. Match rewards are not saved when it happens.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
