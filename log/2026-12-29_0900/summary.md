# Battle Life log - 2026-12-29 09:00

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-29 08:31)
Two new commits, both about the Brood zombie. No C# code changed.
- **md (`c9f6351`):** the Brood attack video is finished (31 s, `log/blender/remake/zombies/monsters/brood_attacks.mp4`), plus two review sheets showing all 15 clips.
- **mt (`18cdc6a`):** the final check sheet, `log/blender/remake/review/brood_final_1.jpg`. It marks the stab attack as good through a door and a 4 m window, but **through a 2 m window the blade goes through the wall**. The sheet does not say whether the Brood is approved.

## Unity check
Unity was already in Play Mode, so the logger only took screenshots and read the console. It did not start, stop or change anything, and recorded no clip.
- A Battle for Life match had just been won: #1, 15 bots killed in about 37 seconds. Preview mode is on (nothing is saved).
- Before that, Zombies was started several times from the debug tools at stages 10 and 20 (boss waves).
- No new console errors or warnings since the previous log.

## Bug found: the winning kill is not counted
The results screen shows 14 kills, but the console lists 15 bots killed by the player. From reading the code: when the last enemy dies, `Health.TakeDamage` opens the results screen before `DamageRouter` (`NetHealth.cs`, lines 97-98) adds that kill and its damage. The kill count sent to the server for rewards is read at the same moment, so it should be one short too. The logger did not fix it.

## Tests
The logger did not run any tests.

## Media
- `game/shot_1.jpg`, `shot_2.jpg`: the Battle for Life victory screen, two nearly identical shots. No clip in this log.
- `blender/viewport.jpg`: the scene open in Blender (car wreck, street light, rubble), not the Brood work. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.
- UI: the results screen, in the game shots. Other screens were not captured because the game was in use.

Left out of this commit, still on the PC (as in earlier logs, only this log is committed, not everything):
- the untracked files in `log/dual_pistol_ingame/`, including videos over the 20 MB limit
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
- `lobby` / `qa`: the host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa`: the last kill of a Battle for Life match is not counted (see above).
- `qa`: the Brood stab goes through the wall at a 2 m window.
- `qa`: the Netcode "already been spawned" errors in networked matches (08:31 log) are unexplained.
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** saving worked in the 07:31 log (not tested since), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
