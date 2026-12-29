# Battle Life log - 2026-12-29 08:31

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

## Since the previous log (2026-12-29 08:03)
One new commit, by md (`9461888`), about the Brood zombie. No C# code changed.
- **Death pose:** the skirt, one hook and the right hand were moved. The commit says the skirt no longer goes into the ground. The logger did not check the result.
- **Model file:** the Brood `.blend` now holds its clips, LODs and textures, and the animation file was exported again. These are still in md's draft folder, not in the game.
- **Attack video script:** new camera angles, brighter light, clearer captions, and narrower walls so the camera sees both sides.
- **In progress:** a background Blender was rendering frames of that video at 08:32. The video is not in the repo yet.

## Unity check
Unity was already in Play Mode, so the logger only took screenshots and read the console. It did not start, stop or change anything, and recorded no clip.
- A solo Zombies match, debug start at stage 10 with the Colossus boss. Preview mode is on (nothing is saved).
- The host falling under the map, reported at 08:03, does not show in these two screenshots: the player is inside a building at normal height. That was a two-player match and this one is solo, so this does **not** show the problem is fixed.
- **To check:** a networked match started at 08:30:04, just before this one, logged 4 Netcode errors: "Processing NetworkObject that has already been spawned" (host player, match state, boss, one Walker). The message says Netcode skips those objects. The effect on play is not known.
- The current match had no errors in the console when checked at 08:32.

## Tests
The logger did not run any tests.

## Media
- `game/shot_1.jpg`, `shot_2.jpg`: first-person view with dual pistols and the HUD. No clip in this log.
- `blender/viewport.jpg`: the scene open in Blender (car wreck, street lights, rubble), not the current Brood work. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.
- UI: only the HUD, in the game shots. Other screens were not captured because a match was running.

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
- `qa` (6): results of the Battle for Life memory spike comparison are pending.
- `release` (2): no GitHub release yet.

## Waiting on the owner (carried over)
- **Backend timeouts:** saving worked in the 07:31 log (not tested since), but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
