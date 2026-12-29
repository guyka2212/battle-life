# Battle Life log - 2026-12-29 09:03

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This run started 3 minutes after the 09:00 log, so it covers a short period. No C# code changed.

## Since the previous log (2026-12-29 09:00)
- **qa (`96cfdce`):** first version of the round 2 report, `log/qa/2026-12-29/report.md`, with 12 ranked problems. QA reports 333 EditMode tests passed, 0 failed (the logger did not rerun them).
- **md (`611e8b0`):** Brood data updated after mt's review. The stab is now allowed only through doors and the windows of 4 m walls, from 2.1 m away, and counts as one hit. This is the answer to the "blade goes through the wall at a 2 m window" problem in the 09:00 log.
- **md, not committed yet:** `lods_zombie.py`, lower triangle budgets for the Tank zombie's far model.

## Top problems from the QA report
1. **Blocker:** hosting a LAN match alone gives no HUD, and Esc, G and STOP do nothing.
2. **Major:** after a client crashes, nobody can join that host again (seen on LAN).
3. **Major:** a client's roll does not dodge the giant's shockwave; the host's roll does.
4. **Major:** one Walker can shove a standing player around the map.
5. **Major:** the giant's entrance is behind the player and mostly hidden by a building.
6. **Major:** the giant rarely hits a moving player; the ordinary zombies are the real danger.

What QA found working: the giant online, joining mid-fight, waves 11 and 20, all seven guns, Shop and Locker in Preview, movement, and solo Battle for Life.

## Seen in this log's clip
The HUD is also missing when hosting **Battle for Life** alone on LAN. QA had only tested this in Zombies. See `game/clip_frame_bfl_host_alone.jpg`: no health, ammo, map or crosshair, about a second into the match. The logger did not test Esc or G there.

The Netcode "already been spawned" errors appeared again at that match start (17 errors: the host player, 15 bots and the match state).

## Possible interference with someone's test
Play Mode was stopped when the logger started it. While the clip was recording, someone else (a person or another agent) used the game: they picked Battle for Life, hosted on LAN and started a match. That session ended, and the console shows Play Mode starting again at 09:04:41. The logger's own stop command ran a few seconds later, so **it probably ended that new session**. If a test stopped by itself around 09:04:50, that was the logger. No scene had unsaved changes.

## Media
- `game/shot_1.jpg`: main menu.
- `game/clip_090417.mp4` (9 s): main menu, LAN hosting, then the start of a Battle for Life match.
- `game/clip_frame_bfl_host_alone.jpg`: frame from that clip.
- A second screenshot was dropped: it was taken after Play Mode had ended and showed only empty sky.
- `blender/viewport.jpg`: the scene open in Blender (car wreck, street light, rubble), same as the last log and not the Brood work. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.
- UI: main menu and LAN screen, in the shot and clip. Other screens were not captured.

Left out of this commit, still on the PC (as in earlier logs, only this log is committed, not everything):
- the untracked files in `log/dual_pistol_ingame/`, including videos over the 20 MB limit
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `lods_zombie.py` (md's work in progress)
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)

No C# file changed since the previous log.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,582 |
| Scripts/Core | 16 | 1,536 |
| Scripts/Debug | 4 | 1,169 |
| Scripts/Editor | 9 | 1,968 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 10 | 998 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,567 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 7 | 1,801 |
| Tests | 37 | 4,464 |
| **Total** | **153** | **25,780** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested. QA problems 1 and 2 also belong here. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): the QA report's 12 problems need fixing, including the winning Battle for Life kill that is not counted. The Netcode errors are unexplained, and the memory spike comparison is pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** saving worked in the 07:31 log (not tested since), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
