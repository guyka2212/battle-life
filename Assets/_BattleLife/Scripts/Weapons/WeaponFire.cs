using BattleLife.Core;
using UnityEngine;

namespace BattleLife.Weapons
{
    /// <summary>Shared hitscan used by players and bots. Skips the shooter's own colliders,
    /// gives head shots x2, credits kills and damage to the shooter's Combatant.</summary>
    public static class WeaponFire
    {
        static readonly RaycastHit[] Hits = new RaycastHit[16];
        public static readonly Color TracerColor = new(1f, 0.85f, 0.4f);

        /// (shooter, start, end) for every pellet: the network layer forwards these so others see the tracers.
        public static event System.Action<GameObject, Vector3, Vector3> Shot;

        /// Returns the number of kills this shot made.
        public static int Fire(WeaponInstance w, Ray aim, GameObject shooter, float spreadMultiplier, Vector3 tracerStart, float damageScale = 1f)
        {
            int kills = 0;
            float spread = w.Stats.spreadDegrees * spreadMultiplier;

            for (int p = 0; p < w.Stats.pellets; p++)
            {
                var dir = Quaternion.LookRotation(aim.direction)
                          * Quaternion.Euler(Random.Range(-spread, spread), Random.Range(-spread, spread), 0) * Vector3.forward;
                var end = aim.origin + dir * w.Stats.range;

                int n = Physics.RaycastNonAlloc(aim.origin, dir, Hits, w.Stats.range, ~0, QueryTriggerInteraction.Ignore);
                System.Array.Sort(Hits, 0, n, HitComparer.Instance);
                for (int i = 0; i < n; i++)
                {
                    var hit = Hits[i];
                    if (shooter && hit.collider.transform.IsChildOf(shooter.transform)) continue; // own body
                    end = hit.point;
                    var health = hit.collider.GetComponentInParent<Health>();
                    if (health && !health.IsDead)
                    {
                        float dmg = w.Damage * damageScale * (hit.collider.name == "Head" ? 2f : 1f);
                        bool wasAlive = !health.IsDead;
                        Network.DamageRouter.Apply(health, dmg, shooter);
                        if (wasAlive && health.IsDead) kills++;   // known immediately on the host; clients see it a moment later
                    }
                    break; // first solid thing stops the bullet
                }
                Tracer.Spawn(tracerStart, end, TracerColor);
                Shot?.Invoke(shooter, tracerStart, end);
            }
            return kills;
        }

        sealed class HitComparer : System.Collections.Generic.IComparer<RaycastHit>
        {
            public static readonly HitComparer Instance = new();
            public int Compare(RaycastHit a, RaycastHit b) => a.distance.CompareTo(b.distance);
        }
    }
}
