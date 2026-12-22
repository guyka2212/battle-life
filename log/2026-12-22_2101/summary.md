# Battle Life log - 2026-12-22 21:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

Three major QA gameplay issues and three minor ones now have fixes in the code. QA has not re-tested them yet.

## What changed since the previous log (2026-12-22 20:32)

Committed by another work session, `8532eab`:
- **Zombies no longer hit through walls (gp-3).** A swing now needs a clear line to the player.
- **No more safe spots (gp-4).** Zombies can climb onto cars, crates and barriers. In Zombies mode, a blink onto a roof is refused and lands somewhere nearer that zombies can walk to.
- **No double purchase (gp-5).** The armory won't sell a gun you already carry, and shows it as OWNED.
- **Fire rate and jump height** no longer depend on the frame rate.
- **Crates** never hold the starter pistol.
- New test file `GameplayFixTests.cs` (9 tests).

In progress, saved in this log's commit (unfinished work from another session, not tested by this log):
- `ViewModel.cs`: rifle, LMG and sniper are held in a new position so the right hand moves out of the corner of the view. The sniper's red dot is smaller, so it doesn't cover a distant head.

## Tests
This log ran no tests, because the Editor was in Play Mode for another session. The commit message gives measured results for the fixes (for example 0 damage through QA's 0.2 m wall), but no overall test pass count.

Unity console at 21:02: 0 errors, 10 warnings, no compile failure.

**Worth checking:** the console history holds 91 warnings "Failed to create agent because it is not close enough to the NavMesh", between about 20:33 and 20:57. The one inspected came from `ZombieAI`. This log did not find the cause, or whether it happened in a test setup or a normal match. The zombie navigation was being changed in that period.

## Media
- Game: `game/play_1.jpg` to `play_3.jpg` show Zombies stage 1 in first person with the M9. The three are nearly identical: the player stands still and there are no zombies.
- No clip: Play Mode was already running for another session, so this log only took screenshots and did not stop it.
- UI: the HUD is visible in the game shots. Other screens were not captured, for the same reason.
- Blender: connected, but every object in the open scene is hidden, so the viewport capture was black and was not kept.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

## Code stats (C# files / lines, including uncommitted work)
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
- `lobby` (8): joining a party over Relay worked in QA. Fixes for the host leaving and the host pausing were saved with the 20:32 log and still need a re-test. Two separate PCs are untested.
- `qa` (6): the pass ran, but its fixes are not all finished or re-tested.
- `release` (2): no GitHub release yet.

## Blocked / waiting
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
