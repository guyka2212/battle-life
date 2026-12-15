using BattleLife.CloudCode;
using Xunit;

namespace BattleLife.CloudCode.Tests;

public class GameLogicTests : IDisposable
{
    readonly FakeTurso _turso = new();
    DateTimeOffset _clock = new(2026, 12, 15, 12, 0, 0, TimeSpan.Zero);

    GameLogic Player(string id = "player-A") => new(_turso.Client(), id, () => _clock);
    void Wait(int seconds) => _clock = _clock.AddSeconds(seconds);
    void GiveMoney(string id, long money) =>
        _turso.Exec($"UPDATE players SET money = {money} WHERE unity_player_id = '{id}'");

    public void Dispose() => _turso.Dispose();

    [Fact]
    public async Task NewPlayer_GetsProfileWithDefaultPistol_AndClientSendsToken()
    {
        var p = await Player().GetProfile();
        Assert.Equal(0, p.Money);
        Assert.Equal(new[] { "skin_char_recruit", "wpn_pistol_m9" }, p.OwnedItemIds);
        Assert.Equal("skin_char_recruit", p.EquippedSkin);
        Assert.Equal("Bearer test-token", _turso.LastAuthHeader);
        Assert.Equal(1, _turso.Scalar("SELECT COUNT(*) FROM players"));
        await Player().GetProfile(); // same player again: no duplicate row
        Assert.Equal(1, _turso.Scalar("SELECT COUNT(*) FROM players"));
    }

    [Fact]
    public async Task Shop_ListsOnlyPurchasableItems()
    {
        var shop = await Player().GetShop();
        Assert.NotEmpty(shop);
        var passItems = _turso.Strings("SELECT item_id FROM fightpass_tiers");
        Assert.DoesNotContain(shop, i => passItems.Contains(i.Id));    // Fight Pass exclusives never sold
        Assert.DoesNotContain(shop, i => i.Id == "skin_char_recruit"); // free default
        Assert.DoesNotContain(shop, i => i.Id == "wpn_pistol_m9");     // free default
        Assert.Contains(shop, i => i.Id == "wpn_ar_vanguard" && i.Price == 2500);
    }

    [Fact]
    public async Task Buy_ChargesMoneyOnce_AndRejectsDuplicatesPoorPlayersAndUnsoldItems()
    {
        var me = Player();
        await me.GetProfile();
        Assert.Equal("Not enough money", (await me.BuyItem("wpn_ar_vanguard")).Message);
        Assert.Equal(0, _turso.Scalar("SELECT COUNT(*) FROM player_items WHERE item_id = 'wpn_ar_vanguard'")); // rolled back

        GiveMoney("player-A", 3000);
        var ok = await me.BuyItem("wpn_ar_vanguard");
        Assert.True(ok.Success);
        Assert.Equal(500, ok.Money);

        var again = await me.BuyItem("wpn_ar_vanguard");
        Assert.False(again.Success);
        Assert.Equal("Already owned", again.Message);
        Assert.Equal(500, again.Money);

        Assert.Equal("Item not for sale", (await me.BuyItem("skin_char_apexwarden")).Message);
        Assert.Equal("Item not for sale", (await me.BuyItem("no_such_item")).Message);
        Assert.Equal(500, (await me.GetProfile()).Money);
    }

    [Fact]
    public async Task ZombiesRun_PaysOnce_ScaledByStage()
    {
        var me = Player();
        var run = await me.StartMatch(GameLogic.Zombies);
        Wait(10 * 60);
        var r = await me.EndZombiesRun(run.RunId, stageReached: 10, kills: 120);
        Assert.True(r.Success);
        Assert.Equal(Rewards.ZombiesMoney(10, 120), r.MoneyAwarded);
        Assert.Equal(r.MoneyAwarded, r.Money);
        Assert.Equal(Math.Min(r.MoneyAwarded / 10, 2000), r.FightPassXp);

        var replay = await me.EndZombiesRun(run.RunId, 10, 120);
        Assert.False(replay.Success);
        Assert.Equal(0, replay.MoneyAwarded);
        Assert.Equal(r.Money, replay.Money);
        Assert.Equal(1, _turso.Scalar("SELECT COUNT(*) FROM match_results"));
    }

    [Fact]
    public async Task ZombiesRun_CannotFarm_ByClaimingImpossibleStages()
    {
        var me = Player();
        var run = await me.StartMatch(GameLogic.Zombies);
        Wait(30); // 30 seconds of play
        var r = await me.EndZombiesRun(run.RunId, stageReached: 200, kills: 500);
        var (stage, kills) = Rewards.CapZombies(200, 500, 30);
        Assert.Equal(3, stage);
        Assert.Equal(45, kills);
        Assert.Equal(Rewards.ZombiesMoney(3, 45), r.MoneyAwarded);
        Assert.True(r.MoneyAwarded < 1000);
    }

    [Fact]
    public async Task Rewards_NeedARealRun_OwnedByTheCaller_InTheRightMode()
    {
        var a = Player("player-A");
        var b = Player("player-B");
        Assert.False((await a.EndZombiesRun("made-up", 5, 5)).Success);

        var run = await a.StartMatch(GameLogic.Zombies);
        Wait(600);
        Assert.False((await b.EndZombiesRun(run.RunId, 5, 5)).Success);          // someone else's run
        Assert.False((await a.EndBattleMatch(run.RunId, 1, 50, 5, 1)).Success);   // wrong mode
        Assert.True((await a.EndZombiesRun(run.RunId, 5, 5)).Success);
        Assert.Equal(0, (await b.GetProfile()).Money);
    }

    [Fact]
    public async Task StartingANewRun_VoidsTheOldOne_SoRunsCannotBeStacked()
    {
        var me = Player();
        var first = await me.StartMatch(GameLogic.Zombies);
        var second = await me.StartMatch(GameLogic.Zombies);
        Wait(600);
        Assert.False((await me.EndZombiesRun(first.RunId, 10, 50)).Success);
        Assert.True((await me.EndZombiesRun(second.RunId, 10, 50)).Success);
        Assert.Equal(1, _turso.Scalar("SELECT COUNT(*) FROM match_runs WHERE voided = 1"));
    }

    [Fact]
    public async Task ExpiredRun_PaysNothing()
    {
        var me = Player();
        var run = await me.StartMatch(GameLogic.Zombies);
        Wait(Rewards.MaxRunSeconds + 1);
        var r = await me.EndZombiesRun(run.RunId, 50, 100);
        Assert.False(r.Success);
        Assert.Equal("Match expired", r.Message);
        Assert.Equal(0, r.Money);
    }

    [Fact]
    public async Task BattleMatch_WinnerEarnsMoreThanEarlyExit_AndShortMatchesOnlyParticipation()
    {
        var winner = Player("winner");
        var loser = Player("loser");
        var quick = Player("quick");
        var w = await winner.StartMatch(GameLogic.BattleForLife);
        var l = await loser.StartMatch(GameLogic.BattleForLife);
        var q = await quick.StartMatch(GameLogic.BattleForLife);
        Wait(20);
        var qr = await quick.EndBattleMatch(q.RunId, 1, 50, 30, 0);
        Assert.Equal(100, qr.XpAwarded);

        Wait(15 * 60);
        var lr = await loser.EndBattleMatch(l.RunId, placement: 40, totalPlayers: 50, kills: 0, playersLeft: 40);
        var wr = await winner.EndBattleMatch(w.RunId, placement: 1, totalPlayers: 50, kills: 6, playersLeft: 0);
        Assert.True(wr.Success && lr.Success);
        Assert.True(wr.XpAwarded > lr.XpAwarded);
        Assert.Equal(wr.XpAwarded / 4, wr.MoneyAwarded);
        Assert.Equal(Rewards.BattleXp(1, 50, 6, 0), wr.XpAwarded);
    }

    [Fact]
    public async Task FightPass_ShowsTiers_AndClaimsUnlockedTiersOnce()
    {
        var me = Player();
        var fp = await me.GetFightPass();
        Assert.NotNull(fp);
        Assert.Equal(6, fp!.Tiers.Count);
        Assert.All(fp.Tiers, t => Assert.False(t.Unlocked));

        Assert.Equal("Tier locked", (await me.ClaimFightPassTier(1)).Message);

        _turso.Exec("UPDATE players SET fightpass_xp = 2000 WHERE unity_player_id = 'player-A'");
        Assert.True((await me.ClaimFightPassTier(1)).Success);
        Assert.True((await me.ClaimFightPassTier(2)).Success);
        Assert.Equal("Already claimed", (await me.ClaimFightPassTier(1)).Message);
        Assert.Equal("Tier locked", (await me.ClaimFightPassTier(3)).Message);

        var profile = await me.GetProfile();
        Assert.Contains("fp_s1_banner_survivor", profile.OwnedItemIds);
        Assert.Contains("fp_s1_tp_azure", profile.OwnedItemIds);
        Assert.Equal(new[] { 1, 2 }, profile.ClaimedTiers);

        fp = await me.GetFightPass();
        Assert.True(fp!.Tiers[0].Claimed && fp.Tiers[1].Claimed && !fp.Tiers[2].Claimed);
        Assert.True(fp.Tiers[1].Unlocked && !fp.Tiers[2].Unlocked);
    }

    [Fact]
    public async Task FightPass_OutOfSeason_ReturnsNullAndLocksClaims()
    {
        _turso.Exec("UPDATE fightpass_seasons SET starts = '2000-01-01', ends = '2000-02-01'");
        _turso.Exec("INSERT INTO players (unity_player_id, fightpass_xp) VALUES ('player-A', 99999)");
        var me = Player();
        Assert.Null(await me.GetFightPass());
        Assert.Equal("Tier locked", (await me.ClaimFightPassTier(1)).Message);
    }

    [Fact]
    public async Task UnknownMode_AndMissingPlayer_AreRejected()
    {
        await Assert.ThrowsAsync<ArgumentException>(() => Player().StartMatch("deathmatch"));
        Assert.Throws<ArgumentException>(() => new GameLogic(_turso.Client(), ""));
    }

    [Fact]
    public async Task EquipSkin_OnlyWorksForOwnedCharacterSkins()
    {
        var me = Player();
        Assert.Equal("You don't own that skin", (await me.EquipSkin("skin_char_arctic")).Message);
        Assert.Equal("You don't own that skin", (await me.EquipSkin("wpn_pistol_m9")).Message); // owned, but not a skin
        Assert.Equal("skin_char_recruit", (await me.GetProfile()).EquippedSkin);

        GiveMoney("player-A", 1000);
        Assert.True((await me.BuyItem("skin_char_arctic")).Success);
        Assert.True((await me.EquipSkin("skin_char_arctic")).Success);
        Assert.Equal("skin_char_arctic", (await me.GetProfile()).EquippedSkin);
        Assert.Equal("skin_char_recruit", (await Player("player-B").GetProfile()).EquippedSkin); // other players untouched
    }

    [Fact]
    public async Task FightPassSkin_CanBeClaimedThenEquipped()
    {
        var me = Player();
        await me.GetProfile();
        _turso.Exec("UPDATE players SET fightpass_xp = 16000 WHERE unity_player_id = 'player-A'");
        Assert.True((await me.ClaimFightPassTier(6)).Success);
        Assert.True((await me.EquipSkin("skin_char_apexwarden")).Success);
    }

    [Fact]
    public void Seed_CharacterSkinsMatchTheArt()
    {
        // Every character_skin item must be a skin md built: 'skin_char_' + lower-case id in CharacterSkins.json.
        var json = System.Text.Json.JsonDocument.Parse(File.ReadAllText(FakeTurso.RepoFile("Assets/_BattleLife/Art/Models/Characters/CharacterSkins.json")));
        var art = json.RootElement.GetProperty("skins").EnumerateArray()
            .Select(e => "skin_char_" + e.GetProperty("id").GetString()!.ToLowerInvariant()).OrderBy(x => x).ToList();
        var items = _turso.Strings("SELECT id FROM items WHERE kind = 'character_skin' ORDER BY id");
        Assert.Equal(art, items);
        Assert.Contains("skin_char_recruit", GameLogic.DefaultItems);
    }

    [Fact]
    public async Task UnaffordablePurchase_RollsBackTheItemGrant()
    {
        // A purchase whose payment step fails must not leave the item behind.
        _turso.Exec("INSERT INTO players (unity_player_id, money) VALUES ('player-A', 100)");
        var r = await Player().BuyItem("wpn_smg_wasp");
        Assert.False(r.Success);
        Assert.Equal(100, r.Money);
        Assert.Equal(0, _turso.Scalar("SELECT COUNT(*) FROM player_items WHERE item_id = 'wpn_smg_wasp'"));
    }
}

public class RewardsTests
{
    [Theory]
    [InlineData(0, 0, 0)]
    [InlineData(1, 0, 60)]
    [InlineData(10, 0, 1500)]
    [InlineData(10, 100, 2000)]
    public void ZombiesMoney_GrowsWithStage(int stage, int kills, long expected) =>
        Assert.Equal(expected, Rewards.ZombiesMoney(stage, kills));

    [Fact]
    public void ZombiesMoney_IsClampedToMaximums() =>
        Assert.Equal(Rewards.ZombiesMoney(Rewards.MaxZombieStage, Rewards.MaxKillsPerMatch), Rewards.ZombiesMoney(99999, 99999));

    [Fact]
    public void CapZombies_AllowsHonestPace()
    {
        var (stage, kills) = Rewards.CapZombies(20, 300, 20 * 60);
        Assert.Equal(20, stage);
        Assert.Equal(300, kills);
    }

    [Fact]
    public void BattleXp_RewardsBetterPlacement()
    {
        Assert.True(Rewards.BattleXp(1, 50, 0, 0) > Rewards.BattleXp(2, 50, 0, 1));
        Assert.True(Rewards.BattleXp(2, 50, 0, 1) > Rewards.BattleXp(25, 50, 0, 25));
        Assert.True(Rewards.BattleXp(25, 50, 0, 25) > Rewards.BattleXp(50, 50, 0, 49));
    }

    [Fact]
    public void CappedBattleXp_LimitsKillsToOtherPlayers() =>
        Assert.Equal(Rewards.BattleXp(1, 4, 3, 0), Rewards.CappedBattleXp(1, 4, 400, 0, 1800));
}
