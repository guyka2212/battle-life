# Battle Life log - 2026-12-22 17:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

**New since the previous log: floating damage numbers and a calmer "you are hurt" screen edge.** This work is still in progress in another session, and this commit saves it as it stands.

## What changed since the previous log (2026-12-22 17:03)
- Commits: none. The changes below were uncommitted and go in with this log.
- **Damage numbers** (`Fx/DamageNumbers.cs`): numbers pop up over what you hit, with bigger styles for head shots and kills. Quick hits on one target add up into one number. In online play the host confirms the damage to the player who dealt it (`NetHealth`, `NetPlayer`, `WeaponFire`).
- **Settings**: a "Damage numbers" switch, on by default.
- **Hurt overlay** (`Fx/HurtOverlay.cs`): the red flash stays at the screen edges and no longer builds up when many zombies hit at once. Low health still pulses.
- **Dev tools**: `Debug/CombatShowcase.cs` plays scripted close-combat runs for recording, and flash lights have an on/off switch for comparisons.
- **Tests**: new `DamageNumbersTests.cs`. The last EditMode run on this PC (17:13, not started by this log) passed 132 of 132. `FxPools.cs` was edited after that run, at 17:24. The Editor was not compiling and could enter Play Mode afterwards.
- Not verified: damage numbers between two machines.
- Milestones: none flipped.

## Media
- Game: `game/shot_1.jpg`, from a scripted test run already going in the Editor (health is set to 100000 for the test). Later shots showed only empty sky because the run was ending, so they were dropped.
- No clip: the Editor was in use by the other session, so this log did not start or stop Play Mode.
- UI: only the in-game HUD, visible in the game shot. The Settings screen with the new switch was not captured.
- Blender: `blender/SK_Zombie_Tank_Rig.jpg` and `blender/SM_Kit_WallWindow_4m.jpg`, rendered in a separate background Blender from the saved .blend (last saved 2026-12-21, so not new art). They came out dark, and the framing cuts off the tank's head and feet. The file was not changed.

Left out of this commit, still on the PC: `log/damage_numbers/` (test recordings still being made), `log/audio_vfx/audio_vfx_showcase.mp4` (34 MB), `log/audio_vfx/audio_vfx_showcase_small.mp4` (6 MB), `log/audio_vfx/showcase_tiles.png` (3 MB) and `log/2026-12-16_2100/` (3.7 MB).

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 781 |
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 796 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,470 |
| Scripts/Debug | 4 | 1,152 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,429 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 692 |
| Scripts/Player | 6 | 567 |
| Scripts/UI | 12 | 2,332 |
| Scripts/Weapons | 6 | 905 |
| Scripts/Zombies | 2 | 352 |
| Tests | 12 | 1,672 |
| **Total** | **112** | **17,583** |

## Milestones still open
- `lobby` (8), `qa` (6), `release` (2).

## Blocked / waiting
- Lobby: online play over Relay still needs a test.
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked live in this run.
