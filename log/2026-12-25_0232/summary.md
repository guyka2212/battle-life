# Battle Life log - 2026-12-25 02:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## What changed since the previous log (2026-12-25 02:04)
**In the game (`b6ee3a4`):**
- The third-person soldier has the new SMG animations, including crouch and roll.
- The shotgun now uses the rifle animations, with the left hand on the pump.
- The gun kicks once per shot. Before, the shotgun, sniper and energy gun kicked three times.
- The first-person arms and guns are hidden while the player is dead, and come back on revive or respawn.

**Made, but not in the game yet:**
- New wrists for the soldier that bend without a visible ball, and pistols held slightly higher and further forward (`b480378`).
- Dual-pistol icons: the base look and nine skins (`7356265`).
- Review sheets for the SMG set, the wrists, the pistol hold and the icons (`9bffcc1`, `0fa033b`). The commits do not say whether the work was approved.

**Video:** a 26 s first-person video of the dual pistols and then the rifle (`04e8b79`, `log/dual_pistol_ingame/fp_dual_pistols_then_rifle.mp4`).

**In progress:** two Blender scripts for a remade shotgun model (`shotgun_parts.py`, `shotgun_clay.py`), last saved at 02:30. This log commits them as they were, unfinished.

## Tests
All 288 EditMode tests passed at 02:23. The development work ran them, not this log; the result was read from Unity's results file. The commit adds new tests in `SmgShotgunSetTests.cs`.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg`, Zombies stage 1 with the dual pistols.
- Clip: `game/clip_023325.mp4` (10 s, Zombies stage 1). Nobody is controlling the player.
- UI: the HUD is visible in the game shots. Other screens were not captured.
- Blender: connected, but the open view and a test view of the soldier both came out empty, so there is no new render. `blender/pistol_dual_icons.jpg` and `blender/pistol_hold_old_above_new.jpg` are copies of images committed in this period.

This log used Play Mode in the Zombies scene, which was already open, and stopped it afterwards. No scene had unsaved changes.

Left out of this commit, still on the PC (same as the last log):
- `log/2026-12-16_2100/` (old screenshots, over the 1 MB limit)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,470 |
| Scripts/Core | 15 | 1,522 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,603 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 789 |
| Scripts/Network | 9 | 878 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,551 |
| Scripts/Weapons | 9 | 1,667 |
| Scripts/Zombies | 2 | 482 |
| Tests | 31 | 3,762 |
| **Total** | **139** | **22,886** |

84 more lines than the previous log.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over from earlier logs).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (checked in this run).

## Waiting on the owner (carried over, not rechecked unless noted)
- **Backend 504 error** (last seen 2026-12-24 at 12:02): the cause is not known. If it returns, please check the Cloud Code logs for the `StartMatch` call.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`. It is still there (checked in this run).
