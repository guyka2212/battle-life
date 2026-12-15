using System.Text.Json.Nodes;
using Unity.Services.CloudCode.Apis;
using Unity.Services.CloudCode.Core;

namespace BattleLife.CloudCode;

public record ShopItem(string Id, string Kind, string Name, string Rarity, long Price, string? WeaponId);
public record Profile(string Name, long Money, long FightPassXp, List<string> OwnedItemIds, List<int> ClaimedTiers);
public record BuyResult(bool Success, string Message, long Money);
public record RewardResult(long MoneyAwarded, long XpAwarded, long Money, long FightPassXp);

public class BattleLifeEndpoints
{
    readonly IGameApiClient _api;
    public BattleLifeEndpoints(IGameApiClient api) => _api = api;

    async Task<TursoClient> Db(IExecutionContext ctx)
    {
        var url = await _api.SecretManager.GetSecret(ctx, "TURSO_DATABASE_URL");
        var token = await _api.SecretManager.GetSecret(ctx, "TURSO_AUTH_TOKEN");
        return new TursoClient(url.Value, token.Value);
    }

    static async Task<long> EnsurePlayer(TursoClient db, string unityId)
    {
        await db.QueryAsync("INSERT OR IGNORE INTO players (unity_player_id) VALUES (?)", unityId);
        var rows = await db.QueryAsync("SELECT id FROM players WHERE unity_player_id = ?", unityId);
        var id = rows[0]["id"].AsLong();
        await db.QueryAsync("INSERT OR IGNORE INTO player_items (player_id, item_id, source) VALUES (?, 'wpn_pistol_m9', 'default')", id);
        return id;
    }

    [CloudCodeFunction("GetProfile")]
    public async Task<Profile> GetProfile(IExecutionContext ctx)
    {
        var db = await Db(ctx);
        var pid = await EnsurePlayer(db, ctx.PlayerId!);
        var p = (await db.QueryAsync("SELECT name, money, fightpass_xp FROM players WHERE id = ?", pid))[0];
        var owned = (await db.QueryAsync("SELECT item_id FROM player_items WHERE player_id = ?", pid))
            .Select(r => r["item_id"].AsStr()).ToList();
        var claimed = (await db.QueryAsync(
            "SELECT tier FROM fightpass_claims c JOIN fightpass_seasons s ON s.id = c.season_id " +
            "WHERE c.player_id = ? AND date('now') BETWEEN s.starts AND s.ends", pid))
            .Select(r => (int)r["tier"].AsLong()).ToList();
        return new Profile(p["name"].AsStr(), p["money"].AsLong(), p["fightpass_xp"].AsLong(), owned, claimed);
    }

    [CloudCodeFunction("GetShop")]
    public async Task<List<ShopItem>> GetShop(IExecutionContext ctx)
    {
        var db = await Db(ctx);
        var rows = await db.QueryAsync(
            "SELECT id, kind, name, rarity, price, weapon_id FROM items WHERE in_shop = 1 AND price IS NOT NULL ORDER BY kind, price");
        return rows.Select(r => new ShopItem(r["id"].AsStr(), r["kind"].AsStr(), r["name"].AsStr(),
            r["rarity"].AsStr(), r["price"].AsLong(), r["weapon_id"]?.ToString())).ToList();
    }

    [CloudCodeFunction("BuyItem")]
    public async Task<BuyResult> BuyItem(IExecutionContext ctx, string itemId)
    {
        var db = await Db(ctx);
        var pid = await EnsurePlayer(db, ctx.PlayerId!);
        var s = db.OpenSession();
        try
        {
            await s.ExecuteAsync("BEGIN IMMEDIATE");
            var item = (await s.ExecuteAsync("SELECT price FROM items WHERE id = ? AND in_shop = 1 AND price IS NOT NULL", itemId)).Rows;
            if (item.Count == 0) { await s.ExecuteAsync("ROLLBACK"); return new BuyResult(false, "Item not for sale", await Money(db, pid)); }
            var price = item[0]["price"].AsLong();

            var ins = await s.ExecuteAsync("INSERT OR IGNORE INTO player_items (player_id, item_id, source) VALUES (?, ?, 'shop')", pid, itemId);
            if (ins.AffectedRows == 0) { await s.ExecuteAsync("ROLLBACK"); return new BuyResult(false, "Already owned", await Money(db, pid)); }

            var pay = await s.ExecuteAsync("UPDATE players SET money = money - ? WHERE id = ? AND money >= ?", price, pid, price);
            if (pay.AffectedRows == 0) { await s.ExecuteAsync("ROLLBACK"); return new BuyResult(false, "Not enough money", await Money(db, pid)); }

            await s.ExecuteAsync("COMMIT");
        }
        finally { await s.CloseAsync(); }
        return new BuyResult(true, "Purchased", await Money(db, pid));
    }

    [CloudCodeFunction("EndZombiesRun")]
    public async Task<RewardResult> EndZombiesRun(IExecutionContext ctx, int stageReached, int kills)
    {
        var db = await Db(ctx);
        var pid = await EnsurePlayer(db, ctx.PlayerId!);
        var money = Rewards.ZombiesMoney(stageReached, kills);
        var xp = Math.Min(money / 10, 2000);
        await db.QueryAsync("UPDATE players SET money = money + ?, fightpass_xp = fightpass_xp + ? WHERE id = ?", money, xp, pid);
        await db.QueryAsync("INSERT INTO match_results (player_id, mode, stage_reached, kills, xp_awarded, money_awarded) VALUES (?, 'zombies', ?, ?, ?, ?)",
            pid, stageReached, kills, xp, money);
        return await Totals(db, pid, money, xp);
    }

    [CloudCodeFunction("EndBattleMatch")]
    public async Task<RewardResult> EndBattleMatch(IExecutionContext ctx, int placement, int totalPlayers, int kills, int playersLeft)
    {
        var db = await Db(ctx);
        var pid = await EnsurePlayer(db, ctx.PlayerId!);
        var xp = Rewards.BattleXp(placement, totalPlayers, kills, playersLeft);
        var money = xp / 4;
        await db.QueryAsync("UPDATE players SET money = money + ?, fightpass_xp = fightpass_xp + ? WHERE id = ?", money, xp, pid);
        await db.QueryAsync("INSERT INTO match_results (player_id, mode, placement, total_players, players_left, kills, xp_awarded, money_awarded) VALUES (?, 'battle_for_life', ?, ?, ?, ?, ?, ?)",
            pid, placement, totalPlayers, playersLeft, kills, xp, money);
        return await Totals(db, pid, money, xp);
    }

    [CloudCodeFunction("ClaimFightPassTier")]
    public async Task<BuyResult> ClaimFightPassTier(IExecutionContext ctx, int tier)
    {
        var db = await Db(ctx);
        var pid = await EnsurePlayer(db, ctx.PlayerId!);
        var rows = await db.QueryAsync(
            "SELECT t.season_id, t.item_id FROM fightpass_tiers t JOIN fightpass_seasons s ON s.id = t.season_id " +
            "JOIN players p ON p.id = ? WHERE t.tier = ? AND date('now') BETWEEN s.starts AND s.ends AND p.fightpass_xp >= t.xp_required",
            pid, tier);
        if (rows.Count == 0) return new BuyResult(false, "Tier locked", await Money(db, pid));
        var season = rows[0]["season_id"].AsLong();
        var session = db.OpenSession();
        var claim = await session.ExecuteAsync("INSERT OR IGNORE INTO fightpass_claims (player_id, season_id, tier) VALUES (?, ?, ?)", pid, season, tier);
        await session.CloseAsync();
        if (claim.AffectedRows == 0) return new BuyResult(false, "Already claimed", await Money(db, pid));
        await db.QueryAsync("INSERT OR IGNORE INTO player_items (player_id, item_id, source) VALUES (?, ?, 'fightpass')", pid, rows[0]["item_id"].AsStr());
        return new BuyResult(true, "Claimed", await Money(db, pid));
    }

    static async Task<long> Money(TursoClient db, long pid) =>
        (await db.QueryAsync("SELECT money FROM players WHERE id = ?", pid))[0]["money"].AsLong();

    static async Task<RewardResult> Totals(TursoClient db, long pid, long money, long xp)
    {
        var p = (await db.QueryAsync("SELECT money, fightpass_xp FROM players WHERE id = ?", pid))[0];
        return new RewardResult(money, xp, p["money"].AsLong(), p["fightpass_xp"].AsLong());
    }
}

public class ModuleConfig : ICloudCodeSetup
{
    public void Setup(ICloudCodeConfig config) => config.Dependencies.AddSingleton(GameApiClient.Create());
}
