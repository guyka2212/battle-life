# Battle Life log - 2026-12-29 08:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged: the new work is not in the game yet, or belongs to `lobby` and `qa`, which are still open)

## Since the previous log (2026-12-29 07:31)
Five commits, all on GitHub. They are all 3D model work; no C# code changed.
- **Brood zombie (md, 7e24125):** exported with 15 animation clips, three detail levels and hitboxes, plus a script that looks for holes in the skin. It still has to be checked by mt. A script for an attack video was added (84752ad), but the video is not rendered.
- **Buildings, part A (md, 4ab78ff):** shorter stair-rail colliders, a walk test on the collider boxes, no loose bolts in the hole of damaged walls, and railing clips. Four models were re-exported.
- **Buildings, part B (md, 2664cbb):** scripts for an open bay, a broken roof, rubble, room props, a watchtower and ready-made outposts, plus simpler far-away versions. Scripts only: the commit says they are not built in Blender yet.
- **Tank and Runner zombies (md, 2664cbb):** the Tank attack wind-up timing was adjusted (the hit still lands at 0.75 s), and there is a fix for dark triangles on the Runner's skin. Scripts only, so the models have to be rebuilt.
- **Tank check sheet (mt, cf23b43):** the final check picture was added.

The models above are in the draft folder, not in the game.

**In progress, only on the PC (not committed):** a small change to the Brood death pose (md).

## Unity check
Unity was already in Play Mode with someone else's test, so the logger only took screenshots. It did not start or stop anything and recorded no clip.
- It was a Zombies match run as a network host, started at stage 10 with the debug boss option. A game build was also started from the Editor at about 07:49; its result was not checked.
- `shot_1`: the Colossus boss with a full health bar, and the player down ("Squad revives you at the next stage"), 0 kills, $3,200.
- `shot_2` and `shot_3`: the RUN COMPLETE screen. It says rewards are not saved, which is expected: the test had preview mode forced on.
- 0 errors in the Unity console. There were repeated "2 audio listeners in the scene" messages as the match loaded.
- Small UI flaw: on the results screen, BACK TO LOBBY and MAIN MENU touch each other, while the other buttons have a gap.
- Not checked: what the test was for, whether it passed, and what a second player saw.

## Tests
The logger did not run any tests.

## Media
- `game/shot_1.jpg`, `shot_2.jpg`, `shot_3.jpg`: see above. No clip in this log.
- `blender/brood_lods.jpg`: md's own render of the Brood at its three detail levels.
- `blender/viewport.jpg`: the scene open in Blender (car wreck, street lights, rubble) in plain grey shading. It is not the current md work. The Blender MCP server timed out, so it was drawn through the project's bridge script. That scene has unsaved changes.
- UI: the HUD and the results screen, in the game shots. Settings, pause, update popup and F3 overlay were not captured.

Left out of this commit, still on the PC (as in earlier logs, only this log is committed, not everything):
- the Brood change above
- the untracked files in `log/dual_pistol_ingame/`, including three videos over the 20 MB limit
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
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

## Milestones still open (carried over)
- `lobby` (8): play between two separate PCs is untested.
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** saving worked in the 07:31 log (not tested in this one), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
