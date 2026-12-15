using System;
using UnityEngine;

namespace BattleLife.BattleRoyale
{
    [Serializable]
    public struct ZonePhase
    {
        public float waitSeconds;    // zone holds still
        public float shrinkSeconds;  // zone moves/shrinks to the next circle
        public float radius;         // radius at the end of this phase
        public float damagePerSecond;
        public ZonePhase(float wait, float shrink, float radius, float dps) { waitSeconds = wait; shrinkSeconds = shrink; this.radius = radius; damagePerSecond = dps; }
    }

    /// <summary>Pure Battle for Life rules (unit tested).</summary>
    public static class BattleRules
    {
        public const int PointsPerKill = 400;
        public const float PointsPerDamage = 3f;
        public const int PointsPerLootCrate = 100;
        public const int PointsPerPhaseSurvived = 150;

        public static readonly ZonePhase[] Phases =
        {
            new(45, 30, 95, 2), new(35, 25, 60, 4), new(30, 20, 32, 8), new(25, 18, 14, 12), new(20, 20, 0, 20),
        };

        /// Picks the next zone centre so that the new circle lies fully inside the current one.
        public static Vector2 NextCenter(Vector2 center, float radius, float nextRadius, System.Random rng)
        {
            float maxOffset = Mathf.Max(0f, radius - nextRadius);
            double a = rng.NextDouble() * Math.PI * 2, r = Math.Sqrt(rng.NextDouble()) * maxOffset;
            return center + new Vector2((float)(Math.Cos(a) * r), (float)(Math.Sin(a) * r));
        }

        /// Placement of a team eliminated while <paramref name="teamsStillAlive"/> other teams remain.
        public static int PlacementOnElimination(int teamsStillAlive) => teamsStillAlive + 1;

        public static int DamagePoints(float damage) => Mathf.RoundToInt(damage * PointsPerDamage);
    }
}
