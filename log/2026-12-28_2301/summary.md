# Battle Life log - 2026-12-28 23:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-26 14:32)
No new commits and no project work found in the last 25 minutes. The newest code or script files date from 2026-12-26 14:36, about two days ago.

**Still waiting to be committed, only on the PC:**
- **Boss in co-op (gp):** a boss animation and its start time now reach other players together, and health updates are applied only after the whole network message has arrived. Includes a new test file, `NetBossTests.cs`.
- **Brood zombie (md):** his standing stance becomes the rest pose, arms can be aimed by direction, plus new scripts for his clips, checks, hits and lower-detail versions.

This work has no backup on GitHub until gp and md commit it.

## Unity check
- Zombies mode ran for about 40 seconds with nobody playing: stage 1, $500, 9 hostiles.
- A zombie reached the idle player, whose health was 64 in the last screenshot.
- The Unity console had 0 errors and 0 warnings.
- The run used the backend's preview mode, where nothing is saved, so saving match results was not checked.
- In the first screenshot the arms and guns are not visible yet; they are in the later ones. The cause was not looked into.
- The Colossus boss did not appear (he arrives at stage 10), so the co-op boss changes are unchecked by the logger.

## Tests
The logger did not run any tests. The latest Unity result file is still the one from 2026-12-26 14:32 (only the 4 `NetBossTests`, which passed).

## Media
- `game/shot_1.jpg`, `shot_2.jpg`, `shot_3.jpg`: the match, from the start to health 64.
- `game/clip_230256.mp4`: 10 s of the same match. Four still frames were checked, not the sound.
- `blender/viewport.jpg`: live view of the scene open in Blender: a car wreck, street lights, debris and other props, all standing on the same spot. Taken in plain grey shading because the scene has no light. The Blender MCP server timed out, so the project's own bridge script was used.
- UI: only the HUD, in the game shots. The other screens were not captured.

Left out of this commit, still on the PC:
- the gp and md work above
- the untracked files in `log/dual_pistol_ingame/`, including videos over the 20 MB limit
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)
- the removal of `PerformanceTestRunInfo.json` and `PerformanceTestRunSettings.json` in `Assets/Resources/`

## Code stats (C# files / lines, including uncommitted work)
Same as in the previous log.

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
- **Backend timeouts:** please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26. Earlier cases were between 18:02 on 2026-12-25 and 08:02 on 2026-12-26. When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
