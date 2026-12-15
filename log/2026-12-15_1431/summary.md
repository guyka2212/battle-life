# Battle Life log — 2026-12-15 14:31

**Progress: 43.5%** (unchanged; 47 of 108 weight points done, from `log/progress.json`)

## What changed since the last log (14:04)
- Commits since `log: 2026-12-15 14:04` (`git log bbf1474..HEAD`):
  - `6b52a73` md: zombie v3 - skull heads, separate fingers/toes, layered Tank scrap armor, baked normal maps
    - This commits the tuning pass seen in the 14:04 log. `tools/blender_scripts/_bl_zombie.py` changed (+10 / −8).
    - All three zombies (Walker, Runner, Tank) were re-exported as FBX, with all four textures each (BaseColor/Emission/MaskMap/Normal).
    - All 15 review renders in `log/blender/` were refreshed (`_v3`, `_face`, `_handsfeet`, `_posed`, `_turntable` for each zombie).
- Uncommitted work (committed with this log): the Unity `.meta` files for the `Characters/`, `Weapons/` and `VFX/` model folders and their FBX/textures/`WeaponSkins.json`. The Editor generated them when it imported md's exports.

## In plain words
No game code changed in this half hour. The 3D artist (md) finished and committed the third version of the three zombies. They now have skull-shaped heads, separate fingers and toes, scrap armour on the Tank, and baked surface detail. Unity has now imported these models, but the playable Zombies level still uses gray-box enemies.

In this run the player stood still and got killed during the capture. So the last shot shows the "YOU DIED" debrief screen (Stage 1, 0 kills, "Sending results to the server...") with Play Again / Main Menu.

## Media
- `game/zombies_1.png`, `zombies_2.png`: Zombies_Graybox in Play Mode, 1600x900, with the HUD (~0.27 MB each).
- `game/zombies_3.png`: the death / mission-debrief screen (~0.28 MB).
- `game/clip_143236.mp4`: 10 s Play Mode clip (~1.3 MB).
- `blender/viewport.png`: 3D viewport of the open Blender session (46 objects, unsaved scene; it shows the sci-fi outpost building with stairs, with `SK_Zombie_Runner_Rig` active). It was taken through `tools/blender_bridge.py` (port 9876) because the Blender MCP connector timed out again for this session.
- UI: there are no UI Toolkit screens under `Assets/_BattleLife/UI`. The UI is IMGUI graybox, and the HUD and death screen are visible in the game shots.

## Code stats (unchanged)
| Folder | C# files | Lines |
|---|---|---|
| Scripts/Backend | 1 | 61 |
| Scripts/BattleRoyale | 5 | 763 |
| Scripts/Core | 11 | 615 |
| Scripts/Debug | 1 | 69 |
| Scripts/Editor | 1 | 165 |
| Scripts/Network | 8 | 507 |
| Scripts/Player | 5 | 420 |
| Scripts/UI | 3 | 1087 |
| Scripts/Weapons | 3 | 236 |
| Scripts/Zombies | 2 | 335 |
| **Scripts total** | **40** | **4258** |
| backend/ | 3 | 295 |

(There are also 2 C# files under `Assets/_BattleLife` outside `Scripts/`, so 42 in total.)

## Milestones
No milestone was flipped. The v3 zombies are committed and imported, but they have not had an mt review and are not used in any scene.

## Blocked / issues
- md's art (v3 zombies, outpost, environment kit, weapons) is not in the playable scenes yet. This needs an mt review and gp integration.
- Lobby/Relay online play needs the project linked to Unity Cloud. LAN co-op works.
- The backend (Turso + Cloud Code) is not deployed or verified end to end. The death screen's "Sending results to the server..." depends on it, and so do the shop and Fight Pass.
- The Blender MCP connector timed out, so the local bridge was used instead.
- `tools/__pycache__/` is untracked Python cache. It was left out of the commit and should go in `.gitignore`.
- Logger: the Editor was ready, the scene was clean and Play Mode was stopped. The logger started Play Mode for the capture and stopped it afterwards. Note that Play Mode was started before the scene check finished. Zombies_Graybox was already the active scene, so nothing was changed.
