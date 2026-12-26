# Battle Life log - 2026-12-26 13:01

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

This covers everything since the 10:05 log. A run started at 10:32 but only took pictures, without a summary or commit. The newest file change found is from 10:34, so there was no visible work between then and this run.

## Since the previous log (10:05)

**Sample building with new pieces (md, `13bec86`).** A two-storey "Outpost 07" made from new wall, window, door, broken wall, corner, floor and roof pieces that share one texture sheet.
- md reports that the overlap test passes at the highest detail level (LOD0).
- It is a draft and is not in the game yet. The game still shows the old buildings.
- Look: [outside](../blender/remake/buildings/sample_1_outside.jpg), [details](../blender/remake/buildings/sample_2_details.jpg), [inside and roof](../blender/remake/buildings/sample_3_inside_roof.jpg), [new and old](../blender/remake/buildings/sample_4_new_vs_old.jpg)

**One clear sight glass for every gun (gp, `7d349dc`).** All guns now use the same clear glass material, with new sight textures and a new energy rifle icon. gp reports 318 of 318 tests passing.

**Zombie checks (mt, `57e19eb`).**
- Colossus: Walk, both turns and Entrance now pass, after failing at 09:27. [Check sheet](../blender/remake/review/colossus_fix_check.jpg)
- Tank: a check sheet of the look and walk was added. It has close-up notes, such as a chin strap in loose pieces, but no pass or fail written on it. [Check sheet](../blender/remake/review/tank_look_check.jpg)

**In progress, not committed** (read from the files; the logger did not run them):
- **Colossus boss fight (gp):** a boss wave every 10 waves, with about half the normal zombies. He climbs in over the wall, has a health bar and weak spots, and pays every player when he dies. His model and animations are copied into the Unity project.
  - Unity has not compiled this code yet: the new script files have no `.meta` files and the game code was last built at 17:21 on 2026-12-25. So it is untested and was not part of the match below.
- **Brood zombie (md):** the torn skirt is now one sheet, and other build scripts were changed.
- **Building corner pillar (md):** a small fix to the script and model.

## Unity check
- Zombies mode ran for about 40 seconds with nobody playing. The player died in stage 1.
- The arms and Dual M9 were visible from the first screenshot.
- **Match rewards worked:** the results screen showed +$60, +6 Fight Pass XP and a total of $2,950. No backend error appeared.
- No console errors, only the usual "Deleting invalid font reference" warning.

## Tests
The logger did not run the tests. The latest result on record is gp's 318 / 318 in `7d349dc`, from before the boss code.

## Media
- `game/shot_1.jpg`: Zombies mode, stage 1, shortly after the start.
- `game/clip_130229.mp4`: 10 s of the same match, with an audio track. Nobody is playing. The logger checked five still frames, not the sound.
- `game/shot_2.jpg`: after the clip, a zombie walking up to the player.
- `game/shot_3.jpg`: the "You died" results screen with the rewards.
- UI: only the HUD and the results screen, in the game shots. No other screens were captured.
- Blender: connected, but the viewport is empty, so no render was saved and the logger did not change the scene.

Left out of this commit, still on the PC:
- the unfinished boss code and Colossus files, the Brood scripts and the corner pillar fix
- `log/2026-12-26_1032/` (pictures from the unfinished run)
- `log/dual_pistol_ingame/`: the untracked full-size originals and long videos
- `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines, including the uncommitted boss code)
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
| Scripts/Network | 10 | 966 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,567 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 7 | 1,757 |
| Tests | 35 | 4,248 |
| **Total** | **151** | **25,488** |

Up from 142 files and 23,798 lines, mostly the boss code.

## Milestones still open
- `lobby` (8): play between two separate PCs is untested (carried over).
- `qa` (6): results of the Battle for Life memory spike comparison are pending (carried over).
- `release` (2): no GitHub release yet (carried over).

## Waiting on the owner
- **Backend errors after the hour** (carried over): not seen in this run at 13:02. They happened several times between 18:02 on 2026-12-25 and 08:02 on 2026-12-26. Please check the Cloud Code logs for `StartMatch` around those times. When it happens, match rewards are not saved.
- **Runner zombie** (carried over): approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender** (carried over): to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier** (carried over): the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup** (carried over): decide whether to keep or delete `Assets/_Recovery/`.
