# Battle Life log - 2026-12-22 20:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

The QA milestone pass is finished. Its verdict is **not ready**: 1 blocker, 14 major and 20 minor issues. The blocker is already fixed in code, and work on the multiplayer issues is in progress.

## What changed since the previous log (2026-12-22 20:05)

Committed by the other work sessions:
- `c57d8ed` **QA report**: `log/qa/2026-12-22/report.md`. In that pass, 134 EditMode tests passed and 0 failed.
- `76f30ef` **Blocker fix (gp-1)**: controls did nothing after starting a match from the menu. Input is now reset on every scene load. New tests in `MatchInputTests.cs`.
- `9e05b49` **Weapon sights (md-1, md-2)**: the Sniper scope was an opaque disc and is now see-through with a fine reticle. The LMG carry handle now sits below the sight line.
- `dbf8260` **Forced Preview mode** for development, so testing does not create live player records.
- `2db0045` Restored test-run info files. The QA build had removed them, and the 20:01 log had committed that deletion.

In progress, saved in this log's commit (unfinished work from another session, not tested by this log):
- When the host leaves, the client returns to the menu with a message (gp-6).
- The host's pause no longer freezes a networked match (gp-7).
- A party counts as one squad, for team colours (gp-9).
- A new Battle for Life map seed each match (gp-11).
- The party host can replay or take everyone back to the lobby (gp-12).
- Network values are set at spawn, aimed at the "NetworkVariable is written to" warning, and players should no longer spawn into the lobby.
- New test file `PartyFlowTests.cs`.
- Project settings: the Unity Pipeline remote-control package is enabled for **development** builds (`ENABLE_RUNTIME_PIPELINE_DEV`), plus its config files. Check that this is wanted.

## Tests
No tests were run by this log, because the Editor was in Play Mode for another session. The fixes above have not been re-checked by QA. Unity console at 20:33: 0 errors, 1 warning, no compile failure.

## Media
- Game: `game/play_1.jpg` to `play_3.jpg` show the lobby with a hosted party. A second player joins between the first and third shot. No gameplay is shown.
- No clip: Play Mode was already running for another session, so this log only took screenshots and did not stop it.
- UI: the main menu party screen is visible in the game shots. Other screens were not captured, for the same reason.
- Blender: `blender/Sniper.jpg`, `LMG.jpg` and `ads_before_after.jpg` are JPG copies of the renders committed in `9e05b49`, not new renders. The scene open in Blender was not rendered.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

## Code stats (C# files / lines, including uncommitted work)
| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 781 |
| Scripts/Backend | 2 | 258 |
| Scripts/BattleRoyale | 5 | 798 |
| Scripts/Characters | 5 | 1,003 |
| Scripts/Core | 15 | 1,499 |
| Scripts/Debug | 4 | 1,157 |
| Scripts/Editor | 8 | 1,497 |
| Scripts/Fx | 13 | 2,441 |
| Scripts/Lobby | 2 | 755 |
| Scripts/Network | 8 | 819 |
| Scripts/Player | 6 | 567 |
| Scripts/UI | 12 | 2,356 |
| Scripts/Weapons | 6 | 905 |
| Scripts/Zombies | 2 | 351 |
| Tests | 14 | 1,798 |
| **Total** | **114** | **17,926** |

## Milestones still open
- `lobby` (8): QA joined a party by code over Relay in 5.0 s, with two copies on one PC. Still open because the host-leaves and host-pause failures are only being fixed now, and two separate PCs are untested.
- `qa` (6): the pass ran, but its fixes are not finished or re-tested.
- `release` (2): no GitHub release yet.

## Blocked / waiting
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked in this run.
