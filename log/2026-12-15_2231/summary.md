# Battle Life log — 2026-12-15 22:31

**Progress: 59.3%** (64 of 108 weighted milestone points done; up from 54.6% at 22:03)

## What changed since the last log (22:03)
Seven commits, plus one uncommitted file:

- `1b155c9 md: art_env walls+cover`: sci-fi walls 2 m / 4 m (straight, window, door, damaged), a corner pillar and an L corner, jersey barriers (whole and damaged), sandbag line and curve, low ruined walls. LOD0-2, HDRP textures (concrete wall, sandbag, sci-fi panel, metal trim), box colliders in `EnvColliders.json`.
- `211a691 md: movie zombie shamble`: `A_Zombie_Walk` redone for each zombie type: Walker (drags a leg, lurches, reaches and claws, 1.70 s), Runner (lurching stagger and stumble, 1.20 s), Tank (both feet scrape, one arm hangs and swings, 2.00 s).
- `106a95a gp: md's animated soldier and zombies in matches (CharacterAnimator)`: one animation graph per character (idle/walk blend by speed, upper-body fire layer, crouch and slide poses, death clip, revive) on the local player, remote players, bots and every zombie. Head and body hit boxes now sit on the real models. New `CharacterAnimTests.cs` (216 lines); gp reports 44 EditMode tests passing. Screenshots in `log/animations/`. gp marked the **animations** milestone done in `progress.json`.
- `3268f2f md: art_env buildings`: ruined two-floor outpost (inside stairs, collapsed roof corner), wide one-floor outpost (open inside, caved roof), watch tower (switchback stairs, 6 m platform). LOD0-2, colliders including stair ramps.
- `5465121 gp: each zombie type plays its own movie shamble`: wires md's three new walk clips to the matching zombie. Also adds a game clip `log/2026-12-15_2203/game/clip_222557.mp4`.
- `19c202d md: art_env foliage`: three grass clumps on alpha cards (under 300 triangles each), two bushes, two dead trees and a living tree, small/medium/large rocks. Wind data in vertex colours.
- `95a8b24 md: art_env props`: sci-fi and wooden crates, painted and rusted barrels, a burned car wreck, a street light (glowing) and a broken bent one, small and large debris piles.
- Uncommitted, picked up by this log as-is: **gp** is changing `Scripts/Weapons/ViewModel.cs` (+11/-7). The red dot is now added for every gun. Guns that have md's new glass sight keep it, and only older guns get the code-built holo frame. The dot also moves slightly behind the glass so the two don't flicker. Also `log/2026-12-15_2203/game/clip_222543.mp4` (another test clip recorded at 22:25, not yet committed) and the `.meta` files Unity made for md's new environment models.

## In plain words
This was a big half hour. md finished the full set of environment models: walls, cover, buildings, a watch tower, grass, bushes, trees, rocks and props. md also gave each zombie type its own movie-style shamble. gp put md's animated soldier and zombies into real matches, so characters now walk, shoot, crouch, slide and die with real animations. Zombies in the game shots are md's models, not capsules. The new environment models are not placed in any level yet, so the maps still use gray blocks.

## Milestone check
- **animations → done** (5 points), flipped by gp with evidence: code in `Scripts/Characters/`, new EditMode tests (gp reports 44 passing), checked in both graybox scenes, offline and through the networked host, plus screenshots in `log/animations/`. The logger's own shots also show md's animated zombie models in the match. Not yet tested: the view from a second machine, and the third-person body always holds the rifle, whatever gun is equipped.
- **art_env** stays open. All the assets exist, but none are placed in a level yet, so nobody has seen them working in the game.
- **art_chars** stays open (weapons and skins are still being reworked).

## Media
- `game/`: `play_1.jpg`, `play_2.jpg`, `play_3.jpg` from Zombies_Graybox, Stage 1. Unity was **already in Play Mode** when the logger ran (started by the owner or gp), so the logger only took screenshots. It did not record a clip and did not stop Play Mode. The player was dead, so the shots show the "YOU DIED" debrief over md's animated zombie models, the HUD (vitals 0/100, M9 Sidearm 12/12, $500 credits) and the graybox map.
- `ui/`: empty. UI is IMGUI graybox (no UI Toolkit screens under `Assets/_BattleLife/UI`); HUD visible in game shots.
- `blender/`: `viewport.jpg`, md's current Blender viewport, a close-up of the sci-fi outpost walls with the large debris pile selected (`SM_Prop_DebrisPile_Large_LOD0`, 170 objects in the scene). Taken with `tools/blender_bridge.py` through the Blender MCP extension on localhost:9876, because the Claude Blender MCP connector timed out again.

## Code stats
| Folder | C# files | Lines |
|---|---|---|
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 778 (+15) |
| Scripts/Characters | 4 (+2) | 629 (+428) |
| Scripts/Core | 11 | 630 (+14) |
| Scripts/Debug | 1 | 69 |
| Scripts/Editor | 2 | 395 (+19) |
| Scripts/Lobby | 2 | 677 (-41) |
| Scripts/Network | 8 | 577 (+30) |
| Scripts/Player | 5 | 467 |
| Scripts/UI | 4 | 1475 |
| Scripts/Weapons | 5 | 434 (+4) |
| Scripts/Zombies | 2 | 336 (+1) |
| **Scripts total** | **51** (+2) | **6706** (+470) |
| Tests/EditMode | 4 (+1) | 495 (+216) |
| backend/ (Cloud Code + tests, without bin/obj) | 6 | 941 |

## Blocked / waiting on the owner
- Backend live use: run `schema.sql` and `seed.sql` in Turso, add the `TURSO_DATABASE_URL` / `TURSO_AUTH_TOKEN` Cloud Code secrets, and upload `BattleLifeModule.ccm`. Until then Shop, Fight Pass and Locker work in preview mode only (the death screen says "offline - not saved: link Unity services to save rewards").
- Online friend lobby (Relay): still needs a real Host/Join test over Relay.
- Claude's Blender MCP connector times out (the Blender add-on shows "Update available: 2.8"); the logger used the local bridge instead.

## Milestones
Done: repo, packages, player, teleport, weapons, tools, zombies, backend, shop_pass, br, animations (64 points).
Open: lobby (8), ui (8), art_env (8), art_chars (8), audio_vfx (4), qa (6), release (2).
