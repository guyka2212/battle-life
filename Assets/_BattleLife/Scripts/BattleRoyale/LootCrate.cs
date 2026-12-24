using BattleLife.Core;
using BattleLife.Weapons;
using UnityEngine;

namespace BattleLife.BattleRoyale
{
    /// <summary>Press E to open: gives a random weapon (tier 1-3), refills ammo and gives the team points.</summary>
    public class LootCrate : MonoBehaviour, IInteractable
    {
        /// Every crate in creation order. The map is built from the same seed on every peer, so the index identifies a crate.
        public static readonly System.Collections.Generic.List<LootCrate> All = new();
        public int Index { get; private set; }
        public bool Opened => _opened;
        /// A crate was opened (host, offline and on every client): pickup sparkle and sound.
        public static event System.Action<LootCrate> AnyOpened;
        bool _opened;
        WeaponStats _contents;
        static readonly Color Closed = new(0.2f, 0.75f, 1f);

        public string Prompt => _opened ? "" : $"[E] Open crate ({Weapons.DualPistol.DisplayName(_contents.id, _contents.name)})";

        public static LootCrate Create(Transform parent, Vector3 pos, System.Random rng)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = "LootCrate";
            go.transform.SetParent(parent, false);
            go.transform.position = pos + Vector3.up * 0.4f;
            go.transform.localScale = new Vector3(1.1f, 0.8f, 0.7f);
            go.transform.rotation = Quaternion.Euler(0, (float)rng.NextDouble() * 360f, 0);
            go.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(new Color(0.15f, 0.2f, 0.25f));
            var stripe = GameObject.CreatePrimitive(PrimitiveType.Cube);
            Object.Destroy(stripe.GetComponent<Collider>());
            stripe.transform.SetParent(go.transform, false);
            stripe.transform.localScale = new Vector3(1.02f, 0.12f, 1.02f);
            stripe.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.Glow(Closed, 4f);
            var crate = go.AddComponent<LootCrate>();
            var pool = WeaponCatalog.All;
            WeaponStats pick;
            do { pick = pool[rng.Next(pool.Count)]; } while (!IsLoot(pick));
            crate._contents = pick;
            crate.Index = All.Count;
            All.Add(crate);
            return crate;
        }

        /// Crate contents: tiers 1-3, never the free starter pistol (worth only 100 points).
        public static bool IsLoot(WeaponStats w) => w.tier >= 1 && w.tier <= 3 && w.matchPrice > 0;

        public bool CanInteract(GameObject who) => !_opened;

        public void Interact(GameObject who)
        {
            if (_opened) return;
            if (Network.NetBootstrap.IsRunning && !Network.NetBootstrap.IsServer)
            {
                // Ask the host; it opens the crate for everyone and sends us the gun.
                Network.NetPlayer.Local?.RequestCrateRpc(Index);
                return;
            }
            Open(who);
        }

        /// Host (or offline): opens the crate, gives the gun and the team points, tells clients.
        void Open(GameObject who)
        {
            if (_opened) return;
            MarkOpened(Index);
            var np = who.GetComponent<Network.NetPlayer>();
            if (np && !np.IsOwner) np.GiveWeaponRpc(_contents.id);
            else if (who.TryGetComponent<WeaponHolder>(out var holder)) holder.Give(_contents);
            var c = who.GetComponent<Combatant>();
            if (c && BattleMode.Instance) BattleMode.Instance.AddPoints(c.team, BattleRules.PointsPerLootCrate);
            if (Network.NetMatchState.Instance) Network.NetMatchState.Instance.CrateOpenedRpc(Index);
        }

        public static void ServerOpen(int index, GameObject who)
        {
            if (index < 0 || index >= All.Count || !All[index]) return;
            var crate = All[index];
            if (Vector3.Distance(crate.transform.position, who.transform.position) > 4f) return; // must be next to it
            crate.Open(who);
        }

        public static void MarkOpened(int index)
        {
            if (index < 0 || index >= All.Count || !All[index]) return;
            var crate = All[index];
            if (!crate._opened) AnyOpened?.Invoke(crate);
            crate._opened = true;
            foreach (var r in crate.GetComponentsInChildren<Renderer>())
                if (r.gameObject != crate.gameObject) r.enabled = false;
        }
    }
}
