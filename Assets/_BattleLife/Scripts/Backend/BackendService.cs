using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using Unity.Services.Authentication;
using Unity.Services.CloudCode;
using Unity.Services.Core;
using UnityEngine;

namespace BattleLife.Backend
{
    [Serializable] public class ShopItem { public string Id, Kind, Name, Rarity, WeaponId; public long Price; }
    [Serializable] public class Profile { public string Name; public long Money, FightPassXp; public List<string> OwnedItemIds; public List<int> ClaimedTiers; }
    [Serializable] public class BuyResult { public bool Success; public string Message; public long Money; }
    [Serializable] public class RewardResult { public long MoneyAwarded, XpAwarded, Money, FightPassXp; }

    /// <summary>Game-side access to Unity servers. The game only ever calls Cloud Code;
    /// Cloud Code holds the Turso credentials and does all reads/writes.</summary>
    public static class BackendService
    {
        public static bool Ready { get; private set; }
        public static string Status { get; private set; } = "offline";
        static Task _init;

        public static Task InitAsync() => _init ??= DoInit();

        static async Task DoInit()
        {
            try
            {
                Status = "connecting";
                await UnityServices.InitializeAsync();
                if (!AuthenticationService.Instance.IsSignedIn)
                    await AuthenticationService.Instance.SignInAnonymouslyAsync();
                Ready = true;
                Status = "online";
            }
            catch (Exception e)
            {
                Status = "offline (" + e.GetType().Name + ")";
                Debug.LogWarning("[Backend] Unity Services unavailable - is the project linked in Project Settings > Services? " + e.Message);
                _init = null;
            }
        }

        static async Task<T> Call<T>(string fn, Dictionary<string, object> args = null)
        {
            await InitAsync();
            if (!Ready) throw new InvalidOperationException("Backend offline");
            return await CloudCodeService.Instance.CallModuleEndpointAsync<T>("BattleLifeModule", fn, args ?? new Dictionary<string, object>());
        }

        public static Task<Profile> GetProfile() => Call<Profile>("GetProfile");
        public static Task<List<ShopItem>> GetShop() => Call<List<ShopItem>>("GetShop");
        public static Task<BuyResult> BuyItem(string itemId) => Call<BuyResult>("BuyItem", new() { ["itemId"] = itemId });
        public static Task<BuyResult> ClaimFightPassTier(int tier) => Call<BuyResult>("ClaimFightPassTier", new() { ["tier"] = tier });
        public static Task<RewardResult> EndZombiesRun(int stage, int kills) =>
            Call<RewardResult>("EndZombiesRun", new() { ["stageReached"] = stage, ["kills"] = kills });
        public static Task<RewardResult> EndBattleMatch(int placement, int total, int kills, int playersLeft) =>
            Call<RewardResult>("EndBattleMatch", new() { ["placement"] = placement, ["totalPlayers"] = total, ["kills"] = kills, ["playersLeft"] = playersLeft });
    }
}
