# Battle Life log - 2026-12-29 10:31

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-29 10:05)
Test and live results below are the agents' own, from their commits; the logger did not repeat them.
- **New Tank in the game (`bd62c25`):** md's remade Tank replaces the old one, in three looks. He now stands still for his whole strike, with his feet planted. He hits every 1.9 s instead of every 1.1 s, for the same 30 damage, so his steady damage is lower (15.8 per second, was 27.3).
- **QA #12, several of the small things (`c9e83ad`):** the kill feed names the giant ("THE COLOSSUS DOWN +$1500"), the debug start gives every player the same money, a player who joined a LAN party sees that he is in it and how many are there, and the giant's health goes up correctly when someone joins mid-fight. gp saw the kill feed line in a live single-player match; the commit mentions tests but no live check for the rest.
- **Building set reviewed (`82b8442`):** mt found every floor can be walked and the far-away models meet the triangle goal. Two fixes are asked of md: one flickering stair step, and roof details and lamps that vanish suddenly at a distance. The set is not in the game yet.
- **Runner zombie (`1c573f4`, in progress):** clothes fix, simpler models for longer distances, and first idle, attack, hit and death animations. md's checks are still open.

## Being worked on (not committed, not in this log's commit)
- **The Brood, a new big zombie (gp):** the code has him from wave 7, not on boss waves, one at a time and two from wave 15, with a club smash, a blade stab through doors and windows, and a charge. The files compiled at 10:31. His test file was written at 10:32, and the logger saw no test results.
- **Building set (md):** three building scripts changed at 10:32, after mt's review.

## Media
**The logger did not enter Play Mode**, so there are no new screenshots or clip of its own. The Editor was free, but gp was in the middle of the Brood work, and the last log run broke two of gp's test runs by starting the game.
- `game/gp_tank_1021.mp4`: gp's own recording of the new Tank from 10:21, first 15 of 22 s, compressed.
- `game/tank_2.jpg`, `tank_5.jpg`, `tank_8.jpg`, `tank_12.jpg`: stills from that recording, with the HUD visible.
- `blender/viewport.jpg`: the scene open in Blender (car wreck and street light), not md's current work. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.
- mt's review pictures: `log/blender/remake/review/building_kit_2.jpg`.
- UI: no separate captures.

Left out of this commit, still on the PC (only this log is committed, as in earlier logs):
- gp's and md's unfinished work above
- `ProjectSettings/EditorSettings.asset` (async shader compilation off) and `ProjectSettings/ProjectSettings.asset` (run in background on); both may be temporary test settings
- older untracked media: `log/dual_pistol_ingame/` (some clips over 20 MB), `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

## Code stats (C# files / lines)

Committed code only. Since the previous log: 1 more file, 256 more lines.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,609 |
| Scripts/Core | 18 | 1,617 |
| Scripts/Debug | 4 | 1,169 |
| Scripts/Editor | 9 | 1,968 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 823 |
| Scripts/Network | 11 | 1,290 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,571 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 8 | 2,123 |
| Tests | 42 | 4,857 |
| **Total** | **162** | **26,899** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): of QA's 12 problems, #1 to #5 and #9 have committed fixes, and #7 and #12 are partly fixed; QA has not rechecked them. The remaining major one is #6, the giant being too weak.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** saving worked in the 07:31 log (not tested since), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
