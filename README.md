# Battle Life

FPS built in Unity 6 (HDRP). Two modes:

- **Zombies** — survive stages, earn money, upgrade and buy weapons, press **STOP** to cash out (payout grows with the stage reached). Co-op lobby with friends.
- **Battle for Life** — battle royale, solo or with friends. Earn points in the match and press **G** to pick one of 3 better guns you can afford.

Signature move: **double Shift = teleport** (4–10 m, through walls into free space, 0.7 s cooldown, blue rings where you left and where you land).

## Controls
WASD move · Mouse look · LMB fire · RMB aim · R reload · Tab inventory · G upgrades · M map · Esc menu · F2 screenshot · F3 debug data · F5 1st/2nd/3rd person · Shift sprint · Shift×2 teleport · Ctrl sneak · Ctrl×2 roll · Space jump · E interact · 1-3 / wheel weapons

## Playing with friends

Main menu → pick **Zombies** or **Battle for Life** →

- **PLAY SOLO**: offline, no account needed.
- **HOST PARTY**: creates a private Unity Session (Lobby + Relay) and shows a **party code**. Friends choose **JOIN PARTY** and type it. The host presses **START MATCH**. Up to 4 players.
- **LAN**: host or join by IP (port 7777), handy for testing without Unity Cloud.

Netcode for GameObjects, host-authoritative: the host runs zombies, bots, the zone, points and all damage. Each player moves their own character. Party play needs the Unity project linked to Unity Cloud with Relay and Lobby turned on.

Zombies co-op: money and kills are per player. A downed player comes back at the next stage, and the run ends when everyone is down or the host presses STOP. Battle for Life party: the whole party is one squad, and bots fill the other teams.

## Project layout
- `Assets/_BattleLife/` — game code (`Scripts/`), scenes, art (from Blender), UI, tests
- `backend/turso/` — database schema and seed (Turso)
- `backend/cloudcode/` — Unity Cloud Code module; the only thing that talks to Turso
- `.claude/agents/` — the AI team: md (modeler), mt (model tester), gp (programmer), ud (UI), qa (tester), logger
- `log/` — progress log every 25 minutes (screenshots, clips, summary, % complete)

## Updates
On start the game checks the latest GitHub Release of this repo; if its tag is newer than the game version it shows the UPDATE popup.
