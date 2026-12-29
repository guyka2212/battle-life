# Battle Life log - 2026-12-29 14:31

**Progress: 85.2%** (92 / 108 weight in `log/progress.json`, unchanged)

The new buildings, the remade Runner zombie and new Shop pictures are now in the game.

## Since the previous log (2026-12-29 14:05)
- **New buildings (gp, `59b5ca8`, step 1):** md's building kit replaces the old buildings. They have stairs, furnished rooms, roof details, ivy, lit rooms and four colour looks. The Zombies arena also has md's new ramp platform.
- **Remade Runner zombie (md `25b7bf8`, gp `d156471`):** passed by mt and now in the game, with a full run and his own idle, attack, hit and death. His head hitbox now fits the skull. Speed, health and damage are unchanged.
- **Shop and Locker pictures (gp, `91e4d69`):** 21 pictures replaced or added, including six rifle skins and six soldiers.
- **Drafts from md, not in the game yet:**
  - The giant's weak spot made readable from the front (`6111bb6`), with two new hitboxes.
  - A wider sniper scope view, with the cross inside the picture (`4b21b7a`).
- **In progress, not committed:** gp is editing `ZombieAI.cs` so zombies crowding a player stop standing inside each other.

gp reports the full test suite passing (370 of 370) with the buildings and the Runner. The logger did not rerun the tests.

No milestone changes: this adds to environment, character and UI work already counted as done.

## Media
- `game/zombies_1.jpg`, `zombies_2.jpg`: Zombies, stage 1, with the new buildings and ramp platform.
- `game/zombies_3.jpg`: the results screen. Nobody was playing, so the zombies killed the player.
- `game/clip_143241.mp4`: 10 seconds with sound; zombies walk up and attack.
- The Unity console showed no errors.
- UI: no separate screens captured. The HUD and results screen are visible in the game shots.
- `blender/viewport.jpg`: the scene open in Blender (car wreck and street lights), the same as in the 14:05 log. The Blender MCP server timed out, so it was captured through the project's bridge script. That scene has unsaved changes.

Only this log is committed, as in earlier logs. Left out, still on the PC:
- `ZombieAI.cs`, because gp is still working on it
- `ProjectSettings/EditorSettings.asset` (async shader compilation off), which may be a temporary test setting
- `log/2026-12-29_1100/`, from the log run that failed at 11:00
- older untracked media: `log/dual_pistol_ingame/` (some clips over 20 MB), `log/blender/remake/review/sniper_scope_mt_review.jpg`, `log/2026-12-26_1032/`, `log/2026-12-16_2100/` and PNG originals in `log/2026-12-25_0933/game/`

## Code stats (C# files / lines)

Since the previous log: 15 C# files changed, 695 lines added, 84 removed (committed work). The table also includes gp's uncommitted edit.

| Folder | Files | Lines |
|---|---|---|
| backend/ | 6 | 941 |
| Scripts/Audio | 6 | 817 |
| Scripts/Backend | 2 | 275 |
| Scripts/BattleRoyale | 5 | 801 |
| Scripts/Characters | 5 | 1,616 |
| Scripts/Core | 19 | 1,940 |
| Scripts/Debug | 4 | 1,170 |
| Scripts/Editor | 9 | 2,218 |
| Scripts/Fx | 13 | 2,562 |
| Scripts/Lobby | 2 | 826 |
| Scripts/Network | 11 | 1,297 |
| Scripts/Player | 6 | 625 |
| Scripts/UI | 16 | 3,571 |
| Scripts/Weapons | 9 | 1,872 |
| Scripts/Zombies | 9 | 2,754 |
| Tests | 44 | 5,263 |
| **Total** | **166** | **28,548** |

## Milestones still open
- `lobby` (8): play between two separate PCs and Relay parties are untested. The host falling under the map in a two-player match (08:03 log) is unexplained.
- `qa` (6): of QA's 12 problems, #1 to #5 and #9 have committed fixes, and #7 and #12 are partly fixed; QA has not rechecked them. The remaining major one is #6, the giant being too weak.
- `release` (2): no GitHub release yet.

## Waiting on the owner
- **Main Battle Life session:** at 14:32 the Claude app marked it as waiting for your input (a question or an approval). The logger did not open it to see what it asks.

Carried over:
- **Backend timeouts:** saving worked in the 07:31 log. This run stopped the game while results were still being sent, so it does not show whether saving works now. Earlier timeouts are unexplained: please check the Cloud Code logs for `StartMatch` around 14:03 on 2026-12-26 (earlier ones between 18:02 on 2026-12-25 and 08:02 on 2026-12-26). When it happens, match rewards are not saved.
- **Runner zombie:** he is now in the game, but the logs have no record of your approval of his look. See `log/2026-12-25_1832/blender/runner_three_looks.jpg`.
- **New soldier:** the logs have no record of your approval. Please check the shots in `log/2026-12-23_2301/game/soldier/`.
- **Recovery backup:** decide whether to keep or delete `Assets/_Recovery/`.
