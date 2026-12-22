# Battle Life log - 2026-12-22 21:04

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

A very short interval: the previous log was committed two minutes before this run started. No code has changed since then. The only new work is a set of weapon-view screenshots from another session.

## What changed since the previous log (2026-12-22 21:01)
- No commits and no uncommitted code changes.
- New, from another work session that was still running: `log/ads_fix/`, screenshots of the weapons held at the hip and aimed (all seven: pistol, SMG, shotgun, rifle, LMG, sniper, energy rifle). They appear to check the weapon position and red dot change to `ViewModel.cs` that was saved with the 21:01 log. In every aimed shot the red dot sits in the middle of the sight.

## Recap of the last 25 minutes (already in the 21:01 log)
`8532eab`, not re-tested by QA yet:
- Zombies need a clear line to hit the player, so no hits through walls.
- Zombies can reach cars, crates and barriers, and a blink onto a roof is refused in Zombies mode.
- The armory won't sell a gun the player already carries.
- Fire rate and jump height no longer depend on the frame rate.

## Tests
This log ran no tests, because the Editor was in Play Mode for another session.

Unity console at 21:04: 0 errors, 3 warnings, no compile failure.

**Worth checking:** the "Failed to create agent because it is not close enough to the NavMesh" warning from the 21:01 log is still appearing. It came up three more times at 21:03, in the Zombies session shown in the screenshots, after the zombie navigation fix was committed. The cause is not known yet.

## Media
- Game: `game/play_1.jpg` to `play_3.jpg`, Zombies stage 1 in first person with the Vanguard AR. `play_1` is at the hip and `play_3` is aimed.
- No clip: Play Mode was already running for another session, so this log only took screenshots and did not stop it.
- UI: the HUD is visible in the game shots. Other screens were not captured, for the same reason.
- Blender: connected, but the viewport showed only the empty grid, so no image was kept.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

## Code stats (C# files / lines, same as the previous log)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 781 |
| Scripts/Backend | 2 | 258 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,502 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,441 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 819 |
| Scripts/Player | 6 | 580 |
| Scripts/UI | 12 | 2,357 |
| Scripts/Weapons | 6 | 924 |
| Scripts/Zombies | 2 | 475 |
| Tests | 15 | 1,937 |
| **Total** | **115** | **18,228** |

## Milestones still open
- `lobby` (8): the fixes for the host leaving and pausing still need a re-test. Two separate PCs are untested.
- `qa` (6): the pass ran, but its fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet.

## Blocked / waiting
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
