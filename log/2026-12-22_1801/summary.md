# Battle Life log - 2026-12-22 18:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

**New since the previous log: the damage numbers are finished off, and the yellow screen washout is fixed.**

## What changed since the previous log (2026-12-22 17:32)
- `4f2237f` **Yellow washout fix**: the low sun bloomed over the whole picture whenever the view turned toward it. Bloom scatter went from 0.7 to 0.3 (`Core/EnvironmentLighting.cs`). Before/after: [washout_before_after.png](../damage_numbers/washout_before_after.png).
- `4f2237f` **Damage numbers stay on screen** and below the top HUD bar. It also adds showcase clips, for example [damage_numbers_small.mp4](../damage_numbers/damage_numbers_small.mp4).
- `0d57492` **Damage numbers keep clear** of the stage banner, the minimap and the kill feed.
- **Tests**: the last EditMode run on this PC (17:53, after both commits, not started by this log) passed 134 of 134.
- Not verified: damage numbers between two machines.
- No uncommitted code changes. Milestones: none flipped.

## Media
- Game: `game/shot_1.jpg` to `shot_3.jpg`, zombies mode, stage 1. The sun is in view and the scene stays readable. No damage numbers are visible in these shots.
- No clip: Play Mode was already running, so this log only took screenshots and did not start or stop it.
- UI: no separate captures; the HUD is visible in the game shots.
- Blender: `blender/SK_Player_Soldier.jpg`, rendered in a separate background Blender from the saved .blend (last saved 2026-12-21, so not new art). The file was not changed.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, 3.7 MB, over the 1 MB per image limit).

Size note: `4f2237f` added two clips over the 20 MB log limit: `log/audio_vfx/audio_vfx_showcase.mp4` (35 MB) and `log/damage_numbers/damage_numbers.mp4` (25 MB). Smaller versions of both are in the repo too.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 781 |
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 796 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,473 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,441 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 692 |
| Scripts/Player | 6 | 567 |
| Scripts/UI | 12 | 2,332 |
| Scripts/Weapons | 6 | 905 |
| Scripts/Zombies | 2 | 352 |
| Tests | 12 | 1,690 |
| **Total** | **112** | **17,621** |

## Milestones still open
- `lobby` (8), `qa` (6), `release` (2).

## Blocked / waiting
- Lobby: online play over Relay still needs a test.
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked live in this run.
