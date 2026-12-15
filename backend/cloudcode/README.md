# Battle Life — Cloud Code module (Unity servers ↔ Turso)

The game never talks to Turso directly. It calls these Cloud Code functions; only this module holds the Turso credentials.

Functions: `GetProfile`, `GetShop`, `BuyItem(itemId)`, `EndZombiesRun(stageReached, kills)`, `EndBattleMatch(placement, totalPlayers, kills, playersLeft)`, `ClaimFightPassTier(tier)`.

## One-time setup (owner)
1. Apply the schema and seed to the `battel-life` DB:
   `turso db shell battel-life < backend/turso/schema.sql` then `... < backend/turso/seed.sql`
2. Create a token: `turso db tokens create battel-life` and get the URL: `turso db show battel-life --url`.
3. In the Unity Dashboard → your project → Cloud Code → Secrets, add `TURSO_DATABASE_URL` and `TURSO_AUTH_TOKEN`. Never commit them.
4. Deploy: `dotnet publish BattleLifeModule/Project -c Release` and deploy with the UGS CLI (`ugs deploy BattleLifeModule.ccmr`) or from the Unity Editor's Deployment window.
