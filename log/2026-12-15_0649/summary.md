# Battle Life — log 2026-12-15 06:49 — 7.4% complete

## Done in this session (first log)
- **Project set up**: git repo, Unity `.gitignore`, Git LFS for art files, folder layout under `Assets/_BattleLife/`.
- **AI team** written in `.claude/agents/`: md (modeler), mt (3D model tester), gp (programmer), ud (UI designer), qa (hard tester), logger.
- **Unity packages**: Netcode for GameObjects 2.14, Multiplayer Services 2.5.1 (Lobby/Relay/Matchmaker), Cloud Code 2.10.4, Cinemachine 3.1.8, Recorder 5.1.8, AI Navigation 2.0.17.
- **Database (Turso `battel-life`)**: schema for players, items (skins, weapon skins, weapons), owned items, Fight Pass seasons/tiers/claims, match results; seed with 7 weapons, skins, and Season 1 Fight Pass (6 exclusive items never sold in the shop).
- **Unity servers**: Cloud Code module (`GetProfile`, `GetShop`, `BuyItem`, `EndZombiesRun`, `EndBattleMatch`, `ClaimFightPassTier`). Rewards are calculated on the server; the game never sees the DB token.
- **Gameplay (graybox)**: movement (WASD, sprint, sneak, jump, double-Ctrl roll), F5 first/second/third person, **double-Shift teleport** (4–10 m, through walls into free space, 0.7 s cooldown, blue rings at both ends), 7 weapons with reload/recoil/upgrades, zombies (walker/runner/tank) with stages and money, G upgrade/buy menu, Tab inventory, M map, Esc pause with STOP cash-out, F2 screenshot, F3 debug overlay, GitHub UPDATE popup.
- **Tests**: 21 EditMode tests, all passing (teleport range/through walls/cooldown, double-tap, version check, payouts, upgrade offers).
- Verified in Play Mode: teleport moved exactly 10.00 m, second teleport blocked by cooldown, 2 rings spawned, zombies spawning.

## Code stats
| Area | Files | Lines |
|---|---|---|
| Core | 7 | 446 |
| Player | 5 | 415 |
| UI | 2 | 306 |
| Zombies | 2 | 237 |
| Weapons | 2 | 199 |
| Editor tools | 1 | 89 |
| Debug | 1 | 69 |
| Backend client | 1 | 61 |
| Tests | 1 | 147 |
| Cloud Code (server) | 3 | 295 |

## Not done yet / blocked
- Blender MCP not connected → no models yet (graybox only).
- Turso schema not applied and Cloud Code not deployed yet (needs the owner's Turso token in Unity Cloud secrets).
- Lobby/Relay co-op and Battle for Life mode: next.

## Media
- `game/zombies_graybox_fp.png` — first-person view of the zombies graybox arena with HUD.
