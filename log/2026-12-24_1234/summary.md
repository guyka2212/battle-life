# Battle Life log - 2026-12-24 12:34

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

The new assault rifle, with 9 textured skins, is being put into the game right now. Soldier shadow, grip and blood-decal fixes were also committed. Another Claude session was still working on this during the log, so this commit contains unfinished work.

## What changed since the previous log (2026-12-24 12:04)
Committed (`9a8d124`, 12:29), as described by its commit message:
- First person: the player's shadow now uses the lighter LOD1 body.
- Lobby: the soldier's left hand is placed on the weapon grip.
- Blood decals: fix for the soldier's boot turning red.
- New team-colour capture, and new tests in `SoldierPolishTests.cs`.

Not committed before this log, and included in it as work in progress:
- **New assault rifle:** new model, normal and mask maps, and 9 skins (Gunmetal, Arctic Camo, Carbon Weave, Ember Wasp, Neon Cyan, Neon Pulse, Riftline, Spartan, Tiger Stripe). The weapon and skin lists were rebuilt to use them.
- **Soldier model:** re-exported at 12:31.
- **Blender scripts:** new soldier animation scripts and new zombie scripts (skin, head, clothes, hair).

## Tests
Not run by this log, because the other session was using the Editor. The new rifle and `SoldierPolishTests.cs` have not been checked by this log. The last full run in the logs, on 2026-12-23 at 23:09, passed 221 of 221.

## Unity
- The Editor was already in Play Mode, started by the other session, so this log only took screenshots and did not start or stop anything.
- Battle for Life mode was running: 16 alive, 16 teams, 0 kills, 100 of 100 health, holding the M9 pistol. The new rifle is not visible in the shots.
- **Backend 504 error:** no conclusion this time. Zombies mode was not run.

## Media
- Game: `game/shot_1.jpg`, `game/shot_2.jpg`, `game/shot_3.jpg`. No clip, because the Editor was in use.
- UI: the HUD is visible in the game shots. No other screens were opened.
- Blender: connected, and the file has models in it, but none are visible and there is no active camera. No render was saved.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/`: old screenshots over the 1 MB limit.
- `Assets/_Recovery/`: a Unity backup, ignored by git on this PC.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,081 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,541 |
| Scripts/Fx | 13 | 2,511 |
| Scripts/Lobby | 2 | 780 |
| Scripts/Network | 9 | 872 |
| Scripts/Player | 6 | 598 |
| Scripts/UI | 16 | 3,543 |
| Scripts/Weapons | 8 | 1,342 |
| Scripts/Zombies | 2 | 482 |
| Tests | 22 | 2,758 |
| **Total** | **129** | **21,021** |

One more file and 139 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner
- **Backend 504 error** (last seen 2026-12-24 at 12:02): please check the Cloud Code logs for the `StartMatch` call. Match rewards are not saved when it happens.
- **New soldier** (carried over, not rechecked): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there.
