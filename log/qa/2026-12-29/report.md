# QA round 2, 2026-12-29

Tested on the version built at 07:50 (main at 07:54). The host ran in the editor, the client was a fresh development build on the same PC (127.0.0.1). Everything ran in Preview, so nothing was saved to the real account.
"Sure" means I saw it happen more than once or proved the cause. Frame times are not judged: Blender and a second Unity project were running.

## Ranked fix list

| # | Severity | Who | Problem |
|---|---|---|---|
| 1 | Blocker | gp | Host a match alone (LAN, both modes): no HUD, and Esc, G and STOP do nothing |
| 2 | Major | gp | A client crash closes the host: nobody can join it again (seen on LAN) |
| 3 | Major | gp | A client's roll does not dodge the giant's shockwave; the host's does |
| 4 | Major | gp | One Walker can shove a player around the map |
| 5 | Major | gp | The giant's entrance is behind the player and mostly hidden by a building |
| 6 | Major | gp, md | The giant is weak as a boss: he rarely hits a moving player; the crowd kills you |
| 7 | Medium | gp | Safe spots: on the ramp platform he never attacks, but you can shoot all of him |
| 8 | Medium | md, ud | The weak spot is not clear from the front, and up close his body hides the warnings |
| 9 | Medium | gp | Battle for Life end screen misses the winning kill |
| 10 | Minor | ud, md | Shop and Locker still show the old AR and the old soldiers |
| 11 | Minor | md | Sniper: the cross runs over the scope tube, and the view circle is small |
| 12 | Minor | gp, ud | Small things (listed below) |

### 1. Hosting alone gives no HUD and no menus (blocker)
- Steps: main menu, LAN, HOST ON LAN, START MATCH with nobody joined.
- Saw: no health, ammo, map, crosshair or giant bar. Esc and G open nothing, so you cannot pause, buy, cash out or leave. Moving works.
- Expected: the same HUD as PLAY SOLO.
- Cause (from the code): with no other client, `NetSpawner.WhenSceneLoaded` spawns the player at once. The `GameHud` object is made a few lines later in `GrayboxArena`, so `NetPlayer.OnNetworkSpawn` finds no HUD to bind.
- Sure: yes, every time; through the real menu once in Zombies and once in Battle for Life. HOST PARTY uses the same code, but I did not test it.
- Picture: `img/host_alone_no_hud.jpg`

### 2. After a client crash nobody can join the host (major)
- Steps: host and client in a match, end the client process (like a crash), start a client again and join.
- Saw: the client stays on "connecting to 127.0.0.1... waiting for the host to start" for about a minute, then fails. The host still says it is listening. 3 tries after 2 crashes, 0 joins.
- A normal mid-fight join works, and so does LEAVE and join again.
- Sure: yes on one PC over LAN. Not tested: Relay (parties), two PCs, and whether a third player who is still connected is cut off too.
- Cause not proven. My guess is the Windows UDP socket error when the other program disappears.
- Picture: `img/join_after_crash.jpg`

### 3. A client's roll does not dodge the shockwave (major)
- Steps: Body_Drop, roll so that you are rolling when it lands (1.62 s).
- Saw: host 1 of 1 well-timed rolls took no damage. Client: in 2 tries the host itself saw the client rolling at that moment, and the client still took 35.
- Cause: `BossAI.Airborne` asks for `PlayerMotor` state, which only exists for the host's own player. The roll flag is already sent in `NetPlayer.AnimState`.
- Jumping works for both. Sure: yes.

### 4. Walkers shove the player (major)
- Steps: wave 1, stand still, touch nothing.
- Saw: one Walker pushed the player along 27 m of path in 20 s, four Walkers 24 m, six 26 m. At wave 10 it was 56 m in 40 s.
- It did not push through walls or out of the map (6 wall spots tested).
- Likely cause: zombies walk to the player's exact position (no stopping distance), and the player's controller is pushed out of their colliders.
- Sure: yes about the shove, fairly sure about the cause.

### 5. The giant's entrance is not seen (major)
- Steps: debug start at wave 10, 8 matches in a row.
- Saw: he always landed 25 to 30 m away, behind the start view (0 of 8 in view). After turning to him, a building hid him at landing in 6 of 8.
- In real play the player can stand anywhere at wave 10, so it will differ. `PickEntry` does not check what the player can see.
- Idea: choose an entry the player can see, and shake or point the camera towards it.
- Picture: `img/entrance_after_landing.jpg`

### 6. The giant is not dangerous (major, balance)
A bot with imperfect aim fought him with full normal damage. It kept 9 m away and rolled when he attacked.

| Gun (upgrade level) | Aim | Result | Time | Damage from giant | Damage from zombies |
|---|---|---|---|---|---|
| Arc (3) | body | won | 19 s | 34 | 9 |
| AR (2) | body | won | 49 s | 30 | 18 |
| AR (2) | boils when visible | won | 51 s | 0 | 30 |
| LMG (1) | body | won | 53 s | 0 | 42 |
| AR (2) | face | died | 30 s | 0 | 100 |
| Pistol (0) | face | died | 30 s | 0 | 109 |
| SMG (2) | body | 70 % done | 69 s | 0 | 69 |
| Shotgun (2) | body | 52 % done | 69 s | 0 | 78 |

- He hit the bot twice in 8 fights. Walking backwards is enough against Hand_Slam and Sweep, and a sidestep against Worm_Strike.
- Both deaths came from the ordinary zombies.
- Aiming at the boils did not make the fight shorter (one run each).
- Aiming at the face does half damage, and it is the natural target.
- Fight length of 50 s is good. He needs a threat for players who keep their distance.
- Sure: yes that he missed my bot. A bot is not a person; let the owner judge the fun.

### 7. Safe spots (medium)
- On the ramp platform at (0, 4.3, 20): 0 attacks in two stays (24 s and 40 s), with nearly all of him open to shots. He stayed about 15 m away.
- Upper floors and roofs: no attacks either, but you usually cannot shoot him from there.
- Ground-floor rooms at (-24, -20) and (36, -4): Reach_In works and hurts (30 per hit).
- Inside the building at (-16, 16) he stood 8 m away for 18 s of 40 s and did not attack.
- Ordinary zombies do climb the platform, so it is only safe once they are dead.
- He freed himself from being stuck twice; I never saw him stuck for good.

### 8. Weak spot and warnings (medium)
- The boils sit behind and under him. From the front you see none. I only saw them glow from below or behind.
- Hand_Slam is clear: the arm goes high, 1.1 s warning. Up close (1.6 to 2.5 m) his body fills the screen and hides the arms, so Sweep and Body_Drop come as a surprise.
- Pictures: `img/giant_slam_readable.jpg`, `img/giant_on_top_of_player.jpg`

### 9. Battle for Life end screen misses the last kill (medium)
- Steps: win a solo match by killing the last enemy.
- Saw: KILLS 14 on the end screen, but the player had 15 kills (15 enemies).
- Cause: the match ends inside `TakeDamage`, before `DamageRouter.ApplyLocal` adds the kill. `ShowBattleSummary` sends the same short number to `EndBattleMatch`, so the reward is counted with one kill too few. Preview gives no reward, so I did not see the amount.
- Sure: yes. Seen in both matches I won (14 instead of 15, 8 instead of 9). Picture: `img/bfl_end.jpg`

### 10. Old pictures in Shop and Locker (minor)
- The Vanguard AR is still the old plain grey rifle. The four soldiers are still the old model with the old rifle. The other guns are new.
- Picture: `img/shop_old_pictures.jpg`

### 11. Sniper scope (minor)
- The black cross runs past the glass and over the inside of the tube. The visible circle is about 31 % of the screen width.
- Picture: `img/sniper_scope.jpg`

### 12. Small things
- The giant's kill shows as "ZOMBIE DOWN +$1500", not his name.
- Debug start at wave 10 gives $3200 only to the host; a client has $500. Someone who joins mid-fight also gets $500 and a pistol, and dies quickly.
- A match started with one player keeps 11,000 health for the giant when a second joins.
- At 960x540 the text BATTLE FOR LIFE is cut off in the menu.
- LAN lobby on the client: after it has joined, it still says "connecting to 127.0.0.1..." and shows only P1, not itself. While it is really still connecting, the bottom line already says CONNECTED. The host's lobby is right. Picture: `img/lobby_host_client.jpg`
- "NetPlayer_Host ... already been spawned" errors appear in the console when a host starts a match alone.

## What works
- **Giant online:** the client shows every clip 35 to 96 ms after the host (usually under 160 ms for a late joiner). All five attacks do their damage at the right moment: Hand_Slam 40, Worm_Strike 25, Sweep 30, Body_Drop 35, Reach_In 30 + 30. Roar at half health, Stagger, Hit and Death play on both. Bar maximum is 11,000 for one player and 18,700 for two. Both players got $1500. Damage numbers show on the client. Picture: `img/client_roar_stagger_death.jpg`
- **Joining in the middle of the fight:** right health, pose, wave and zombies.
- **Wave 11:** starts after 7 s, 39 zombies, no giant. **Wave 20:** giant has 17,600 health and pays $3000. **F3 + B** works; it jumps to the next wave that ends in 0 (11 became 20).
- **Seven guns:** sights are clear and the dot is centred. Reload times: pistol 1.2 s, SMG 1.8, AR 2.1, Arc 2.4, shotgun 2.6, sniper 3.0, LMG 4.2. All gun skins look right. Pictures: `img/sights.jpg`, `img/guns_skins_thirdperson.jpg`
- **Shop and Locker (Preview):** bought the AR, money went from 4000 to 1500, the Locker picked it, and Zombies started with it.
- **Walker:** walk, attack, hit and death look right on host and client. Picture: `img/walker_client.jpg`
- **Movement:** walk 4.9 m/s, sprint 8.4, sneak 2.3, slide 7.0 m in 1 s, roll 5.9 m, jump 1.34 m, blink 10.0 m with its cooldown. 25 random blinks, none into walls.
- **Zombies:** waves 1 to 4, G, Tab, M, Esc (game pauses), STOP and the result screen.
- **Battle for Life solo:** crate, points, G, victory screen, #16 of 16 after dying at once, PLAY AGAIN. Two full matches. Outside the zone I lost 11 health in 3.2 s. A bot at close range does about 110 damage in 12 s to a player who stands still.
- **EditMode tests:** 333 passed, 0 failed.

## Not tested
- Relay parties and two real PCs. Three players: memory fell to 1.1 GB with two clients, so I stopped.
- Real play from wave 1 to 10; I used the debug start and gave the bot its guns.
- Battle for Life with a client, and the late zones: both matches ended before phase 2.
- Walker foot sliding: my measurement was not reliable.
- Rewards on the live backend, on purpose.

## State I left
- Play Mode off, client closed, ForcePreview off, debug start cleared, scene clean, `Assets/Resources` restored, player settings as before.
- `Builds/QA` takes 1009 MB (598 MB before). It has a local test server inside, so never share it.
- `ProjectSettings/EditorSettings.asset` has an uncommitted change (`m_AsyncShaderCompilation` 1 to 0). It was there before I started, so I left it.
