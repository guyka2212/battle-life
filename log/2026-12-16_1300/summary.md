# Battle Life log 2026-12-16 13:00 (81.5%)

## In short
One commit landed since the previous log. gp added the soldier run clips with a separate animation set for each weapon hold (Rifle, SMG, Pistol). It also gave every zombie type two random looks (Walker: Drowned or Toxic, Runner: Burnt or Frostbitten, Tank: Rotten or Irradiated). New EditMode tests cover both. No milestone changed, so progress stays at 81.5%.

## Changes since the previous log (627e984)
- `31bc741` gp: soldier run clips and per-hold sets, zombie variants (assets, tests, clips)
  - Build Lobby Assets was re-run on md's soldier re-export and zombie variants. Each hold (Rifle/Smg/Pistol) now has Idle/Walk/Fire/Run clips. Measured speeds are walk 1.30 m/s and run 4.77 m/s (md's targets: 1.35 and 5.0).
  - The animator crossfades from walk to run between 2.0 and 3.0 m/s, and the run clip plays at a rate that matches the speed. The rifle's left-hand IK stays on the grip while running (within 8 mm).
  - Zombies get a random look when they spawn: random in single player, seeded by NetworkObjectId when networked, and random in the lobby diorama.
  - Added the test `SoldierRunAndZombieVariantTests`. The hold test now checks the exact socket for each hold.
- Uncommitted before this log: nothing (working tree was clean).

## Media
- `game/shot_1.jpg`, `game/shot_2.jpg`, `game/shot_3.jpg`: Zombies_Graybox in Play Mode, first person with the M9 sidearm. They show the golden-hour light, the HUD, the minimap and Stage 1 with 9 hostiles.
- `game/clip_130110.mp4`: 10 s gameplay clip (1.3 MB).
- `blender/viewport_0.jpg`: viewport render of the open Blender scene (208 objects; active object SK_Player_Soldier_Rig), showing the wrecked car, debris and street-light props. It was captured with `tools/blender_bridge.py` because the Blender MCP server timed out.
- UI: the UI Toolkit screens (DebugOverlay, Hud, Pause, Results, Settings, UpdatePopup) were captured in `log/ui/` earlier. No UI files changed since then. The HUD shows in the game shots.
- Unity: the Editor was ready with no unsaved changes, and Zombies_Graybox was already open. The logger started Play Mode for the capture and stopped it afterwards.

## Code stats (C#)
| Folder | Files | Lines |
|---|---:|---:|
| Assets/_BattleLife/Scripts | 71 | 10856 |
| Assets/_BattleLife/Tests | 10 | 1271 |
| backend/cloudcode | 6 | 941 |

The game scripts did not change in this commit (that code was already counted in the 12:31 log). Tests went up by 1 file and 108 lines.

## Milestones
Done: repo, packages, player, teleport, weapons, tools, zombies, backend, shop_pass, br, ui, art_env, art_chars, animations (88 of 108 weight).
Open: lobby (8), audio_vfx (4), qa (6), release (2).
This run flipped no milestones.

## Blocked / waiting
- Lobby: online play over Relay needs the project linked to Unity Cloud (owner). LAN co-op works.
- Backend live use: the owner still needs to run schema.sql and seed.sql in Turso, add the Cloud Code secrets and upload the .ccm.
- Blender MCP server timed out when connecting. The bridge on port 9876 worked.
