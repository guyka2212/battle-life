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
    [Serializable] public class Profile { public string Name; public long Money, FightPassXp; public List<string> OwnedItemIds; public List<int> ClaimedTiers; public string EquippedSkin; }
    [Serializable] public class BuyResult { public bool Success; public string Message; public long Money; }
    [Serializable] public class RewardResult { public bool Success; public string Message; public long MoneyAwarded, XpAwarded, Money, FightPassXp; }
    [Serializable] public class MatchTicket { public string RunId, Mode; }
    [Serializable] public class FightPassTier { public int Tier; public long XpRequired; public string ItemId, ItemName, Kind, Rarity; public bool Claimed, Unlocked; }
    [Serializable] public class FightPass { public int SeasonId; public string SeasonName, Ends; public long Xp; public List<FightPassTier> Tiers; }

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

        /// <summary>When on, every call is answered by <see cref="PreviewStore"/> in memory and nothing is saved.
        /// For looking at the Shop and Fight Pass before the Cloud Code module is deployed.</summary>
        public static bool Preview { get; set; }

#if UNITY_EDITOR || DEVELOPMENT_BUILD
        /// <summary>Development only (compiled out of release builds): start in Preview before the first scene,
        /// so the menu's early GetProfile never reaches the live backend. Editor: EditorPrefs key
        /// <see cref="ForcePreviewKey"/>; development build: the -bl-preview command-line argument.</summary>
        public const string ForcePreviewKey = "BattleLife.ForcePreview";

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)]
        static void DevForcePreview()
        {
            bool on = System.Array.IndexOf(Environment.GetCommandLineArgs(), "-bl-preview") >= 0;
#if UNITY_EDITOR
            on |= UnityEditor.EditorPrefs.GetBool(ForcePreviewKey, false);
#endif
            if (!on) return;
            Preview = true;
            Debug.Log("[Backend] development Preview forced on: nothing is saved");
        }
#endif

        static async Task<T> Call<T>(string fn, Dictionary<string, object> args = null)
        {
            if (Preview) return PreviewStore.Call<T>(fn, args);
            await InitAsync();
            if (!Ready) throw new InvalidOperationException("Backend offline");
            return await CloudCodeService.Instance.CallModuleEndpointAsync<T>("BattleLifeModule", fn, args ?? new Dictionary<string, object>());
        }

        public const string ZombiesMode = "zombies";
        public const string BattleForLifeMode = "battle_for_life";

        /// The server only pays rewards against a run it opened, once, capped by how long the run lasted.
        static Task<MatchTicket> _run;

        /// Call when the local player enters a match. Safe offline: rewards just won't be saved.
        public static Task BeginMatch(string mode)
        {
            _run = StartRun(mode);
            return _run;
        }

        static async Task<MatchTicket> StartRun(string mode)
        {
            try { return await Call<MatchTicket>("StartMatch", new() { ["mode"] = mode }); }
            catch (Exception e) { Debug.LogWarning("[Backend] Match not registered, rewards won't be saved: " + e.Message); return null; }
        }

        /// Hands out the current run once; a second end call has nothing to claim.
        static async Task<string> TakeRun(string mode)
        {
            var t = _run;
            _run = null;
            var ticket = t == null ? null : await t;
            if (ticket == null || ticket.Mode != mode) throw new InvalidOperationException("No match registered with the server");
            return ticket.RunId;
        }

        public static async Task<Profile> GetProfile()
        {
            var p = await Call<Profile>("GetProfile");
            if (p != null) Weapons.StartingGun.Remember(p.OwnedItemIds, PlayerKey());   // gp-10: Shop guns for Zombies
            return p;
        }

        /// Whose local choices (starting gun) apply: the signed-in player, or one shared Preview slot.
        static string PlayerKey()
        {
            if (Preview) return "preview";
            try
            {
                var auth = Unity.Services.Authentication.AuthenticationService.Instance;
                return auth.IsSignedIn ? auth.PlayerId : "local";
            }
            catch (Exception) { return "local"; }
        }
        public static Task<List<ShopItem>> GetShop() => Call<List<ShopItem>>("GetShop");
        public static Task<BuyResult> BuyItem(string itemId) => Call<BuyResult>("BuyItem", new() { ["itemId"] = itemId });
        public static Task<BuyResult> EquipSkin(string itemId) => Call<BuyResult>("EquipSkin", new() { ["itemId"] = itemId });
        public static Task<FightPass> GetFightPass() => Call<FightPass>("GetFightPass");
        public static Task<BuyResult> ClaimFightPassTier(int tier) => Call<BuyResult>("ClaimFightPassTier", new() { ["tier"] = tier });
        public static async Task<RewardResult> EndZombiesRun(int stage, int kills)
        {
            var runId = await TakeRun(ZombiesMode);
            return await Call<RewardResult>("EndZombiesRun", new() { ["runId"] = runId, ["stageReached"] = stage, ["kills"] = kills });
        }

        public static async Task<RewardResult> EndBattleMatch(int placement, int total, int kills, int playersLeft)
        {
            var runId = await TakeRun(BattleForLifeMode);
            return await Call<RewardResult>("EndBattleMatch", new() { ["runId"] = runId, ["placement"] = placement, ["totalPlayers"] = total, ["kills"] = kills, ["playersLeft"] = playersLeft });
        }
    }
}
