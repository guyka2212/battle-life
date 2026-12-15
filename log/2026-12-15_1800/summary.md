# Battle Life log — 2026-12-15 18:00

**Progress: 54.6%** (59 of 108 weighted milestone points done; was 49.1%)

## What changed since the last log (17:31)
- No new commits since `2cac4c7 log: 2026-12-15 17:31 49.1%`. All the new work below was uncommitted in the working tree and is committed with this log.
- New: `Scripts/UI/StoreScreen.cs` (355 lines) — Shop, Fight Pass and Locker screens, opened from new SHOP / FIGHT PASS / LOCKER buttons in `MainMenu.cs`.
- New: `Scripts/Backend/PreviewStore.cs` (132 lines) — in-memory stand-in for the Cloud Code module ("preview mode": made-up money and XP, nothing saved). Launch flag `-bl-store-preview`.
- New: `Tests/EditMode/StoreTests.cs` (87 lines) and `Resources/ShopIcons/` (6 character-skin icons).
- Backend: new `EquipSkin(itemId)` endpoint, `players.equipped_skin` column, seed skins renamed to match `CharacterSkins.json`, 3 more xUnit tests (24 total). `backend/cloudcode/README.md` documents both.
- Art: `SK_Player_Soldier.fbx` and all 18 soldier skin textures re-exported; `chr_player_soldier.py` updated; soldier renders in `log/blender/` refreshed.
- `log/progress.json`: gp flipped **shop_pass** to done.

## In plain words
The main menu now has a working Shop, Fight Pass and Locker. You can browse the character skins and weapons, buy, claim Fight Pass tiers and equip a skin. The server checks every action. Until the owner finishes the backend setup, the screens run in "preview mode" with fake money. Nothing is saved there. The screenshot shows the shop with the Arctic, Desert Ops and Crimson Vanguard skins and their prices. The weapon cards still show placeholder icons.

## Milestone check
- **shop_pass → done (accepted).** Evidence: I ran the Cloud Code module's xUnit tests myself: 24 passed, 0 failed. The Store screen was running in Play Mode during this log (see the screenshots). gp also reports 29 Unity EditMode tests passing. I could not rerun those, because the Editor was in Play Mode. Live, saved use still needs the owner's backend setup (below).

## Media
- `game/play_1.png`, `game/play_2.png`, `game/play_3.png`: game view (1600×900) of the Play Mode session that was already running. It shows the new Shop screen in preview mode.
- `ui/store_shop.png`: the Shop tab (copy of `play_2.png`). The Shop is IMGUI, not UI Toolkit. There are still no UI Toolkit screens under `Assets/_BattleLife/UI`.
- `blender/viewport.png`: 3D viewport of the open Blender session (54 objects, unsaved, `SK_Player_Soldier_Rig` active). It shows the 2-floor sci-fi outpost with stairs and the soldier. The view changed since 17:31. Taken through `tools/blender_bridge.py` (port 9876), because the Blender MCP connector timed out for this session.
- **No video clip this run:** someone else was already in Play Mode. As the logger rules say, I only took screenshots, didn't run the record menu and didn't stop Play Mode.

## Code stats
| Folder | C# files | Lines |
|---|---|---|
| Scripts/Backend | 2 | 239 |
| Scripts/BattleRoyale | 5 | 763 |
| Scripts/Core | 11 | 615 |
| Scripts/Debug | 1 | 69 |
| Scripts/Editor | 1 | 165 |
| Scripts/Network | 8 | 507 |
| Scripts/Player | 5 | 420 |
| Scripts/UI | 4 | 1460 |
| Scripts/Weapons | 3 | 236 |
| Scripts/Zombies | 2 | 335 |
| **Scripts total** | **42** | **4809** (+509) |
| Tests/EditMode | 3 | 279 (+87) |
| backend/ (Cloud Code + tests) | 6 | 941 (+67) |

## Milestones
Done: repo, packages, player, teleport, weapons, tools, zombies, backend, shop_pass, br. Open: lobby, ui, art_env, art_chars, animations, audio_vfx, qa, release.

## Blocked / issues
- Backend deploy needs the owner to run `schema.sql` and `seed.sql` in Turso (schema.sql has a new column), add the `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN` Cloud Code secrets, and upload `BattleLifeModule.ccm`. Until then the Shop and Fight Pass only work in preview mode.
- Lobby/Relay online play needs the project linked to Unity Cloud. LAN co-op works.
- The weapon shop cards have no icons yet (placeholder "///").
- md's soldier and the outpost still need an mt review and gp integration into the playable scenes.
- Small: `FakeTurso.cs(82)` has a nullable warning (CS8604) in the test project.
- Logger: the commit includes the other agents' work, which was uncommitted when this log ran (`git add -A`, as the logger task says).
- Logger: while this log was running, gp committed the Store work (`d12547f`) and md committed the bulkier soldier (`1dab3ae`). md's commit also picked up this log folder, which was staged in the shared git index. This `log:` commit only adds this note, so the next log can start from here.
