# Battle Life log — 2026-12-15 16:31

**Progress: 49.1%** (up from 43.5%; 53 of 108 weight points done, from `log/progress.json`)

## What changed since the last log (14:31)
Commits since `log: 2026-12-15 14:31` (`git log 2e9b906..HEAD`):
- `b0107c3` md: zombie v4 faces. The zombies get a bony jaw, a real mouth cavity, teeth set in gums, eyeballs with lids and thinner necks. Walker, Runner and Tank were re-exported.
- `e5ca68d` backend: the Cloud Code module now builds and is tested.
  - New `GameLogic.cs` (+227 lines) and `Rewards.cs`. The endpoints were slimmed down to call into them.
  - The tests are `GameLogicTests.cs` and a `FakeTurso` SQLite stand-in that speaks the Turso protocol.
  - There is an anti-farm check on match results, and the Fight Pass can be read.
  - `schema.sql` was extended.
  - On the client, `BackendService.cs` grew by about 50 lines, with small fixes to the HUD and arenas.
  - `progress.json`: the **backend** milestone was flipped to done. The evidence: the module builds, 21 xUnit tests pass and 25 Unity EditMode tests pass.
- `15a78da` backend: the Cloud Code `.csproj`/`.sln` are now tracked (the Unity `.gitignore` was dropping them).
- `a3d3ac0` md: the player character **SK_Player_Soldier** (LOD0-2, weapon sockets, a shared 21-bone rig) plus 6 skins (Recruit, Arctic, Desert Ops, Crimson Vanguard, Neon Cyan, Apex Warden) in `CharacterSkins.json`. There are 9 review renders in `log/blender/`, and the generator script is `tools/blender_scripts/chr_player_soldier.py` (935 lines).
- Uncommitted: nothing besides this log folder.

## In plain words
The server side of the game works now, at least on this machine. The code that saves match results, pays rewards, blocks reward farming and reads the Fight Pass compiles, and its tests pass. It is not live on Unity's servers yet. The 3D artist also built the player soldier with six outfits and gave the zombies proper faces. The playable level still shows gray boxes, because the new models are not placed in the game yet.

## Media
- `game/zombies_1.png`, `zombies_2.png`, `zombies_3.png`: Zombies_Graybox in Play Mode at 1600x900 with the HUD (Stage 1, 9 hostiles, $500, M9 Sidearm 12/12). About 0.27 MB each.
- `game/clip_163233.mp4`: 10 s Play Mode clip (~0.7 MB).
- `blender/viewport.png`: 3D viewport of the open Blender session. It has 54 objects and is unsaved. It shows the sci-fi outpost with the new `SK_Player_Soldier_Rig` selected on the stairs. It was taken through `tools/blender_bridge.py` (port 9876) because the Blender MCP connector timed out for this session.
- UI: there are no UI Toolkit screens under `Assets/_BattleLife/UI`. The UI is IMGUI graybox, and the HUD is visible in the game shots.

## Code stats
| Folder | C# files | Lines |
|---|---|---|
| Scripts/Backend | 1 | 101 |
| Scripts/BattleRoyale | 5 | 763 |
| Scripts/Core | 11 | 615 |
| Scripts/Debug | 1 | 69 |
| Scripts/Editor | 1 | 165 |
| Scripts/Network | 8 | 507 |
| Scripts/Player | 5 | 420 |
| Scripts/UI | 3 | 1089 |
| Scripts/Weapons | 3 | 236 |
| Scripts/Zombies | 2 | 335 |
| **Scripts total** | **40** | **4300** |
| backend/ (Cloud Code + tests) | 6 | 874 |

(There are 42 C# files under `Assets/_BattleLife` in total.)

## Milestones
- **backend** is done. gp flipped it in `e5ca68d`, with build and test evidence. The logger did not re-run those tests.
- **art_chars** stays not done. The player, 6 skins, the 3 zombies and the weapons all exist, but none has had an mt review or been placed in a scene.

## Blocked / issues
- Backend deploy needs the owner to:
  - run `schema.sql` and `seed.sql` in Turso;
  - add the `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN` Cloud Code secrets;
  - upload `BattleLifeModule.ccm`.

  Until then, the shop, the Fight Pass and match results do not work end to end.
- Lobby/Relay online play needs the project linked to Unity Cloud. LAN co-op works.
- md's art (the player, skins, v4 zombies, outpost, environment kit, weapons) still needs an mt review and gp integration into the playable scenes.
- The Blender MCP connector timed out again, so the local bridge was used instead.
- Logger: the Editor was ready, Zombies_Graybox was already the active scene, nothing was dirty and Play Mode was stopped. The logger started Play Mode for the capture and stopped it afterwards. The scene was left clean.
