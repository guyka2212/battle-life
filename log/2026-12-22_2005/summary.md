# Battle Life log - 2026-12-22 20:05

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This log ran about 4 minutes after the 20:01 log, so little has changed. No game code was committed or edited. The new material is six QA screenshots from the multiplayer test.

## What changed since the previous log (2026-12-22 20:01)
- **New QA screenshots** in `log/qa/2026-12-22/`, saved at 20:06 by the other work session and committed here:
  - `mp_lobby_party.jpg`: a party with a party code, P1 as host and P2 ready.
  - `mp_battle_client.jpg`, `mp_orphan_esc.jpg`: Battle for Life running in the Windows development build.
  - `mp_lobby2.jpg`: the main menu on a mostly black background while hosting.
  - `team_compare.jpg`, `tint.jpg`: team colours on the soldier (red and blue in `tint.jpg`).
- No C# changes. No tests were run by this log.
- No milestone flipped. The party screenshot shows two players in one party, but it does not show whether the match went over Relay, so `lobby` stays open. `qa` has no written report and `release` has no GitHub release.

## Noticed in this run
- **Shared Editor:** another session was using the same Unity Editor. Play Mode was stopped when this log started it in Zombies, but by the time the clip recorded, the game had been switched to Battle for Life. This log then stopped Play Mode as usual, which may have cut that session's test short. If a test there ended unexpectedly around 20:06, this is the likely reason.
- Console: 0 errors. The only warning during this log's Play Mode session was "Deleting invalid font reference".
- The "NetworkVariable is written to" warnings reported in the 20:01 log have not been fixed (no code changed).

## Media
- Game: `game/play_1.jpg` to `play_3.jpg` show Zombies, stage 1, 9 hostiles. No input was given, so the player stands still.
- Clip: `game/clip_200550.mp4` (10 s) shows **Battle for Life**, not Zombies, because of the switch described above. The grace timer jumps to about 9,990 s and red and blue soldiers appear, which looks like the other session's team colour check.
- UI: the HUD is visible in the game shots. The other UI Toolkit screens were not captured, because the Editor was in use by the other session.
- Blender: `blender/BL_SK_Zombie_Tank_Rig.jpg` and `blender/BL_SM_Bld_SciFi_Outpost_2F.jpg`. These are existing models, not new work. Every object is hidden in the open Blender file, so they were rendered from the saved file in a background Blender, with camera and lights added only for the render.

Left out of this commit, still on the PC: `log/2026-12-16_2100/` (old screenshots, over the 1 MB per image limit).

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
- Lobby: online play over Relay still needs a confirmed test.
- Backend live use: `log/progress.json` still lists owner steps as pending (schema.sql and seed.sql in Turso, Cloud Code secrets, module upload). Not checked live in this run.
