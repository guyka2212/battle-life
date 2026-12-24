# Battle Life log - 2026-12-24 16:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This run started only 3 minutes after the previous log (16:01), so it covers a short period. Another session was changing the game code while this log ran.

## What changed since the previous log (2026-12-24 16:01)
Committed:
- **Rifle animation review pictures** (`969efd1`): 8 new check images for the soldier clips with the rifle held higher. Pictures only.

Work in progress from the other session, saved in this log's commit. It compiles, but the descriptions below come from reading the code; none of it was tested here:
- **Lighter rifles at a distance:** other players and bots switch to the simpler rifle models when far away. The two models are now imported into Unity and linked.
- **Shell casings:** casings now leave from the gun's real ejection port. Long guns throw them left and up, pistols outward. In first person they are thrown more gently so they do not cross the view.
- **Dual M9 pistols:** the automatic switch now also waits for the first-person arms to have a left-hand gun position, so the game never shows "dual" with one gun on screen. Dual pistols are still off by default.
- **Walk and run speeds:** the asset builder now measures the pistol and SMG clips instead of borrowing the rifle's speed.

## Tests
Not run by this log. The C# changes above are untested here.

## Unity
- Zombies mode ran twice: stage 1, 9 hostiles, health 100, $500, M9 with 12 rounds. Nobody was controlling the player, so no shooting was tested.
- **First run:** the other session's code change made Unity recompile in the middle of play. That broke the clip and led to 620 errors in the console (the 100 checked were all missing references, in `HudOverlay.cs:62` and `FxPools.cs:443`). The three screenshots are from this run, before the recompile.
- **Second run:** 0 errors, 2 warnings ("Deleting invalid font reference"). The clip is from this run.
- `BattleForLife_Graybox`, which was open before, was reopened with nothing unsaved. That mode was not played.
- Seen in the shots: the first-person forearms still look like cut-off tubes close to the camera.

## Media
- Game: `game/shot_1.jpg`, `game/shot_2.jpg`, `game/shot_3.jpg`, and the 10-second clip `game/clip_160807.mp4`.
- UI: the zombies HUD is visible in the game shots. The other screens were not captured.
- Blender: connected, but the viewport and a close-up of the outpost building both came out blank. No render was saved.

Left out of this commit, still on the PC because the images are mostly over the 1 MB limit:
- `log/dual_pistol_ingame/` (small copies are in the 16:01 log)
- `log/2026-12-16_2100/` (old screenshots)

Also left out: `Tests/EditMode/EjectionAndLodTests.cs`, a new test file the other session was still writing when this log was committed. It is not in the stats below.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,352 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,590 |
| Scripts/Fx | 13 | 2,560 |
| Scripts/Lobby | 2 | 788 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 605 |
| Scripts/UI | 16 | 3,550 |
| Scripts/Weapons | 9 | 1,553 |
| Scripts/Zombies | 2 | 482 |
| Tests | 24 | 3,297 |
| **Total** | **132** | **22,168** |

101 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): please check the Cloud Code logs for the `StartMatch` call. Match rewards are not saved when it happens.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
