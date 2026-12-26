# Battle Life log - 2026-12-26 13:32

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged: the boss and the new building parts are not separate milestones)

## Since the previous log (13:05)
- **Colossus boss is in the game, first version (gp, `f98d265`, `0acac70`):** a giant boss for Zombies mode that arrives at stages 10, 20 and 30, with its own health bar, attacks, weak spots, death and co-op support. The commit was marked "not yet play-tested". Since then gp has recorded a 41 s video of its entrance, attacks, weak spots and death.
- **Upper floors for the new buildings (md, `fbcb673`):** floor slabs, a staircase, a stair opening with railing, and a check that a player can walk the upper floors. About a third fewer triangles. These are still draft models and are not in the Unity game yet.
- **Brood zombie (md, `d4500c2`):** better denim, glowing sac and skull edge, plus a hole and joint speed check. Not in the game yet.
- **Corner pillar fix (md, `3274cdb`):** the overlap found earlier is gone.

**Still in progress, not committed:**
- **Boss movement (gp):** better at deciding when the player is out of reach (for example indoors), and it gives up on spots it cannot attack from. Last edited at 13:32.
- **Brood zombie (md):** a wider stance so its arms and front legs do not pass through each other.

## Unity check
- Zombies mode ran for about 30 seconds with nobody playing, including gp's uncommitted boss changes.
- The match opened at **stage 10** with $3,200, 19 hostiles and the Colossus health bar. Normal matches start at stage 1, so the menu option `Battle Life > Debug > Zombies Start At Wave 10 (Boss)` appears to be on. It affects this Editor only, and the logger did not change it.
- The Colossus itself was never in view in the logger's shots. Normal zombies reached the player, whose health was down to 21 in the last screenshot.
- The arms and Dual M9 were missing in the first screenshot and present afterwards, the same as at 13:05.
- A search of the Editor log for errors, exceptions and warnings during the run found none.
- Match rewards were not checked: Play Mode was stopped before the match ended.

## Tests
The logger did not run the tests. The last result file, from 13:13, shows gp's 11 boss tests passing (11 / 11). That is older than the uncommitted boss changes. The last full run on record is 318 / 318 in `7d349dc`, before the boss code.

## Media
- `game/shot_1.jpg`, `shot_2.jpg`, `shot_3.jpg`: Zombies mode at stage 10.
- `game/clip_133406.mp4`: 10 s of the same match. The logger checked four still frames, not the sound.
- `game/colossus_attack_from_gp_video.jpg`, `game/colossus_death_from_gp_video.jpg`: stills taken from gp's video, not from the logger's run.
- UI: only the HUD, in the game shots. No other screens were captured.
- Blender: connected, but the viewport shows nothing, so no render was saved and the logger did not change it.

Left out of this commit, still on the PC:
- the unfinished boss changes and Brood scripts listed above
- gp's full boss video (34 MB, over the 20 MB limit) and the other untracked files in `log/dual_pistol_ingame/`
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines, including uncommitted changes)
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
| Scripts/Network | 10 | 967 |
| Scripts/Player | 6 | 609 |
| Scripts/UI | 16 | 3,567 |
| Scripts/Weapons | 9 | 1,867 |
| Scripts/Zombies | 7 | 1,799 |
| Tests | 36 | 4,412 |
| **Total** | **152** | **25,695** |

## Milestones still open (carried over)
- `lobby` (8): play between two separate PCs is untested.
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend errors after the hour:** they happened several times between 18:02 on 2026-12-25 and 08:02 on 2026-12-26. Please check the Cloud Code logs for `StartMatch` around those times. When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender:** to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
