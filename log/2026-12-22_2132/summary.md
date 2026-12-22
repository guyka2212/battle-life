# Battle Life log - 2026-12-22 21:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Players can now start Zombies with a gun they own from the Shop. Weapon views were polished, and a set of sound and settings fixes is being worked on. All 167 EditMode tests pass, including the tests for the unfinished work.

## What changed since the previous log (2026-12-22 21:04)
Committed:
- `a9971a1` **Zombies starting gun**: Zombies starts with the pistol plus one owned Shop gun, chosen in the Locker. With no choice made, it uses the most valuable owned gun. Offline, or without a profile, it is pistol only. Battle for Life stays pistol only.
- `a9971a1` **Zombie navigation warning**: the climbing navmesh now uses the right agent type. The "Failed to create agent" warning from the last two logs did not appear in this log's short Zombies run.
- `f73ffe3` **Weapon view**: smaller red dot on the sniper, right hand visible on rifle, LMG and sniper, and a soft light so hands are no longer black. Screenshots in `log/ads_fix/`.

In progress, saved in this log's commit (unfinished work from another session):
- Sound: the lobby gets an audio listener (it was silent), ambience follows the Effects slider, and panels click when they open and close.
- Settings: Reset Defaults picks graphics quality to suit the PC and keeps the current window mode.
- Controls: the grenade, melee, ping and chat keys are switched off until those features exist.
- Lobby: the leader's rifle shows the equipped weapon skin.
- New tests in `SettingsAudioFixTests.cs`.
- Blender scripts for a remake of the soldier and rifle models: `tools/blender_scripts/remake/`.
- `ProjectSettings/NavMeshAreas.asset` gained three agent types named "New Agent", "New Agent 1" and "New Agent 2". **Worth checking:** they look like leftovers.

## Tests
EditMode, run by this log on the code above: 167 passed, 0 failed. The sound changes were not checked by ear.

Unity console after the Zombies run: 0 errors, 0 warnings.

## Media
- Game: `game/zombies_1.jpg` to `zombies_3.jpg` and `game/clip_213319.mp4` (10 s). Zombies stage 1 with the pistol; the player stands still while zombies approach.
- UI: `ui/main_menu.jpg` and `ui/settings.jpg`. The HUD is visible in the game shots. Pause, results, update popup and debug overlay were not captured (the pause attempt failed because the Editor had moved to the main menu scene).
- Blender: connected, but the viewport showed only the empty grid, so no image was kept.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

## Notes
- The test run removed four tracked files (`Assets/Resources/PerformanceTestRun*`). This log restored them.
- The Editor was left on the MainMenu scene; it was on Zombies_Graybox when this log started.

## Code stats (C# files / lines)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,521 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,441 |
| Scripts/Lobby | 2 | 768 |
| Scripts/Network | 8 | 830 |
| Scripts/Player | 6 | 580 |
| Scripts/UI | 12 | 2,369 |
| Scripts/Weapons | 7 | 1,028 |
| Scripts/Zombies | 2 | 482 |
| Tests | 18 | 2,105 |
| **Total** | **119** | **18,615** |

Up 387 lines and 4 files since the 21:04 log.

## Milestones still open
- `lobby` (8): the fixes for the host leaving and pausing still need a re-test. Two separate PCs are untested.
- `qa` (6): the pass ran, but its fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet.

## Blocked / waiting
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
