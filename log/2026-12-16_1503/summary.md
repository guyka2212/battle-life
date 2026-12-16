# Battle Life log 2026-12-16 15:03 (81.5%)

## In short
This run started 3 minutes after the 15:00 log, so there is little new. No new commits landed. The modeler (md) added one new untracked helper, `tools/blender_scripts/_headless.py`, which runs Blender build scripts headless without the MCP or the bridge. This log commits it. The logger took fresh gameplay shots, a 10 s clip and a Blender viewport capture. No milestone changed, so progress stays at 81.5%.

## Changes since the previous log (0c21b23)
- Commits: none.
- Uncommitted before this log: `tools/blender_scripts/_headless.py` (new, 18 lines; headless Blender runner for md's asset build scripts).

## Media
- `game/shot_1.jpg`, `game/shot_2.jpg`, `game/shot_3.jpg`: Zombies_Graybox in Play Mode with the HUD overlay (stage 1, 9 hostiles, minimap, M9 sidearm 12/12, $500).
- `game/clip_150403.mp4`: 10 s gameplay clip (1.3 MB).
- `blender/viewport_0.jpg`: viewport of the open Blender scene (208 objects; active object SK_Player_Soldier_Rig). It was captured with `tools/blender_bridge.py` because the Blender MCP server timed out when connecting.
- UI: the UI Toolkit screens were captured in `log/ui/` earlier and no UI files changed since. The HUD shows in the game shots.
- Unity: the Editor was ready with no unsaved changes and not in Play Mode. The logger started Play Mode for the capture and stopped it afterwards. The scene-open command was not accepted by the CLI, but Zombies_Graybox was already the open scene.

## Code stats (C#)
| Folder | Files | Lines |
|---|---:|---:|
| Assets/_BattleLife/Scripts | 71 | 10856 |
| Assets/_BattleLife/Tests | 10 | 1271 |
| backend/cloudcode (source, excluding bin/obj) | 6 | 941 |

No change from the 15:00 log.

## Milestones
Done: repo, packages, player, teleport, weapons, tools, zombies, backend, shop_pass, br, ui, art_env, art_chars, animations (88 of 108 weight).
Open: lobby (8), audio_vfx (4), qa (6), release (2).
This run flipped no milestones.

## Blocked / waiting
- Lobby: online play over Relay needs the project linked to Unity Cloud (owner). LAN co-op works.
- Backend live use: the owner still needs to run schema.sql and seed.sql in Turso, add the Cloud Code secrets and upload the .ccm.
- Blender MCP server timed out when connecting. The bridge on port 9876 worked.
