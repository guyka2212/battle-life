using BattleLife.Core;
using BattleLife.Weapons;
using UnityEngine;

namespace BattleLife.BattleRoyale
{
    /// <summary>Press E to open: gives a random weapon (tier 1-3), refills ammo and gives the team points.</summary>
    public class LootCrate : MonoBehaviour, IInteractable
    {
        bool _opened;
        WeaponStats _contents;
        static readonly Color Closed = new(0.2f, 0.75f, 1f);

        public string Prompt => _opened ? "" : $"[E] Open crate ({_contents.name})";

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
            do { pick = pool[rng.Next(pool.Count)]; } while (pick.tier > 3 || pick.tier < 1);
            crate._contents = pick;
            return crate;
        }

        public bool CanInteract(GameObject who) => !_opened;

        public void Interact(GameObject who)
        {
            if (_opened) return;
            _opened = true;
            who.GetComponent<WeaponHolder>()?.Give(_contents);
            var c = who.GetComponent<Combatant>();
            if (c && BattleMode.Instance) BattleMode.Instance.AddPoints(c.team, BattleRules.PointsPerLootCrate);
            foreach (var r in GetComponentsInChildren<Renderer>())
                if (r.gameObject != gameObject) r.enabled = false;
        }
    }
}
