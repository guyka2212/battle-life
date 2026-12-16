# Battle Life log — 2026-12-16 03:03

**Progress: 59.3%** (64 / 108 weighted milestones) — unchanged since the last log.

## In plain words
Only 3 minutes since the 03:00 log. No new commits. gp made one small change to the trailer camera:
`TrailerDirector` now scores each candidate shot by how much of the path is in golden-hour sunlight
(a shadow ray toward the sun at 5 sample points), so actors are filmed in the sun instead of in a wall's
shadow. gp then started a second trailer render with this change.

**Problem caused by this run:** the Editor reported Play Mode as stopped when this run checked, but gp's
trailer render was starting at the same moment. This run's Play Mode session stopped that render at ~03:04.
`log/trailer/trailer_zombies.mp4` is now only 29 s (the full one was 42.5 s), so it is most likely cut off.
It is **not** included in this commit. gp needs to re-run the trailer render (menu in `TrailerRecorder`).
Also: the 03:00 summary said the first trailer was committed, but it was not. `log/trailer/` was never tracked.

## Commits since the previous log (8a1a96a)
- none

## Uncommitted changes (included in this log commit)
- Modified: `Scripts/Debug/TrailerDirector.cs` (+11 / −1): sunlight-aware shot scoring (`Lit()` helper).
- Not committed: `log/trailer/` (the cut-off trailer render, 29 MB; over the 20 MB clip guideline).

## Media
- `game/zombies_1-3.jpg`: Unity Game view in Play Mode. These are gp's golden-hour trailer camera
  (outpost, street light, dead tree, crates). The trailer camera hides the HUD.
- `game/clip_030429.mp4`: 10 s clip (1.5 MB) recorded by `Battle Life/Log/Record 10s Clip (Play Mode)`.
- The planned open of `Zombies_Graybox.unity` was skipped. Unity refused it because Play Mode was starting.
- `blender/viewport.jpg`: Blender viewport (170 objects), via `tools/blender_bridge.py`. The Blender MCP
  connector timed out again.
- UI: no UI Toolkit screens under `Assets/_BattleLife/UI`. The UI is an IMGUI graybox. The HUD normally
  shows in game shots, but not in this run's trailer-camera shots.

## Code stats (C# files / lines)
| Area | Files | Lines |
|---|---|---|
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 783 |
| Scripts/Characters | 4 | 629 |
| Scripts/Core | 14 | 1352 |
| Scripts/Debug | 2 | 694 |
| Scripts/Editor | 4 | 870 |
| Scripts/Lobby | 2 | 696 |
| Scripts/Network | 8 | 577 |
| Scripts/Player | 5 | 467 |
| Scripts/UI | 4 | 1475 |
| Scripts/Weapons | 5 | 434 |
| Scripts/Zombies | 2 | 336 |
| Tests | 6 | 734 |
| backend/ (C#, excl. obj/bin) | 6 | 941 |
| **Total** | **69** | **10227** |

## Milestones
No flags changed. Still open: lobby (8), ui (8), art_env (8), art_chars (8), audio_vfx (4), qa (6), release (2).

## Blocked / waiting on owner
- Trailer render was interrupted by this log run. gp needs to re-render it.
- Backend live use: run `schema.sql` + `seed.sql` in Turso and add the Turso database URL / auth token as
  Cloud Code secrets (owner action; nothing secret is in the repo).
- Blender MCP connector timed out again (the bridge works as a fallback).
