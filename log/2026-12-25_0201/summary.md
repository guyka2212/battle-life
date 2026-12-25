# Battle Life log - 2026-12-25 02:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-24 22:32, about 3.5 hours ago)
**Finished and committed (2 commits, both in the last 25 minutes):**
- **New first-person arms are in the game** (`3456173`). Two pistols now show in first person, with the left and right guns firing in turn, both magazines changed in the reload, and new animations for drawing and aiming. Damage, fire rate and ammo are unchanged.
- **Camera cut fixed:** the camera now starts drawing at 1 cm instead of 5 cm, so it should no longer cut into the guns and forearm at wide views. The commit reports no visible change to distant surfaces, shadows or fog.
- 7 new tests cover the first-person arms (`FpArmsTests.cs`).
- **Soldier's SMG animations** (`bbff415`): work in progress, Blender scripts only.

**In progress (was uncommitted, saved in this log's commit):**
- **The new pistol is being put into the game:** model, two lower-detail versions, 9 skins and textures.
- `WeaponViews.cs`, `CharacterAnimator.cs`, `LobbyAssetBuilder.cs`: use the lower-detail pistols for other players' guns, on both guns of the pair.
- Blender: more SMG roll animation work, an SMG aim check, and a new script for checking how the soldier holds the SMG (`smg_held.py`).

## Tests
This log ran no tests, so the in-progress code above and the 7 new tests have not been checked by this run. The Editor was in Play Mode and not compiling when checked.

## Media
- Game: `game/play_1.jpg` and `play_2.jpg` show the Battle for Life results screen (#16 of 16), with the new arms partly visible behind it. The two shots are nearly the same.
- Clip: not recorded. Play Mode was already in use when this run started, so it was left alone and not stopped.
- UI: the results screen is visible in the game shots. Other screens were not captured.
- Blender: connected, but the view of the open scene was empty, so there is no render.

Left out of this commit, still on the PC:
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `log/dual_pistol_ingame/pistol_check/`: new pistol check screenshots made at 01:58, most of them over 1 MB
- `ProjectSettings/EditorSettings.asset`: left out as in the last logs, may be a temporary setting (async shader compilation turned off)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,451 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,603 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,659 |
| Scripts/Zombies | 2 | 482 |
| Tests | 29 | 3,640 |
| **Total** | **137** | **22,737** |

92 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
