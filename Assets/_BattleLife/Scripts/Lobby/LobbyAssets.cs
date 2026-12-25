using System;
using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.Lobby
{
    /// <summary>Everything the main-menu diorama needs, collected by the editor menu
    /// "Battle Life/Build Lobby Assets" into Resources/LobbyAssets.asset. Clips that md hasn't
    /// delivered yet stay null and the diorama falls back to code-driven poses.</summary>
    public class LobbyAssets : ScriptableObject
    {
        [Serializable]
        public class Skin
        {
            public string itemId;          // e.g. skin_char_recruit
            public Material material;
            public bool showCrest;
            public Color lightColor = Color.white;
        }

        public GameObject soldier, rifle, floorTile;
        public GameObject[] zombies = Array.Empty<GameObject>();
        public Material[] zombieMaterials = Array.Empty<Material>();
        public GameObject[] props = Array.Empty<GameObject>();
        /// md's environment kit (Battle Life/Build Environment): hazard floor plates for the striped rows
        /// and street lights that line the treadmill.
        public GameObject floorTileAlt;
        public GameObject[] lamps = Array.Empty<GameObject>();
        public List<Skin> skins = new();

        public AnimationClip soldierIdle, soldierWalk, soldierFire, zombieWalk, zombieDeath;
        /// Each zombie type's own clips (same order as zombies[]): md's shamble differs per type.
        public AnimationClip[] zombieWalks = new AnimationClip[0], zombieDeaths = new AnimationClip[0];
        /// md's idle, attack swing and hit flinch per type (same order as zombies[]); null where md made none. Never shared
        /// between types: a type without them keeps its walk-sway idle and instant swing.
        public AnimationClip[] zombieIdles = new AnimationClip[0], zombieAttacks = new AnimationClip[0], zombieHits = new AnimationClip[0];
        /// Seconds into each type's attack clip where the claw lands (md's hit_second), 0 = none.
        public float[] zombieAttackHits = new float[0];
        /// Each type's skull measured from its mesh (vertices skinned to the head bone): xyz the centre and w the radius,
        /// both in the head bone's own space. Zero when not measured.
        public Vector4[] zombieHeads = new Vector4[0];
        public Vector4 ZombieHead(int i) => zombieHeads != null && i >= 0 && i < zombieHeads.Length ? zombieHeads[i] : Vector4.zero;

        /// md's soldier clips per weapon hold (A_Soldier_<set>Idle/Walk/Fire, set = Rifle, Smg, Pistol).
        [Serializable]
        public class ClipSet
        {
            public string set;
            public AnimationClip idle, walk, fire;
            /// Sprint (A_Soldier_<set>Run), null when md hasn't delivered one.
            public AnimationClip run;
            /// md's crouch and roll (A_Soldier_<set>CrouchIdle / CrouchWalk / Roll); null = the code fallbacks (CrouchPose offsets).
            public AnimationClip crouchIdle, crouchWalk, roll;
            /// md's left-hand shot for the dual pistols (A_Soldier_PistolFire_L); `fire` is then the right-hand one.
            public AnimationClip fireL;
            /// Natural ground speeds (m/s, model scale 1) from md's SK_Player_Soldier_Anims.json; 0 = the measured / default ones.
            public float walkSpeed, runSpeed, crouchWalkSpeed;
            /// Crouch clips only count as a pair: idle and walk blend by speed.
            public bool HasCrouch => crouchIdle && crouchWalk;
        }
        public ClipSet[] soldierSets = Array.Empty<ClipSet>();

        /// Ground speed (m/s, model at scale 1) at which each walk clip's planted foot keeps still on the ground,
        /// measured from the clips by the builder; 0 = not measured (code defaults apply).
        public float soldierWalkSpeed;
        /// Same for the run clip (md: 5.0 m/s).
        public float soldierRunSpeed;

        /// md's material variants per zombie type (same order as zombies[]), besides the base zombieMaterials[i].
        [Serializable]
        public class ZombieVariants
        {
            public string type;
            public string[] names = Array.Empty<string>();
            public Material[] materials = Array.Empty<Material>();
        }
        public ZombieVariants[] zombieVariants = Array.Empty<ZombieVariants>();

        /// Looks for zombie type i: the base plus md's variants.
        public int ZombieVariantCount(int i) => 1 + (i >= 0 && i < zombieVariants.Length && zombieVariants[i] != null ? zombieVariants[i].materials.Length : 0);

        /// Material for zombie type i, look v (0 = base, 1.. = md's variants). Shared per variant, never per zombie.
        public Material ZombieMaterial(int i, int v)
        {
            if (v > 0 && i >= 0 && i < zombieVariants.Length && zombieVariants[i] != null && v - 1 < zombieVariants[i].materials.Length
                && zombieVariants[i].materials[v - 1])
                return zombieVariants[i].materials[v - 1];
            return i >= 0 && i < zombieMaterials.Length ? zombieMaterials[i] : null;
        }

        /// Deterministic look for a seed (a networked zombie's id, so every client picks the same one).
        public static int PickVariant(ulong seed, int count)
        {
            if (count <= 1) return 0;
            ulong h = seed * 0x9E3779B97F4A7C15UL;
            h ^= h >> 29; h *= 0xBF58476D1CE4E5B9UL; h ^= h >> 32;
            return (int)(h % (ulong)count);
        }
        public float[] zombieWalkSpeeds = Array.Empty<float>();

        public ClipSet SoldierSet(string set) =>
            Array.Find(soldierSets, s => s.set == set && s.walk) ?? Array.Find(soldierSets, s => s.set == "Rifle" && s.walk)
            ?? new ClipSet { set = "Rifle", idle = soldierIdle, walk = soldierWalk, fire = soldierFire };

        public float ZombieWalkSpeed(int i) => i >= 0 && i < zombieWalkSpeeds.Length ? zombieWalkSpeeds[i] : 0f;

        public AnimationClip ZombieWalk(int i) => i >= 0 && i < zombieWalks.Length && zombieWalks[i] ? zombieWalks[i] : zombieWalk;
        public AnimationClip ZombieDeath(int i) => i >= 0 && i < zombieDeaths.Length && zombieDeaths[i] ? zombieDeaths[i] : zombieDeath;
        static AnimationClip Own(AnimationClip[] a, int i) => a != null && i >= 0 && i < a.Length ? a[i] : null;
        public AnimationClip ZombieIdle(int i) => Own(zombieIdles, i);
        public AnimationClip ZombieAttack(int i) => Own(zombieAttacks, i);
        public AnimationClip ZombieHit(int i) => Own(zombieHits, i);
        public float ZombieAttackHit(int i) => zombieAttackHits != null && i >= 0 && i < zombieAttackHits.Length && ZombieAttack(i) ? zombieAttackHits[i] : 0f;

        static LobbyAssets _loaded;
        public static LobbyAssets Load() => _loaded ? _loaded : _loaded = Resources.Load<LobbyAssets>("LobbyAssets");

        public Skin SkinFor(string itemId) =>
            skins.Find(s => s.itemId == itemId) ?? skins.Find(s => s.itemId == "skin_char_recruit") ?? (skins.Count > 0 ? skins[0] : null);
    }
}
