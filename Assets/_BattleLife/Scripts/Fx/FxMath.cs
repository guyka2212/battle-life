using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>Pure helpers shared by the sound and effect code (EditMode tested).</summary>
    public static class FxMath
    {
        /// How a spent case leaves the gun: `side` is the throw direction, `up` the gun's up, plus speed scales.
        public struct EjectionThrow { public Vector3 side, up; public float sideScale, backScale; }

        /// md's ejection rule. Long guns (rifle, SMG, shotgun, sniper, LMG): out of the left-hand port (-gun.right), up.
        /// Pistols: up off the slide and outward, `outward` = +1 for the right gun, -1 for the left (viewRight = the
        /// shooter's or camera's right). First person: a gentler sideways throw and more backwards, so the brass leaves
        /// past the camera instead of crossing the view; aimed, gentler still so nothing passes the sight.
        public static EjectionThrow Ejection(string cls, float outward, Vector3 gunRight, Vector3 gunUp, Vector3 viewRight, bool firstPerson, bool aiming)
        {
            var side = cls == "pistol" ? viewRight.normalized * Mathf.Sign(outward == 0f ? 1f : outward) : -gunRight.normalized;
            // first person: a lower arc too, so the brass drops out of the bottom of the view instead of rising across it
            var up = (gunUp.sqrMagnitude > 0.01f ? gunUp.normalized : Vector3.up) * (firstPerson ? 0.4f : 1f);
            return new EjectionThrow
            {
                side = side, up = up,
                sideScale = !firstPerson ? 1f : aiming ? 0.2f : 0.25f,
                backScale = firstPerson ? (aiming ? 3.5f : 4f) : 1f,
            };
        }

        /// Weapon id -> sound/effect class: pistol, smg, rifle, shotgun, sniper, lmg, energy.
        public static string WeaponClass(string weaponId)
        {
            if (string.IsNullOrEmpty(weaponId)) return "rifle";
            if (weaponId.Contains("pistol")) return "pistol";
            if (weaponId.Contains("smg")) return "smg";
            if (weaponId.Contains("shotgun")) return "shotgun";
            if (weaponId.Contains("sniper")) return "sniper";
            if (weaponId.Contains("lmg")) return "lmg";
            if (weaponId.Contains("energy")) return "energy";
            return "rifle";
        }

        /// Camera shake ("trauma") added per shot.
        public static float FireShake(string cls) => cls switch
        {
            "pistol" => 0.10f, "smg" => 0.06f, "shotgun" => 0.38f, "sniper" => 0.45f, "lmg" => 0.11f, "energy" => 0.08f, _ => 0.09f,
        };

        /// Muzzle flash size (metres) and light intensity per class.
        public static float FlashSize(string cls) => cls switch
        {
            "pistol" => 0.16f, "smg" => 0.15f, "shotgun" => 0.32f, "sniper" => 0.34f, "lmg" => 0.24f, "energy" => 0.2f, _ => 0.22f,
        };

        /// Scale of md's flash mesh (authored for the rifle), per md's README.
        public static float FlashMeshScale(string cls) => cls switch
        {
            "pistol" => 0.6f, "smg" => 0.8f, "shotgun" => 1.2f, "sniper" or "lmg" => 1.4f, _ => 1f,
        };

        public static Color FlashColor(string cls) => cls == "energy" ? new Color(0.35f, 0.8f, 1f) : new Color(1f, 0.72f, 0.38f);
        public static Color TracerColor(string cls) => cls == "energy" ? new Color(0.35f, 0.85f, 1f) : new Color(1f, 0.82f, 0.45f);

        public static string CasingKind(string cls) => cls switch
        {
            "pistol" or "smg" => "pistol", "shotgun" => "shell", "sniper" or "lmg" => "big", "energy" => null, _ => "rifle",
        };

        /// Low-health desaturation weight: 0 above 40 % health, 1 at 0.
        public static float LowHealthWeight(float health01) => Mathf.Clamp01((0.4f - health01) / 0.4f);

        /// Camera kick (degrees) when hurt.
        public static float HurtKick(float damage, float maxHealth) => Mathf.Clamp(damage / Mathf.Max(1f, maxHealth) * 22f, 0.6f, 4.5f);
    }

    /// <summary>When the reload's sounds fire, as a fraction of the reload: magazine out at md's detach frame,
    /// in at the attach frame, then the bolt / pump / slide / power-up near the end (FPArms.json frames).</summary>
    public static class ReloadCues
    {
        public struct Cue { public float at; public string part; }

        public static Cue[] For(string cls, int detach, int attach, int frames)
        {
            float f = Mathf.Max(1, frames);
            float outAt = Mathf.Clamp01((detach - 2) / f);   // the click is just before the mag visibly leaves
            float inAt = Mathf.Clamp01(attach / f);
            float boltAt = Mathf.Clamp01(Mathf.Lerp(inAt, 1f, cls == "pistol" ? 0.45f : 0.6f));
            return new[]
            {
                new Cue { at = outAt, part = "magout" },
                new Cue { at = inAt, part = "magin" },
                new Cue { at = boltAt, part = "bolt" },
            };
        }

        /// Cues crossed while the reload went from p0 to p1 (both 0..1).
        public static int Crossed(Cue[] cues, float p0, float p1, System.Collections.Generic.List<string> into)
        {
            int n = 0;
            foreach (var c in cues)
                if (c.at > p0 && c.at <= p1) { into.Add(c.part); n++; }
            return n;
        }
    }
}
