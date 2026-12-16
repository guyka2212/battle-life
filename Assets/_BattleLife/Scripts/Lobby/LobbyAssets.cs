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

        /// md's soldier clips per weapon hold (A_Soldier_<set>Idle/Walk/Fire, set = Rifle, Smg, Pistol).
        [Serializable]
        public class ClipSet
        {
            public string set;
            public AnimationClip idle, walk, fire;
        }
        public ClipSet[] soldierSets = Array.Empty<ClipSet>();

        /// Ground speed (m/s, model at scale 1) at which each walk clip's planted foot keeps still on the ground,
        /// measured from the clips by the builder; 0 = not measured (code defaults apply).
        public float soldierWalkSpeed;
        public float[] zombieWalkSpeeds = Array.Empty<float>();

        public ClipSet SoldierSet(string set) =>
            Array.Find(soldierSets, s => s.set == set && s.walk) ?? Array.Find(soldierSets, s => s.set == "Rifle" && s.walk)
            ?? new ClipSet { set = "Rifle", idle = soldierIdle, walk = soldierWalk, fire = soldierFire };

        public float ZombieWalkSpeed(int i) => i >= 0 && i < zombieWalkSpeeds.Length ? zombieWalkSpeeds[i] : 0f;

        public AnimationClip ZombieWalk(int i) => i >= 0 && i < zombieWalks.Length && zombieWalks[i] ? zombieWalks[i] : zombieWalk;
        public AnimationClip ZombieDeath(int i) => i >= 0 && i < zombieDeaths.Length && zombieDeaths[i] ? zombieDeaths[i] : zombieDeath;

        static LobbyAssets _loaded;
        public static LobbyAssets Load() => _loaded ? _loaded : _loaded = Resources.Load<LobbyAssets>("LobbyAssets");

        public Skin SkinFor(string itemId) =>
            skins.Find(s => s.itemId == itemId) ?? skins.Find(s => s.itemId == "skin_char_recruit") ?? (skins.Count > 0 ? skins[0] : null);
    }
}
