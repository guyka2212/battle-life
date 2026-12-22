# QA milestone pass, 2026-12-22

Base: main at 0d57492. Only log commits landed after it, plus one deletion described under "Side effects". No game code, scenes or assets were changed by QA.

**Verdict: not ready.** One blocker: after starting any match from the menu, the controls do nothing until you press Esc twice.

Counts: 1 blocker, 14 major (12 bugs, 2 design/balance), 20 minor, 4 suspected.

## How it was tested

- "Input" means simulated keyboard/mouse through the Input System, or simulated UI clicks. "Script" means calling the game's own methods or placing objects from a script. No human played, so feel and fun notes are limited.
- All match ends, purchases, claims and cash-outs ran in Preview.
- Multiplayer: the editor as host and a fresh QA build as client, on one PC (GTX 1650).
- Numbers taken while another game was using the GPU were thrown away.

## Result table

| Area | Result | Notes |
|---|---|---|
| EditMode tests | PASS | 134 passed, 0 failed, 0 skipped. There are no PlayMode tests. |
| 1 Lobby, settings, shop, pass, locker | PARTIAL | Clicks work, damage-number toggle survives a restart. No sound; Reset Defaults is wrong. |
| 1 Team colours | FAIL | Never on in a real match (gp-9). They work when team size is forced to 2 (tint.jpg). |
| 2 Zombies start from menu | FAIL | Blocker gp-1 |
| 2 Stages, 3 types, money, reload, switching, death, STOP, results, Play Again | PASS | Runner first seen at stage 3, Tank at stage 5 |
| 2 G armory | FAIL | Charges again for an owned gun |
| 2 ADS on 7 guns | FAIL | All centred, but Sniper and LMG views are blocked |
| 2 Slide, roll, blink | PASS | 250 random blinks: 212 done, 38 refused, none out of map or in geometry. Roof landing is gp-4. |
| 3 Battle: bots, loot, zone, G, placement, results | PASS | After the gp-1 workaround |
| 3 Battle "Play Again" clicked | PASS | After a win and after a loss: fresh points, 81 crates, controls work |
| 4 Damage numbers | PASS | Body 22 white, head 44 orange, kill red, shotgun 9 pellets merged to 108, hidden behind a wall |
| 4 HUD at 720p, 1080p, 1440p | PASS with minors | Tab, M, G, Esc, F3, red edges, low health, facing the sun |
| 5 Audio in matches | PASS with minors | 247 files, none silent or clipped; loudest mix peak 0.826 |
| 5 Audio in lobby | FAIL | Silent, no AudioListener |
| 6 Performance | MEASURED | See below. No target was given, so no pass/fail. |
| 7 LAN join, scene load, second match | PASS | Old "already been spawned" error not seen in 2 matches |
| 7 Party code join (Relay), two copies on one PC | PASS | Joined in 5.0 s; the copies signed in as different players |
| 7 Positions, zombie variants and types match | PASS | 7 of 7 zombies identical by network id |
| 7 Damage numbers only for the shooter | PASS | Both directions; the other side recorded 0 |
| 7 Client loot and G purchase in party Battle | PASS | Host saw the crate open; 3100 to 1900 points. Purchase by script. |
| 7 Teammate damage | PASS | Host shot the client teammate: 100 to 100 hp |
| 7 Client quits | PASS | Host keeps playing and scoring |
| 7 Host pauses | FAIL | gp-7 |
| 7 Host leaves | FAIL | gp-6 |
| QUIT button, alt-tab, real network lag, 3-4 players, two PCs, gamepad, live rewards | UNTESTED | See "Untested" |

## gp

### Blocker

**gp-1. All controls are dead after starting a match from the menu.**
Steps: open the game, PLAY SOLO (Zombies or Battle), try to move or shoot.
Expected: controls work. Actual: W moves 0.0 m, ammo stays 12.
Reproduced on 5 separate Zombies starts, Battle, and LAN/party matches on host and client, including the standalone build.
Cause: `MainMenu.Start` sets `GameInput.UiOpen = true` and nothing clears it on match start. Workaround: Esc twice. Play Again also clears it.

### Major

**gp-2. The lobby is silent.** Steps: open the menu, click buttons. Expected: music and clicks. Actual: silence, and "There are no audio listeners in the scene" logged about every frame.

**gp-3. Zombies hit through walls.** Steps: walker behind a 0.2 m solid test wall, 1.40 m away. Expected: no damage. Actual: 100 to 52 hp in 4 s. The attack only checks distance. Placed by script.

**gp-4. Roofs are a safe spot.** Steps: Zombies, stand near (-20, 0, 5), aim up at the roof, double Shift. Expected: refused, or zombies can reach you. Actual: you land at height 7.34; 9 zombies could not hurt the player in 15 s (roof.jpg). Farming kills from there is not proven: a 20 s try got 0.

**gp-5. The armory charges again for a gun you own.** Steps: G, buy Shotgun, click Shotgun again. Expected: blocked. Actual: $17300 to $16100, no new gun.

**gp-6. When the host leaves, the client is stranded.** Steps: join a party, start Battle, host stops. Expected: message and return to menu. Actual: the client stays in the map with no player, no menu, and Esc does nothing (mp_orphan_esc.jpg). It must be closed from outside the game. Seen once in this form. Code agrees: `GameHud.Update` returns early without a player, and nothing listens for a disconnect.

**gp-7. The host's pause freezes everyone.** Steps: LAN Zombies with 2 players, host presses Esc. Expected: the match goes on, or everyone sees a pause. Actual: zombies moved 0.00 m in 5 s on the client, with no message; 3.48 m in 3 s after resume. `GameHud.Toggle` sets timeScale 0 regardless of networking.

**gp-8. RESET DEFAULTS picks the lowest graphics ("Performant") and turns Fullscreen on.** Steps: Settings, RESET DEFAULTS. Expected: sensible defaults for the PC.

**gp-9. Team colours never appear.** Steps: 2-player party, Battle for Life. Expected: teammate blue, enemies red. Actual: normal skins for all, so friend and enemy look alike up close (team_compare.jpg). `MatchConfig.TeamSize` stays 1 and no code sets it, so team mode is off although the party is one squad.

**gp-10. Guns bought in the Shop do nothing in a match** (with ud). Steps in Preview: own the SMG, start a match. Actual: pistol only. From code: teleport effects and banners also cannot be equipped or used.

**gp-11. Battle for Life is the same every time.** Seed is always 42: same map, spawn and loot on each start.

**gp-12. A party cannot replay together** (design, with ud). After a party match the only button is MAIN MENU, which leaves the session.

**gp-13. Early Zombies is too easy** (balance). A scripted aimer that never moved took 0 damage through 8 stages in 393 s (156 kills). Its aim is steadier than a person's, so confirm with a real player.

### Minor

- Fire rate falls with frame rate: SMG set to 900 rpm gives 815 at 67 fps, 711 at 30, 600 at 20. Jump height varies too (1.21 m at 42 fps, 1.05 m at 15).
- Battle pause says "MATCH KEEPS RUNNING" but solo time is frozen.
- Crates can hold the starter pistol, which gives only 100 points.
- With Music and Effects at 0, ambience still plays; only Master mutes it.
- G, Tab and M panels open with no sound.
- Lobby gun ignores the equipped weapon skin.
- Party players fall forever while waiting in the lobby (y -78832 on the host).
- After leaving a LAN match and hosting LAN again, the lobby background was black (mp_lobby2.jpg). Seen once.
- Q, V, B and T are bound but do nothing.
- Warning "NetworkVariable is written to, but doesn't know its NetworkBehaviour yet" at each match start.

## md

**md-1 (major). Longbow Sniper sight is an opaque orange disc**, so the target is invisible (ads_compare.jpg, left). Steps: get the Sniper, hold right-click. Suspected cause: the lens uses an opaque glow material. With gp.

**md-2 (major). LMG sight is blocked** by the front part/carry handle (ads_compare.jpg). Steps: get the LMG, hold right-click at a target. With gp.

Minor, known items confirmed:
- First-person right hand is dark and low. Visible in most shots, does not block play.
- No wind sway on foliage. Cosmetic.

## ud

- Minor: F3 values are cut off at the bottom at all three resolutions (f3.jpg).
- Minor: the F2 "saved" message covers the vitals panel (f2.jpg).
- Minor: the G menu says "CHOOSE 1 OF 0 UPGRADED WEAPONS" when you cannot afford any (b_g_poor.jpg).
- Minor: inventory says items appear "ONCE ONLINE" while online.
- Minor: Fight Pass weapon pictures are squashed.
- Minor: buying has no confirmation step.
- Minor: a bad party code shows a raw technical error, cut off on screen (join.jpg).
- Minor (known): weapon skins are saved on this PC only.
- Shared with gp: gp-10, gp-12.

## Suspected, not confirmed

- On the first party results screen, MAIN MENU did not respond to simulated clicks on the host, and the client had not left 3 s after its click. Calling the same leave function on the host works. This may be the test tool; click it by hand.
- Lobby soldier's legs look bent wrongly (impression only).
- Unfair Battle deaths: a pistol bot 10 m away takes a still player from 100 to 12 hp in 5.0 to 9.4 s. Reads as fair, but no human tried it.
- One "(504) Gateway Timeout" from Cloud Code about 40 s after a Play start, probably the menu's profile read. Happened once.

## Performance

GTX 1650, 1920x1080, High Fidelity, V-Sync off. "1% low" is the slow-frame time.

**Editor numbers**

| Scene | Average | 1% low | GC per frame |
|---|---|---|---|
| Zombies, empty map | 17.80 ms (56 fps) | 20.09 ms | 14.3 KB |
| Zombies, 9 zombies | 18.38 ms (54 fps) | 51.29 ms (19 fps) | 19.2 KB |
| Zombies, 24 horde | 20.80 ms (48 fps) | 55.66 ms (18 fps) | 14.9 KB |
| Zombies, 24 horde and AR fire | 16.80 ms (60 fps) | 27.59 ms | 16.0 KB |
| Battle, start | 25.49 ms (39 fps) | 46.71 ms (21 fps) | 20.6 KB |
| Battle, 6 alive | 19.74 ms (51 fps) | 26.34 ms | 18.6 KB |

**Development build** (editor open and idle on the same GPU, so a clean PC should do better)

| Scene | Average | 1% low | GC per frame |
|---|---|---|---|
| Zombies, 9 zombies | 23.22 ms (43 fps) | 42.22 ms (24 fps) | 5.8 KB |
| Zombies, 24 horde | 19.80 ms (51 fps) | 22.56 ms (44 fps) | 6.1 KB |
| Zombies, 24 horde and AR fire | 19.53 ms (51 fps) | 22.34 ms (45 fps) | 6.9 KB |
| Battle, start | 22.93 ms (44 fps) | 34.23 ms (29 fps) | 10.3 KB |
| Battle, 16 alive | 21.18 ms (47 fps) | 25.79 ms (39 fps) | 16.1 KB |

The runs are single and vary: an earlier editor run with 9 zombies averaged 23.16 ms. The horde being faster than 9 zombies is within that noise or depends on the view, so do not read it as a gain.

## Console

- No gameplay exceptions seen.
- Error, once: Cloud Code 504 (above).
- Repeating: missing AudioListener in the lobby (gp-2).
- Warning at match start: NetworkVariable (gp minor).
- Once each: a websocket "FATAL" log when Play stopped after a party session, and "Failed to stop session: session was never started".

## Fun

- Good: movement is quick and blink feels strong on paper (10 m, clear rings, short cooldown). Damage numbers make hits easy to read. Low health is obvious.
- Boring: early Zombies asks nothing of you, and Battle never changes because of the fixed seed.
- Confusing: dead controls at the start, and shop guns that never show up.
- Friction: friends must rebuild the party after every match.

## Untested

- QUIT (does nothing in the editor; not clicked in the build), alt-tab, gamepad.
- Two PCs, real lag, 3-4 players, client crash during loading.
- Full Battle to the end in a party, and party results in Battle.
- Live saving of rewards, purchases and claims: blocked by the account rule.
- First-hand feel: no human played.

## Side effects of this pass

- **Live database:** loading the menu calls the live `GetProfile` before Preview can be switched on, also in the build with the preview flag. That call creates a player row and default items for a new sign-in. The QA build signed in as a different anonymous player, so it very likely added one empty player to the live database. Not checked in the database.
- No live match end, cash-out, purchase, equip or claim was made by QA. Two or three short party sessions were created. Between about 18:06 and 18:09 someone else used the editor and Preview was off afterwards; what was done then is unknown.
- **Deleted files:** making the QA build removed `Assets/Resources/PerformanceTestRunInfo.json`, `PerformanceTestRunSettings.json` and their `.meta` files. The logger's commit a1a12a0 then committed that deletion. They are test-run info, not game content. To restore: `git checkout 0d57492 -- Assets/Resources`.
- **Do not share `Builds/QA`:** it contains a local remote-control server (port 7900) for testing. It is git-ignored and not running.
