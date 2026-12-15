# Battle Life

FPS built in Unity 6 (HDRP). Two modes:

- **Zombies** — survive stages, earn money, upgrade and buy weapons, press **STOP** to cash out (payout grows with the stage reached). Co-op lobby with friends.
- **Battle for Life** — battle royale, solo or with friends. Earn points in the match and press **G** to pick one of 3 better guns you can afford.

Signature move: **double Shift = teleport** (4–10 m, through walls into free space, 0.7 s cooldown, blue rings where you left and where you land).

## Controls
WASD move · Mouse look · LMB fire · RMB aim · R reload · Tab inventory · G upgrades · M map · Esc menu · F2 screenshot · F3 debug data · F5 1st/2nd/3rd person · Shift sprint · Shift×2 teleport · Ctrl sneak · Ctrl×2 roll · Space jump · E interact · 1-3 / wheel weapons

## Project layout
- `Assets/_BattleLife/` — game code (`Scripts/`), scenes, art (from Blender), UI, tests
- `backend/turso/` — database schema and seed (Turso)
- `backend/cloudcode/` — Unity Cloud Code module; the only thing that talks to Turso
- `.claude/agents/` — the AI team: md (modeler), mt (model tester), gp (programmer), ud (UI), qa (tester), logger
- `log/` — progress log every 25 minutes (screenshots, clips, summary, % complete)

## Updates
On start the game checks the latest GitHub Release of this repo; if its tag is newer than the game version it shows the UPDATE popup.
