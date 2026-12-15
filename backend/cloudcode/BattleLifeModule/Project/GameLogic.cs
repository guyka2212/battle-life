namespace BattleLife.CloudCode;

public record ShopItem(string Id, string Kind, string Name, string Rarity, long Price, string? WeaponId);
public record Profile(string Name, long Money, long FightPassXp, List<string> OwnedItemIds, List<int> ClaimedTiers, string EquippedSkin);
public record BuyResult(bool Success, string Message, long Money);
public record RewardResult(bool Success, string Message, long MoneyAwarded, long XpAwarded, long Money, long FightPassXp);
public record MatchTicket(string RunId, string Mode);
public record FightPassTier(int Tier, long XpRequired, string ItemId, string ItemName, string Kind, string Rarity, bool Claimed, bool Unlocked);
public record FightPass(int SeasonId, string SeasonName, string Ends, long Xp, List<FightPassTier> Tiers);

/// <summary>Everything the Cloud Code endpoints do, against one player. Kept free of Unity
/// server types so it can be tested against a local SQLite stand-in for Turso.</summary>
public sealed class GameLogic
{
    public const string Zombies = "zombies";
    public const string BattleForLife = "battle_for_life";

    readonly TursoClient _db;
    readonly string _unityPlayerId;
    readonly Func<DateTimeOffset> _now;
    long _pid;

    public GameLogic(TursoClient db, string unityPlayerId, Func<DateTimeOffset>? now = null)
    {
        if (string.IsNullOrEmpty(unityPlayerId)) throw new ArgumentException("A signed-in player is required");
        _db = db;
        _unityPlayerId = unityPlayerId;
        _now = now ?? (() => DateTimeOffset.UtcNow);
    }

    long Now => _now().ToUnixTimeSeconds();

    /// Every player owns these from the start.
    public static readonly string[] DefaultItems = { "wpn_pistol_m9", "skin_char_recruit" };

    async Task<long> Pid()
    {
        if (_pid != 0) return _pid;
        await _db.QueryAsync("INSERT OR IGNORE INTO players (unity_player_id) VALUES (?)", _unityPlayerId);
        _pid = (await _db.QueryAsync("SELECT id FROM players WHERE unity_player_id = ?", _unityPlayerId))[0]["id"].AsLong();
        foreach (var item in DefaultItems)
            await _db.QueryAsync("INSERT OR IGNORE INTO player_items (player_id, item_id, source) VALUES (?, ?, 'default')", _pid, item);
        return _pid;
    }

    public async Task<Profile> GetProfile()
    {
        var pid = await Pid();
        var p = (await _db.QueryAsync("SELECT name, money, fightpass_xp, equipped_skin FROM players WHERE id = ?", pid))[0];
        var owned = (await _db.QueryAsync("SELECT item_id FROM player_items WHERE player_id = ? ORDER BY item_id", pid))
            .Select(r => r["item_id"].AsStr()).ToList();
        var claimed = (await _db.QueryAsync(
            "SELECT c.tier FROM fightpass_claims c JOIN fightpass_seasons s ON s.id = c.season_id " +
            "WHERE c.player_id = ? AND date('now') BETWEEN s.starts AND s.ends ORDER BY c.tier", pid))
            .Select(r => (int)r["tier"].AsLong()).ToList();
        return new Profile(p["name"].AsStr(), p["money"].AsLong(), p["fightpass_xp"].AsLong(), owned, claimed, p["equipped_skin"].AsStr());
    }

    /// Wears a character skin the player owns.
    public async Task<BuyResult> EquipSkin(string itemId)
    {
        var pid = await Pid();
        var done = await _db.QueryAsync(
            "UPDATE players SET equipped_skin = ? WHERE id = ? AND EXISTS (SELECT 1 FROM player_items pi JOIN items i ON i.id = pi.item_id " +
            "WHERE pi.player_id = ? AND pi.item_id = ? AND i.kind = 'character_skin') RETURNING id", itemId, pid, pid, itemId);
        return new BuyResult(done.Count > 0, done.Count > 0 ? "Equipped" : "You don't own that skin", await Money(pid));
    }

    public async Task<List<ShopItem>> GetShop()
    {
        var rows = await _db.QueryAsync(
            "SELECT id, kind, name, rarity, price, weapon_id FROM items WHERE in_shop = 1 AND price IS NOT NULL ORDER BY kind, price, id");
        return rows.Select(r => new ShopItem(r["id"].AsStr(), r["kind"].AsStr(), r["name"].AsStr(),
            r["rarity"].AsStr(), r["price"].AsLong(), r["weapon_id"]?.ToString())).ToList();
    }

    public async Task<BuyResult> BuyItem(string itemId)
    {
        var pid = await Pid();
        var s = _db.OpenSession();
        string? fail = null;
        try
        {
            await s.ExecuteAsync("BEGIN IMMEDIATE");
            var item = (await s.ExecuteAsync("SELECT price FROM items WHERE id = ? AND in_shop = 1 AND price IS NOT NULL", itemId)).Rows;
            if (item.Count == 0) fail = "Item not for sale";
            else
            {
                var price = item[0]["price"].AsLong();
                var ins = await s.ExecuteAsync("INSERT OR IGNORE INTO player_items (player_id, item_id, source) VALUES (?, ?, 'shop')", pid, itemId);
                if (ins.AffectedRows == 0) fail = "Already owned";
                else
                {
                    var pay = await s.ExecuteAsync("UPDATE players SET money = money - ? WHERE id = ? AND money >= ?", price, pid, price);
                    if (pay.AffectedRows == 0) fail = "Not enough money";
                }
            }
            await s.ExecuteAsync(fail == null ? "COMMIT" : "ROLLBACK");
        }
        finally { await s.CloseAsync(); }
        return new BuyResult(fail == null, fail ?? "Purchased", await Money(pid));
    }

    /// Opens a run for a new match and closes (without reward) any run the player left open.
    public async Task<MatchTicket> StartMatch(string mode)
    {
        if (mode != Zombies && mode != BattleForLife) throw new ArgumentException("Unknown mode");
        var pid = await Pid();
        var runId = Guid.NewGuid().ToString("N");
        var now = Now;
        var s = _db.OpenSession();
        try
        {
            await s.ExecuteAsync("BEGIN IMMEDIATE");
            await s.ExecuteAsync("UPDATE match_runs SET ended_at = ?, voided = 1 WHERE player_id = ? AND ended_at IS NULL", now, pid);
            await s.ExecuteAsync("INSERT INTO match_runs (id, player_id, mode, started_at) VALUES (?, ?, ?, ?)", runId, pid, mode, now);
            await s.ExecuteAsync("COMMIT");
        }
        finally { await s.CloseAsync(); }
        return new MatchTicket(runId, mode);
    }

    /// Closes the run once. Returns how long it lasted, or null when it can't pay out.
    async Task<(long? elapsed, string message)> CloseRun(TursoClient.Session s, long pid, string runId, string mode)
    {
        var now = Now;
        var run = (await s.ExecuteAsync(
            "SELECT started_at FROM match_runs WHERE id = ? AND player_id = ? AND mode = ? AND ended_at IS NULL",
            runId, pid, mode)).Rows;
        if (run.Count == 0) return (null, "No open match");
        var elapsed = now - run[0]["started_at"].AsLong();
        var close = await s.ExecuteAsync("UPDATE match_runs SET ended_at = ? WHERE id = ? AND ended_at IS NULL", now, runId);
        if (close.AffectedRows == 0) return (null, "No open match");
        if (elapsed > Rewards.MaxRunSeconds) return (null, "Match expired");
        return (Math.Max(0, elapsed), "Rewarded");
    }

    public async Task<RewardResult> EndZombiesRun(string runId, int stageReached, int kills)
    {
        var pid = await Pid();
        long money = 0, xp = 0;
        string msg;
        var s = _db.OpenSession();
        try
        {
            await s.ExecuteAsync("BEGIN IMMEDIATE");
            var (elapsed, m) = await CloseRun(s, pid, runId, Zombies);
            msg = m;
            if (elapsed is long secs)
            {
                var (stage, k) = Rewards.CapZombies(stageReached, kills, secs);
                money = Rewards.ZombiesMoney(stage, k);
                xp = Math.Min(money / 10, 2000);
                await s.ExecuteAsync("UPDATE players SET money = money + ?, fightpass_xp = fightpass_xp + ? WHERE id = ?", money, xp, pid);
                await s.ExecuteAsync("INSERT INTO match_results (player_id, mode, stage_reached, kills, xp_awarded, money_awarded) VALUES (?, 'zombies', ?, ?, ?, ?)",
                    pid, stage, k, xp, money);
            }
            await s.ExecuteAsync("COMMIT");
        }
        finally { await s.CloseAsync(); }
        return await Totals(pid, msg == "Rewarded", msg, money, xp);
    }

    public async Task<RewardResult> EndBattleMatch(string runId, int placement, int totalPlayers, int kills, int playersLeft)
    {
        var pid = await Pid();
        long money = 0, xp = 0;
        string msg;
        var s = _db.OpenSession();
        try
        {
            await s.ExecuteAsync("BEGIN IMMEDIATE");
            var (elapsed, m) = await CloseRun(s, pid, runId, BattleForLife);
            msg = m;
            if (elapsed is long secs)
            {
                xp = Rewards.CappedBattleXp(placement, totalPlayers, kills, playersLeft, secs);
                money = xp / 4;
                await s.ExecuteAsync("UPDATE players SET money = money + ?, fightpass_xp = fightpass_xp + ? WHERE id = ?", money, xp, pid);
                await s.ExecuteAsync("INSERT INTO match_results (player_id, mode, placement, total_players, players_left, kills, xp_awarded, money_awarded) VALUES (?, 'battle_for_life', ?, ?, ?, ?, ?, ?)",
                    pid, placement, totalPlayers, playersLeft, kills, xp, money);
            }
            await s.ExecuteAsync("COMMIT");
        }
        finally { await s.CloseAsync(); }
        return await Totals(pid, msg == "Rewarded", msg, money, xp);
    }

    public async Task<FightPass?> GetFightPass()
    {
        var pid = await Pid();
        var season = await _db.QueryAsync(
            "SELECT id, name, ends FROM fightpass_seasons WHERE date('now') BETWEEN starts AND ends ORDER BY id DESC LIMIT 1");
        if (season.Count == 0) return null;
        var sid = season[0]["id"].AsLong();
        var xp = (await _db.QueryAsync("SELECT fightpass_xp FROM players WHERE id = ?", pid))[0]["fightpass_xp"].AsLong();
        var rows = await _db.QueryAsync(
            "SELECT t.tier, t.xp_required, t.item_id, i.name, i.kind, i.rarity, " +
            "(SELECT COUNT(*) FROM fightpass_claims c WHERE c.player_id = ? AND c.season_id = t.season_id AND c.tier = t.tier) AS claimed " +
            "FROM fightpass_tiers t JOIN items i ON i.id = t.item_id WHERE t.season_id = ? ORDER BY t.tier", pid, sid);
        var tiers = rows.Select(r => new FightPassTier((int)r["tier"].AsLong(), r["xp_required"].AsLong(), r["item_id"].AsStr(),
            r["name"].AsStr(), r["kind"].AsStr(), r["rarity"].AsStr(), r["claimed"].AsLong() > 0, xp >= r["xp_required"].AsLong())).ToList();
        return new FightPass((int)sid, season[0]["name"].AsStr(), season[0]["ends"].AsStr(), xp, tiers);
    }

    public async Task<BuyResult> ClaimFightPassTier(int tier)
    {
        var pid = await Pid();
        string? fail = null;
        var s = _db.OpenSession();
        try
        {
            await s.ExecuteAsync("BEGIN IMMEDIATE");
            var rows = (await s.ExecuteAsync(
                "SELECT t.season_id, t.item_id FROM fightpass_tiers t JOIN fightpass_seasons s ON s.id = t.season_id " +
                "JOIN players p ON p.id = ? WHERE t.tier = ? AND date('now') BETWEEN s.starts AND s.ends AND p.fightpass_xp >= t.xp_required",
                pid, tier)).Rows;
            if (rows.Count == 0) fail = "Tier locked";
            else
            {
                var claim = await s.ExecuteAsync("INSERT OR IGNORE INTO fightpass_claims (player_id, season_id, tier) VALUES (?, ?, ?)",
                    pid, rows[0]["season_id"].AsLong(), tier);
                if (claim.AffectedRows == 0) fail = "Already claimed";
                else await s.ExecuteAsync("INSERT OR IGNORE INTO player_items (player_id, item_id, source) VALUES (?, ?, 'fightpass')",
                    pid, rows[0]["item_id"].AsStr());
            }
            await s.ExecuteAsync(fail == null ? "COMMIT" : "ROLLBACK");
        }
        finally { await s.CloseAsync(); }
        return new BuyResult(fail == null, fail ?? "Claimed", await Money(pid));
    }

    async Task<long> Money(long pid) =>
        (await _db.QueryAsync("SELECT money FROM players WHERE id = ?", pid))[0]["money"].AsLong();

    async Task<RewardResult> Totals(long pid, bool ok, string msg, long money, long xp)
    {
        var p = (await _db.QueryAsync("SELECT money, fightpass_xp FROM players WHERE id = ?", pid))[0];
        return new RewardResult(ok, msg, money, xp, p["money"].AsLong(), p["fightpass_xp"].AsLong());
    }
}
