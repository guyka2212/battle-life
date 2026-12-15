using Microsoft.Extensions.DependencyInjection;
using Unity.Services.CloudCode.Apis;
using Unity.Services.CloudCode.Apis.Extensions;
using Unity.Services.CloudCode.Core;

namespace BattleLife.CloudCode;

/// <summary>Cloud Code entry points. Thin wrappers: credentials come from Secret Manager,
/// the player comes from the signed-in caller, and the work is done by <see cref="GameLogic"/>.</summary>
public class BattleLifeEndpoints
{
    readonly IGameApiClient _api;
    public BattleLifeEndpoints(IGameApiClient api) => _api = api;

    async Task<GameLogic> Logic(IExecutionContext ctx)
    {
        var url = await _api.SecretManager.GetSecret(ctx, "TURSO_DATABASE_URL");
        var token = await _api.SecretManager.GetSecret(ctx, "TURSO_AUTH_TOKEN");
        return new GameLogic(new TursoClient(url.Value, token.Value), ctx.PlayerId ?? "");
    }

    [CloudCodeFunction("GetProfile")]
    public async Task<Profile> GetProfile(IExecutionContext ctx) => await (await Logic(ctx)).GetProfile();

    [CloudCodeFunction("GetShop")]
    public async Task<List<ShopItem>> GetShop(IExecutionContext ctx) => await (await Logic(ctx)).GetShop();

    [CloudCodeFunction("BuyItem")]
    public async Task<BuyResult> BuyItem(IExecutionContext ctx, string itemId) => await (await Logic(ctx)).BuyItem(itemId);

    [CloudCodeFunction("EquipSkin")]
    public async Task<BuyResult> EquipSkin(IExecutionContext ctx, string itemId) => await (await Logic(ctx)).EquipSkin(itemId);

    [CloudCodeFunction("StartMatch")]
    public async Task<MatchTicket> StartMatch(IExecutionContext ctx, string mode) => await (await Logic(ctx)).StartMatch(mode);

    [CloudCodeFunction("EndZombiesRun")]
    public async Task<RewardResult> EndZombiesRun(IExecutionContext ctx, string runId, int stageReached, int kills) =>
        await (await Logic(ctx)).EndZombiesRun(runId, stageReached, kills);

    [CloudCodeFunction("EndBattleMatch")]
    public async Task<RewardResult> EndBattleMatch(IExecutionContext ctx, string runId, int placement, int totalPlayers, int kills, int playersLeft) =>
        await (await Logic(ctx)).EndBattleMatch(runId, placement, totalPlayers, kills, playersLeft);

    [CloudCodeFunction("GetFightPass")]
    public async Task<FightPass?> GetFightPass(IExecutionContext ctx) => await (await Logic(ctx)).GetFightPass();

    [CloudCodeFunction("ClaimFightPassTier")]
    public async Task<BuyResult> ClaimFightPassTier(IExecutionContext ctx, int tier) => await (await Logic(ctx)).ClaimFightPassTier(tier);
}

public class ModuleConfig : ICloudCodeSetup
{
    public void Setup(ICloudCodeConfig config) => config.AddGameApiClient();
}
