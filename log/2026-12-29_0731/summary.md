# Battle Life log - 2026-12-29 07:31

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged: the new work belongs to milestones that are already counted, or to `lobby` and `qa`, which are still open)

## Since the previous log (2026-12-29 07:03)
Three commits, all on GitHub:
- **Boss in co-op (gp, 6e99904):** a boss move and its start time now reach other players together, so nobody should see a new move with the old timing. Health and maximum health are also applied together. New tests were added. The commit message reports 333 of 333 tests passing.
- **Tank zombie (md, b1efa70):** ready for review, with idle, attack, hit and death clips, fixes and two lower-detail versions. This new version is still in the draft folder, not in the game yet.
- **Brood zombie (md, 365473c):** clips, checks, hitboxes and lower-detail scripts. Still in progress.

The co-op boss changes and the Brood scripts, which the last log listed as only on the PC, are now on GitHub.

**In progress, only on the PC (not committed):**
- **Buildings (md):** no loose bolts floating in the hole of damaged walls, clips that hold the stair-opening panels to their posts, new stair side-rail colliders, and a new check that walks a body through the building colliders. Four models were re-exported.
- **Brood zombie (md):** the blade stab is reworked to go straight through doors and windows, a small change to the wall-crash clip, a fix for inside-out leg surfaces in the lower-detail version, and a new script that looks for holes in the skin.

## Unity check
One Zombies match with no player input:
- It started at stage 1 with $500, 9 hostiles and 100 health.
- Zombies reached the player and attacked: health was 88 in a late clip frame, with a red damage tint. The player then died.
- The YOU DIED screen appeared: stage 1, 0 kills, $500.
- **Saving the result worked:** the screen went from "Sending results to the server..." to "+$60 +6 FIGHT PASS XP, Total money: $3,190".
- 0 errors in the Unity console. Two harmless warnings about a font reference, and one caused by the logger (see below).
- Not checked: shooting, the Colossus boss, the co-op boss changes.

Logger mistake: the first try used a wrong Play Mode command, so its pictures showed edit mode. They were deleted and retaken in a real match.

## Tests
The logger did not run any tests. The 333 / 333 above comes from gp's commit message.

## Media
- `game/shot_1.jpg`: match start. `shot_2.jpg` and `shot_3.jpg`: the death screen, while saving and after.
- `game/clip_073344.mp4`: 10 s between shots 1 and 2, zombies walking up and attacking. Four still frames were checked, not the sound.
- `blender/tank_attack_poses.jpg`: md's own render of the Tank attack, made smaller. More in `log/blender/remake/zombies/`.
- `blender/viewport.jpg`: the scene open in Blender (car wreck, street lights, rubble) in plain grey shading. It is not the current md work. The Blender MCP server timed out, so it was drawn through the project's bridge script. That scene has unsaved changes.
- UI: the HUD and the results screen, in the game shots. Settings, pause, update popup and F3 overlay were not captured.

Left out of this commit, still on the PC (as in earlier logs, only this log is committed, not everything):
- the md work above
- the untracked files in `log/dual_pistol_ingame/`, including videos over the 20 MB limit
- `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and the PNG originals in `log/2026-12-25_0933/game/`
- `ProjectSettings/EditorSettings.asset` (async shader compilation turned off, may be a temporary setting)

## Code stats (C# files / lines)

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
- **Backend timeouts:** saving worked in this run, but earlier cases are unexplained. Please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** approve the look or ask for changes. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
