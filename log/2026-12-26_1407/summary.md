# Battle Life log - 2026-12-26 14:07

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged: no open milestone was finished)

A short interval: the previous log was committed at 14:06, one minute before this run started.

## Since the previous log (14:01)
- **New building samples (md, `80bfc3e`):** updated Blender pictures of the new three-storey sample building. They now show every floor, the stairs with their railing and floor opening, and the roof, with day and night views, plus a comparison next to the old building. Only pictures changed in this commit. The match in this log still shows the old-style buildings. See `log/blender/remake/buildings/sample_1_outside.jpg` to `sample_6_new_vs_old.jpg`.

**Still in progress, not committed:**
- **Brood zombie (md):** new model files, textures, still pictures and a walk video were saved at about 14:06. Its scripts give it a wider stance, meant to stop the arms and front legs passing through each other. Not in the game yet.

## Unity check
- Zombies mode ran for about 40 seconds with nobody playing. It opened at stage 1 with $500 and 9 hostiles.
- The zombies reached the idle player and killed them, and the "You died" results screen appeared.
- **Backend:** no error was logged this time, unlike the `504 Gateway Timeout` at 14:03. The results screen still said "Sending results to the server..." in the last screenshot, so this run does not show whether the results were saved.
- No errors in the console, one warning ("Deleting invalid font reference").
- The Colossus boss did not appear (he arrives at stage 10), so gp's 13:44 boss fixes are still unchecked by the logger.

## Tests
The logger did not run the tests, and no C# code was committed or changed since the previous log.

## Media
- `game/shot_1.jpg`, `game/shot_2.jpg`: the start of the match. `game/shot_3.jpg`: the results screen.
- `game/clip_140845.mp4`: 10 s of the same match. The logger checked four still frames, not the sound.
- `blender/brood_views_by_md.jpg`: a copy of md's own Brood render, not a capture by the logger.
- UI: only the HUD and the results screen, in the game shots.
- Blender: connected, but the viewport shows nothing, so no live render was saved.

Left out of this commit, still on the PC:
- the unfinished Brood scripts, model, textures, video and other pictures
- the untracked files in `log/dual_pistol_ingame/`, including videos over the 20 MB limit
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines, unchanged)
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
| Scripts/Zombies | 7 | 1,801 |
| Tests | 36 | 4,412 |
| **Total** | **152** | **25,697** |

## Milestones still open (carried over)
- `lobby` (8): play between two separate PCs is untested.
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** please check the Cloud Code logs for `StartMatch` around 14:03 today. Earlier cases were between 18:02 on 2026-12-25 and 08:02 on 2026-12-26. When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **Blender:** to get live renders in the log, turn on the eye icon in the Outliner for the collections you want shown.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
