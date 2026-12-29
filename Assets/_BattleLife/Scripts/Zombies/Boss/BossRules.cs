using UnityEngine;

namespace BattleLife.Zombies
{
    /// <summary>Boss wave rules and the pure maths behind the boss (unit tested).</summary>
    public static class BossRules
    {
        public const int Every = 10;

        /// Waves 10, 20, 30 ... bring a boss.
        public static bool IsBossWave(int stage) => stage >= Every && stage % Every == 0;

        /// A wave ends when every zombie and the boss are dead.
        public static bool WaveCleared(int zombiesAlive, int bossesAlive) => zombiesAlive <= 0 && bossesAlive <= 0;

        /// Normal zombies in a stage: about half on a boss wave.
        public static int ZombiesInStage(int stage) =>
            IsBossWave(stage) ? Mathf.CeilToInt(ZombiesRules.ZombiesInStage(stage) * 0.5f) : ZombiesRules.ZombiesInStage(stage);

        /// Boss health: grows 60 % per boss wave after the first and 70 % per extra player.
        /// Wave 10 solo = baseHealth (about 90 s for a wave-10 Vanguard AR L2 at ~120 effective dps).
        public static float Health(float baseHealth, int stage, int players)
        {
            int nth = Mathf.Max(1, stage / Every);
            players = Mathf.Clamp(players, 1, 8);
            return baseHealth * (1f + 0.6f * (nth - 1)) * (1f + 0.7f * (players - 1));
        }

        /// Money for every player when the boss dies (wave 10: $1500).
        public static int Reward(int stage) => 150 * Mathf.Max(Every, stage);

        // ------------------------------------------------------------------ the Brood (not a boss)

        public const int BroodFirstWave = 7;
        public const int BroodMaxAtOnce = 2;

        /// Broods in a wave: none before wave 7 or on a boss wave, one up to wave 14, two from wave 15.
        public static int BroodsInWave(int stage) =>
            stage < BroodFirstWave || IsBossWave(stage) ? 0 : stage < 15 ? 1 : 2;

        /// Spawn the next Brood of this wave now? Spread over the wave (at 1/2, or at 1/3 and 2/3 of its zombies),
        /// never more than BroodMaxAtOnce alive.
        public static bool BroodDue(int stage, int spawnedThisWave, int alive, int zombiesLeft, int zombiesTotal)
        {
            int n = BroodsInWave(stage);
            if (spawnedThisWave >= n || alive >= BroodMaxAtOnce) return false;
            float share = (spawnedThisWave + 1f) / (n + 1f);
            return zombiesLeft <= Mathf.CeilToInt(zombiesTotal * (1f - share));
        }

        /// Health of a big zombie that is not a boss: baseHealth at its first wave, growing like the zombies'
        /// health (ZombiesRules.HealthScale) and 70 % per extra player.
        public static float MinorHealth(float baseHealth, int firstWave, int stage, int players)
        {
            players = Mathf.Clamp(players, 1, 8);
            float grow = ZombiesRules.HealthScale(Mathf.Max(firstWave, stage)) / ZombiesRules.HealthScale(firstWave);
            return baseHealth * grow * (1f + 0.7f * (players - 1));
        }

        public static float HealthFor(BossProfile p, int stage, int players) =>
            p.isBoss ? Health(p.baseHealth, stage, players) : MinorHealth(p.baseHealth, p.firstWave, stage, players);

        /// Money for every player when it dies.
        public static int RewardFor(BossProfile p, int stage) =>
            p.isBoss ? Reward(stage) : p.rewardBase + p.rewardPerWave * Mathf.Max(0, stage - p.firstWave);

        /// Charge_Start: still until moveAt, then up to full speed over ramp (md: 6.5 x (3x^2 - 2x^3)).
        public static float ChargeStartSpeed(float t, float speed, float moveAt, float ramp) => speed * Smooth((t - moveAt) / Mathf.Max(0.01f, ramp));

        /// Charge_Stop: from full speed down to 0 over ramp (md: 6.5 x (1 - 3x^2 + 2x^3)).
        public static float ChargeStopSpeed(float t, float speed, float ramp) => speed * (1f - Smooth(t / Mathf.Max(0.01f, ramp)));

        /// He steers at most turnRate degrees per second while he runs: the new facing (yaw) toward the wanted one.
        public static float Steer(float yaw, float wantedYaw, float turnRate, float dt) => Mathf.MoveTowardsAngle(yaw, wantedYaw, turnRate * dt);

        /// The charge starts only when the player is between minDistance and maxDistance away and about level.
        public static bool ChargeFits(float flatDistance, float up, float minDistance, float maxDistance) =>
            flatDistance >= minDistance && flatDistance <= maxDistance && Mathf.Abs(up) <= 1.2f;

        /// The charge throws the player out of his way: to the side they stand on (right when dead ahead), a little forward.
        public const float ThrowSide = 7f, ThrowForward = 3f, ThrowSeconds = 0.45f;
        public static Vector3 ThrowVelocity(float localX, Vector3 right, Vector3 forward) =>
            (localX < 0f ? -right : right) * ThrowSide + forward * ThrowForward;

        /// Charge_Wall starts when a wall is within md's contact distance + WallSlack (his mesh holds him 1.5 m off
        /// walls, about 2.2 m off a 0.4 m wall); he then closes the gap to the contact distance, at most `most` metres.
        public const float WallSlack = 0.9f;
        public static float WallCloseIn(float gap, float contact, float most) => Mathf.Clamp(gap - contact, 0f, most);

        /// A run blocked `blockedAt` metres along a line of `length` still counts when only its last `slack` metres are off.
        public static bool LineReaches(float blockedAt, float length, float slack) => blockedAt >= length - slack;

        /// The charge's hit box in front of the root (x right, z forward), grown by the player's radius.
        public static bool InChargeBox(Vector2 local, float rel, float minForward, float reach, float halfWidth, float height, float playerRadius = 0.35f) =>
            local.y >= minForward - playerRadius && local.y <= reach + playerRadius && Mathf.Abs(local.x) <= halfWidth + playerRadius
            && rel >= -0.6f && rel <= height;

        /// One boss hit never kills a player who had full health: at most 45 % of max health.
        public static float CapHit(float damage, float playerMax) => Mathf.Min(damage, 0.45f * playerMax);

        /// Slam damage by distance from the impact centre: full inside fullRadius, falling to edgeDamage at radius.
        public static float SlamDamage(BossAttack a, float dist)
        {
            if (dist > a.radius) return 0f;
            if (dist <= a.fullRadius) return a.damage;
            return Mathf.Lerp(a.damage, a.edgeDamage, (dist - a.fullRadius) / Mathf.Max(0.01f, a.radius - a.fullRadius));
        }

        /// Smooth 0..1 (md: x*x*(3-2x)).
        public static float Smooth(float x) { x = Mathf.Clamp01(x); return x * x * (3f - 2f * x); }

        /// Worm layer weight while a clip plays: 1 normally; a clip that moves the worms itself fades the layer out
        /// over fadeIn from its first frame and back in over its last fadeOut (not after death).
        public static float WormWeight(BossClip c, float t, bool death)
        {
            if (c == null || !c.wormsOwn) return 1f;
            float wIn = 1f - Smooth(t / Mathf.Max(0.01f, c.wormFadeIn));
            if (death || c.loop) return wIn;
            float len = c.Length;
            float wOut = Smooth((t - (len - c.wormFadeOut)) / Mathf.Max(0.01f, c.wormFadeOut));
            return Mathf.Max(wIn, wOut);
        }

        /// md's turn curve: yaw at time t for a turn of `degrees`.
        public static float TurnYaw(float degrees, float t, float start, float duration)
        {
            float x = Mathf.Clamp01((t - start) / duration);
            return degrees * x * x * x * (x * (6f * x - 15f) + 10f);
        }

        /// The entrance slide: extra metres covered at time t (evenly from slideFrom to slideTo).
        public static float EntranceSlide(float extra, float t, float from, float to) => extra * Mathf.Clamp01((t - from) / (to - from));

        /// Hit rule (md): a shot counts once, with the highest multiplier among the boxes it passes through
        /// up to `depth` metres behind the first one it touches. distances must be sorted ascending.
        public const float ShotDepth = 0.6f;
        public static float PickMultiplier(float[] distances, float[] multipliers, int count, float depth = ShotDepth)
        {
            if (count <= 0) return 1f;
            float first = distances[0], best = multipliers[0];
            for (int i = 1; i < count; i++)
            {
                if (distances[i] > first + depth) break;
                if (multipliers[i] > best) best = multipliers[i];
            }
            return best;
        }

        /// Is a point (boss-local x right, z forward) inside a sweep / reach box?
        /// qa #7: an open platform up to this high above his feet is in reach of the slam and the worms.
        public const float OpenReachUp = 4.8f;
        public static float ReachUp(bool openAbove) => openAbove ? OpenReachUp : 2.5f;

        /// Reach_In starts when the player is this far inside its 8.2 m reach (room to step back during the wind-up).
        public const float ReachInMargin = 0.3f;

        /// A reach spot this far (flat) from the player still fits Reach_In (4.9..7.9 m) when he stops up to 0.5 m off it.
        public static bool SpotReaches(float flatDistance) => SpotReaches(flatDistance, 5.4f, 7.4f);
        public static bool SpotReaches(float flatDistance, float min, float max) => flatDistance >= min && flatDistance <= max;

        /// Beside an open platform: the slam (5.17 m ahead, 2.3 m around) or the worms (3.2..6.2 m) reach from here,
        /// with 0.5 m for where he stops.
        public static bool PlatformSpotReaches(float flatDistance) => flatDistance >= 3.7f && flatDistance <= 7.0f;

        /// Close to a player indoors this long without an attack: the spot is no good, try another.
        public const float GiveUpAfter = 6f;
        public static bool GiveUpSpot(float secondsWithoutAttack) => secondsWithoutAttack > GiveUpAfter;

        /// The player count his health is set for: only goes up (a leaver does not make him weaker mid-fight).
        public static int PlayersForHealth(int current, int nowInGame) => Mathf.Max(current, Mathf.Max(1, nowInGame));

        /// Entrance spot score: seen by the players first (in view counts most), then 15-30 m away, a little
        /// further in is nicer; never landing on anyone.
        public static float EntryScore(float nearestPlayer, float extra, int playersWhoSee, int playersLooking, float landRadius)
        {
            float score = -Mathf.Abs(Mathf.Clamp(nearestPlayer, 15f, 30f) - nearestPlayer) + extra * 0.5f
                          + playersWhoSee * 6f + playersLooking * 8f;
            if (nearestPlayer < landRadius + 2f) score -= 100f;
            return score;
        }

        /// Within half-angle degrees of where the viewer looks (flat).
        public static bool InView(Vector3 forward, Vector3 toTarget, float halfAngle)
        {
            forward.y = 0f; toTarget.y = 0f;
            if (forward.sqrMagnitude < 1e-4f || toTarget.sqrMagnitude < 1e-4f) return false;
            return Vector3.Angle(forward, toTarget) <= halfAngle;
        }

        /// The shockwave misses a player who is rolling (own motor or the owner's synced roll flag) or off the ground.
        public static bool DodgesShockwave(bool localRolling, bool remoteRollFlag, bool grounded) =>
            localRolling || remoteRollFlag || !grounded;

        public static bool InBand(Vector2 local, float minForward, float reach, float left, float right) =>
            local.y >= minForward && local.y <= reach && local.x >= -left && local.x <= right;

        /// Shortest distance between segment p-q and segment a-b (a player's standing capsule axis).
        public static float SegmentDistance(Vector3 p, Vector3 q, Vector3 a, Vector3 b)
        {
            Vector3 d1 = q - p, d2 = b - a, r = p - a;
            float aa = Vector3.Dot(d1, d1), e = Vector3.Dot(d2, d2), f = Vector3.Dot(d2, r);
            float s, t;
            if (aa <= 1e-8f && e <= 1e-8f) return r.magnitude;
            if (aa <= 1e-8f) { s = 0f; t = Mathf.Clamp01(f / e); }
            else
            {
                float c = Vector3.Dot(d1, r);
                if (e <= 1e-8f) { t = 0f; s = Mathf.Clamp01(-c / aa); }
                else
                {
                    float bb = Vector3.Dot(d1, d2), denom = aa * e - bb * bb;
                    s = denom != 0f ? Mathf.Clamp01((bb * f - c * e) / denom) : 0f;
                    t = (bb * s + f) / e;
                    if (t < 0f) { t = 0f; s = Mathf.Clamp01(-c / aa); }
                    else if (t > 1f) { t = 1f; s = Mathf.Clamp01((bb - c) / aa); }
                }
            }
            return ((p + d1 * s) - (a + d2 * t)).magnitude;
        }
    }
}
