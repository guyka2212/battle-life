# Battle Life — Cloud Code module (Unity servers ↔ Turso)

The game never talks to Turso directly. It calls these Cloud Code functions on module `BattleLifeModule`; only this module holds the Turso credentials, and all reward maths runs here.

| Function | What it does |
|---|---|
| `GetProfile` | Money, Fight Pass XP, owned items, claimed tiers (creates the player on first call) |
| `GetShop` | Items for sale (Fight Pass exclusives are never sold) |
| `BuyItem(itemId)` | One transaction: grant item + charge money, or nothing |
| `StartMatch(mode)` | Opens a run (`zombies` / `battle_for_life`) and voids any run left open; returns `runId` |
| `EndZombiesRun(runId, stageReached, kills)` | Pays once per run; stage and kills are capped by how long the run really lasted |
| `EndBattleMatch(runId, placement, totalPlayers, kills, playersLeft)` | Same for Battle for Life; matches under 60 s earn participation XP only |
| `EquipSkin(itemId)` | Wear a character skin the player owns (`players.equipped_skin`) |
| `GetFightPass` | Current season, tiers, unlocked / claimed state |
| `ClaimFightPassTier(tier)` | One transaction: record the claim + grant the item |

Anti-farming: a reward needs a run the server opened for that player, can be claimed once, and is capped by elapsed server time (one zombie stage per 15 s at most, 1.5 kills/s, runs expire after 4 h). Only one run per player can be open.

Character skin item ids are `skin_char_` + the lower-case skin id in `Assets/_BattleLife/Art/Models/Characters/CharacterSkins.json` (a test enforces this). Every player starts with `wpn_pistol_m9` and `skin_char_recruit`.

**Preview mode (game side):** when the module isn't reachable, the Shop/Fight Pass screen offers OPEN PREVIEW, which answers every call from `PreviewStore.cs` in memory with made-up money and XP. Nothing is saved and matches pay nothing. Launch straight into it with `-bl-store-preview`.

## Layout
- `BattleLifeModule/Project` — the module (net6.0). `GameLogic.cs` holds the logic; `BattleLifeEndpoints.cs` are thin Cloud Code wrappers; `TursoClient.cs` speaks Turso's HTTP (Hrana v2 pipeline) protocol.
- `BattleLifeModule/Tests` — xUnit tests. `FakeTurso` speaks the same HTTP protocol and runs the real `backend/turso/schema.sql` + `seed.sql` on an in-memory SQLite database.

## Build and test
```
dotnet test backend/cloudcode/BattleLifeModule/Tests
dotnet publish backend/cloudcode/BattleLifeModule/Project -c Release -r linux-x64 --self-contained false -o backend/cloudcode/dist/publish
```
Zip the contents of `dist/publish` and rename it `BattleLifeModule.ccm` (the folder is git-ignored).

## One-time setup (owner)
1. Apply the schema and seed to the `battel-life` DB (both are safe to re-run; re-running the schema adds new tables such as `match_runs`). In the Turso web dashboard open the database → **SQL console** (Shell), paste `backend/turso/schema.sql`, run it, then do the same with `seed.sql`. With the Turso CLI (Linux/macOS/WSL): `turso db shell battel-life < backend/turso/schema.sql`, then the same for `seed.sql`.
2. Create a database token (dashboard → database → **Create token**, or `turso db tokens create battel-life`) and copy the database URL (`libsql://battel-life-<you>.turso.io`).
3. Unity Cloud Dashboard → your project → **Cloud Code → Secrets**: add `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`. Never commit them or paste them into chat.
4. Unity Cloud Dashboard → **Cloud Code → Modules → Upload**, choose `backend/cloudcode/dist/BattleLifeModule.ccm`, and keep the module name `BattleLifeModule`. (Or with the UGS CLI: `ugs deploy backend/cloudcode/dist/BattleLifeModule.ccm`.)
5. Play a Zombies run and press STOP: the summary should show `+$… +… Fight Pass XP` instead of "offline", and the F3 overlay shows `Backend online`.
