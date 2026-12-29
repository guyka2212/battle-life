using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using BattleLife.Lobby;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;

namespace BattleLife.EditorTools
{
    /// <summary>Battle Life/Build Lobby Assets: turns md's exports into game-ready assets.
    /// Normal/mask texture import types, humanoid avatars for the soldier and zombies (so md's
    /// clips retarget across both), HDRP Lit materials per character skin from CharacterSkins.json,
    /// and Resources/LobbyAssets.asset for the main-menu diorama. Safe to re-run after md re-exports.</summary>
    public static class LobbyAssetBuilder
    {
        const string Root = "Assets/_BattleLife/Art";
        const string Chars = Root + "/Models/Characters";
        const string MatDir = Root + "/Materials/Characters";
        const string AnimDir = Root + "/Animations";
        const string AssetPath = "Assets/_BattleLife/Resources/LobbyAssets.asset";
        const string WeaponViewsPath = "Assets/_BattleLife/Resources/WeaponViews.asset";

        /// Lowest height (2.5 mm steps, centre line) where a ray along the barrel passes the whole gun unblocked.
        static float ClearLine(GameObject prefab)
        {
            if (!prefab) return 0.15f;
            var go = UnityEngine.Object.Instantiate(prefab, new Vector3(500, 500, 500), Quaternion.identity);
            try
            {
                foreach (var mf in go.GetComponentsInChildren<MeshFilter>()) mf.gameObject.AddComponent<MeshCollider>().sharedMesh = mf.sharedMesh;
                Physics.SyncTransforms();
                float clearFrom = 0.3f;
                for (float y = 0.3f; y >= 0f; y -= 0.0025f)
                {
                    var o = go.transform.TransformPoint(new Vector3(0, y, -1f));
                    bool hit = false;
                    foreach (var h in Physics.RaycastAll(o, go.transform.forward, 3f))
                        if (h.collider.transform.IsChildOf(go.transform)) { hit = true; break; }
                    if (hit) break;
                    clearFrom = y;
                }
                return clearFrom;
            }
            finally { UnityEngine.Object.DestroyImmediate(go); }
        }

        /// md's four gun models for the first-person view / aim down sights.
        public static void BuildWeaponViews()
        {
            int glassed = ArtIntegrationBuilder.ShareGunGlass();   // one clear sight glass for every gun
            if (glassed > 0) Debug.Log($"[Weapons] sight glass shared on {glassed} models");
            var v = AssetDatabase.LoadAssetAtPath<BattleLife.Weapons.WeaponViews>(WeaponViewsPath);
            if (!v)
            {
                v = ScriptableObject.CreateInstance<BattleLife.Weapons.WeaponViews>();
                AssetDatabase.CreateAsset(v, WeaponViewsPath);
            }
            GameObject W(string n) => AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Models/Weapons/SM_Wpn_{n}.fbx");
            v.pistol = W("Pistol"); v.smg = W("SMG"); v.shotgun = W("Shotgun"); v.rifle = W("AssaultRifle");
            v.sniper = W("Sniper"); v.lmg = W("LMG"); v.energy = W("EnergyRifle");
            v.rifleLods = new[] { W("AssaultRifle_LOD1"), W("AssaultRifle_LOD2") }.Where(g => g).ToArray();
            v.pistolLods = new[] { W("Pistol_LOD1"), W("Pistol_LOD2") }.Where(g => g).ToArray();
            v.shotgunLods = new[] { W("Shotgun_LOD1"), W("Shotgun_LOD2") }.Where(g => g).ToArray();
            v.sniperLods = new[] { W("Sniper_LOD1"), W("Sniper_LOD2") }.Where(g => g).ToArray();
            v.lmgLods = new[] { W("LMG_LOD1"), W("LMG_LOD2") }.Where(g => g).ToArray();
            v.energyLods = new[] { W("EnergyRifle_LOD1"), W("EnergyRifle_LOD2") }.Where(g => g).ToArray();
            v.smgLods = new[] { W("SMG_LOD1"), W("SMG_LOD2") }.Where(g => g).ToArray();
            ArtIntegrationBuilder.BuildArms(v);
            v.pistolClear = ClearLine(v.pistol); v.smgClear = ClearLine(v.smg);
            v.shotgunClear = ClearLine(v.shotgun); v.rifleClear = ClearLine(v.rifle);
            EditorUtility.SetDirty(v);
            AssetDatabase.SaveAssets();
        }

        [Serializable] class SkinJson { public string id, baseColor, emission, maskMap, normal; public float emissionIntensity = 1; public float[] lightColor; public bool showCrest; }
        [Serializable] class SkinsFile { public string mesh; public SkinJson[] skins; }

        [MenuItem("Battle Life/Build Lobby Assets")]
        public static void Build()
        {
            BuildWeaponViews();
            BossAssetBuilder.BuildAll();   // md's bosses (Resources/Boss_*.asset)
            FixTextures(Chars + "/Textures");
            FixTextures(Root + "/Textures");
            FixTextures(Root + "/Models/Weapons/Textures");
            var soldierPath = Chars + "/SK_Player_Soldier.fbx";
            var soldierAvatar = MakeHumanoid(soldierPath, null);
            var zombiePaths = new[] { "Walker", "Runner", "Tank" }.Select(t => $"{Chars}/SK_Zombie_{t}.fbx").Where(File.Exists).ToArray();
            foreach (var z in zombiePaths) MakeHumanoid(z, null);

            var a = AssetDatabase.LoadAssetAtPath<LobbyAssets>(AssetPath);
            if (!a)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(AssetPath)!);
                a = ScriptableObject.CreateInstance<LobbyAssets>();
                AssetDatabase.CreateAsset(a, AssetPath);
            }
            a.soldier = AssetDatabase.LoadAssetAtPath<GameObject>(soldierPath);
            a.rifle = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Models/Weapons/SM_Wpn_AssaultRifle.fbx");
            a.floorTile = AssetDatabase.LoadAssetAtPath<GameObject>(Root + "/Models/Environment/SM_Kit_Floor_4x4.fbx");
            a.props = new[]
            {
                "Environment/Props/SM_Prop_Barrier_2m", "Environment/Props/SM_Prop_Crate_Cover", "Environment/Nature/SM_Rock_Large_01",
                "Environment/SM_Wall_SciFi_4m", "Environment/SM_Kit_Pillar_Corner", "Environment/Nature/SM_Grass_Clump_01",
            }.Select(p => AssetDatabase.LoadAssetAtPath<GameObject>($"{Root}/Models/{p}.fbx")).Where(g => g).ToArray();
            EnvironmentBuilder.AssignLobby(a);   // md's env kit (floor plates, barriers, crates, debris, street lights) when built
            a.zombies = zombiePaths.Select(AssetDatabase.LoadAssetAtPath<GameObject>).ToArray();
            a.zombieMaterials = zombiePaths.Select(p => ZombieMaterial(Path.GetFileNameWithoutExtension(p).Replace("SK_Zombie_", ""))).ToArray();
            a.zombieVariants = ArtIntegrationBuilder.ZombieVariants(a.zombies, Chars);
            a.skins = SkinMaterials();

            // md's clips, when delivered (Assets/_BattleLife/Art/Animations/*.fbx).
            a.soldierIdle = a.soldierWalk = a.soldierFire = a.zombieWalk = a.zombieDeath = null;
            a.zombieWalks = new AnimationClip[a.zombies.Length];
            a.zombieDeaths = new AnimationClip[a.zombies.Length];
            // md's Idle / Attack / Hit, per type only: a type without them keeps its sway and instant swing (no borrowing)
            a.zombieIdles = new AnimationClip[a.zombies.Length];
            a.zombieAttacks = new AnimationClip[a.zombies.Length];
            a.zombieHits = new AnimationClip[a.zombies.Length];
            a.zombieAttackHits = new float[a.zombies.Length];
            if (Directory.Exists(AnimDir))
                foreach (var fbx in Directory.GetFiles(AnimDir, "*.fbx"))
                {
                    var p = fbx.Replace('\\', '/');
                    if (p.Contains("SK_FP_Arms")) continue;   // generic first-person rig: ArtIntegrationBuilder.BuildArms
                    bool soldier = p.Contains("Soldier");
                    // SK_Zombie_<Type>_Anims.fbx belongs to the zombie whose model is SK_Zombie_<Type>
                    int zi = System.Array.FindIndex(a.zombies, z => z && Path.GetFileName(p).StartsWith(z.name + "_"));
                    MakeHumanoid(p, soldier ? soldierAvatar : null, clips: true, soldier: soldier);
                    foreach (var clip in AssetDatabase.LoadAllAssetsAtPath(p).OfType<AnimationClip>().Where(c => !c.name.StartsWith("__preview")))
                    {
                        var n = clip.name;
                        if (n.EndsWith("RifleIdle")) a.soldierIdle = clip;
                        else if (n.EndsWith("RifleWalk")) a.soldierWalk = clip;
                        else if (n.EndsWith("RifleFire")) a.soldierFire = clip;
                        else if (n.EndsWith("Zombie_Walk"))
                        {
                            if (zi >= 0) a.zombieWalks[zi] = clip;
                            if (!a.zombieWalk) a.zombieWalk = clip;
                        }
                        else if (n.EndsWith("Zombie_Death"))
                        {
                            if (zi >= 0) a.zombieDeaths[zi] = clip;
                            if (!a.zombieDeath) a.zombieDeath = clip;
                        }
                        else if (zi >= 0 && n.EndsWith("Zombie_Idle")) a.zombieIdles[zi] = clip;
                        else if (zi >= 0 && n.EndsWith("Zombie_Attack"))
                        {
                            a.zombieAttacks[zi] = clip;
                            a.zombieAttackHits[zi] = ArtIntegrationBuilder.AttackHitSecond(p.Replace(".fbx", ".json"), clip.name);
                        }
                        else if (zi >= 0 && n.EndsWith("Zombie_Hit")) a.zombieHits[zi] = clip;
                    }
                }
            // Weapon holds and natural walk speeds (feet planted at rate 1), measured from the clips themselves.
            var soldierClips = Directory.Exists(AnimDir)
                ? Directory.GetFiles(AnimDir, "*Soldier*.fbx").SelectMany(f => AssetDatabase.LoadAllAssetsAtPath(f.Replace('\\', '/')).OfType<AnimationClip>())
                    .Where(c => !c.name.StartsWith("__preview"))
                : Enumerable.Empty<AnimationClip>();
            // md's clip speeds (SK_Player_Soldier_Anims.json next to the anims FBX), where he gives them.
            var animsJson = AnimDir + "/SK_Player_Soldier_Anims.json";
            a.soldierSets = ArtIntegrationBuilder.SoldierSets(soldierClips,
                File.Exists(animsJson) ? ArtIntegrationBuilder.ClipSpeeds(File.ReadAllText(animsJson)) : null);
            // Sets md gave no speeds for (the unchanged pistol and SMG clips): measure their own clips, so they don't
            // borrow the remade rifle walk's 1.5 m/s.
            foreach (var cs in a.soldierSets)
            {
                if (cs.walkSpeed <= 0f && cs.walk) cs.walkSpeed = ArtIntegrationBuilder.MeasureWalkSpeed(a.soldier, cs.walk);
                if (cs.runSpeed <= 0f && cs.run) cs.runSpeed = ArtIntegrationBuilder.MeasureWalkSpeed(a.soldier, cs.run);
                if (cs.crouchWalkSpeed <= 0f && cs.crouchWalk) cs.crouchWalkSpeed = ArtIntegrationBuilder.MeasureWalkSpeed(a.soldier, cs.crouchWalk);
            }
            // The single soldier speeds (lobby squad, base speeds before a weapon picks its set) are the rifle set's:
            // md's json where he gives it, else the rifle clips' own measured speed.
            var rifleSet = a.SoldierSet("Rifle");
            a.soldierWalkSpeed = rifleSet != null && rifleSet.walkSpeed > 0f ? rifleSet.walkSpeed : ArtIntegrationBuilder.MeasureWalkSpeed(a.soldier, a.soldierWalk);
            a.soldierRunSpeed = rifleSet != null && rifleSet.runSpeed > 0f ? rifleSet.runSpeed : ArtIntegrationBuilder.MeasureWalkSpeed(a.soldier, rifleSet?.run);
            Debug.Log("[Lobby] clip speeds " + string.Join("; ", a.soldierSets.Select(x => $"{x.set} walk {x.walkSpeed:F2} run {x.runSpeed:F2} crouch {x.crouchWalkSpeed:F2}")));
            Debug.Log($"[Lobby] soldier run {a.soldierRunSpeed:F2} m/s; zombie variants {string.Join(", ", a.zombieVariants.Select(v => v.type + ":" + string.Join("/", v.names)))}");
            // md's speed from SK_Zombie_<Type>_Anims.json when he gives one (the Runner's full run measures 4.85 from the
            // feet but plants them at his 5.2), else measured from the clip.
            a.zombieWalkSpeeds = a.zombies.Select((z, i) =>
            {
                var json = $"{AnimDir}/{z.name}_Anims.json";
                var walk = a.ZombieWalk(i);
                if (walk && File.Exists(json) && ArtIntegrationBuilder.ClipSpeeds(File.ReadAllText(json)).TryGetValue(walk.name, out var v) && v > 0f) return v;
                return ArtIntegrationBuilder.MeasureWalkSpeed(z, walk);
            }).ToArray();
            a.zombieHeads = a.zombies.Select(ArtIntegrationBuilder.MeasureHead).ToArray();
            Debug.Log($"[Lobby] zombie heads (head-bone space, centre / radius): {string.Join(", ", a.zombies.Select((z, i) => $"{z.name} {(Vector3)a.zombieHeads[i]:F3}/{a.zombieHeads[i].w:F3}"))}");
            Debug.Log($"[Lobby] walk speeds: soldier {a.soldierWalkSpeed:F2} m/s, zombies {string.Join(", ", a.zombies.Select((z, i) => $"{z.name} {a.zombieWalkSpeeds[i]:F2}"))}; soldier sets {string.Join(",", a.soldierSets.Select(x => x.set))}");
            ArtIntegrationBuilder.BuildWeaponSkins();
            ArtIntegrationBuilder.BuildShopIcons();
            EditorUtility.SetDirty(a);
            AssetDatabase.SaveAssets();
            Debug.Log($"[Lobby] assets: {a.skins.Count} skins, {a.zombies.Length} zombies, {a.props.Length} props, clips walk={(bool)a.soldierWalk} fire={(bool)a.soldierFire} zombieWalk={(bool)a.zombieWalk}");
        }

        internal static void FixTextures(string dir)
        {
            if (!Directory.Exists(dir)) return;
            foreach (var f in Directory.GetFiles(dir, "*.png"))
            {
                if (AssetImporter.GetAtPath(f.Replace('\\', '/')) is not TextureImporter ti) continue;
                bool normal = f.EndsWith("_Normal.png"), mask = f.EndsWith("_MaskMap.png");
                bool changed = false;
                if (normal && ti.textureType != TextureImporterType.NormalMap) { ti.textureType = TextureImporterType.NormalMap; changed = true; }
                if (mask && ti.sRGBTexture) { ti.sRGBTexture = false; changed = true; }
                if (changed) ti.SaveAndReimport();
            }
        }

        /// Imports the model as Humanoid. Falls back to Generic when Unity can't map the bones.
        static Avatar MakeHumanoid(string path, Avatar source, bool clips = false, bool soldier = false)
        {
            if (AssetImporter.GetAtPath(path) is not ModelImporter mi) return null;
            bool dirty = false;
            if (mi.animationType != ModelImporterAnimationType.Human) { mi.animationType = ModelImporterAnimationType.Human; dirty = true; }
            var setup = source ? ModelImporterAvatarSetup.CopyFromOther : ModelImporterAvatarSetup.CreateFromThisModel;
            if (mi.avatarSetup != setup || mi.sourceAvatar != source) { mi.avatarSetup = setup; mi.sourceAvatar = source; dirty = true; }
            if (clips)
            {
                // Always start from the takes in the file: saved clip settings keep the old frame ranges,
                // so a re-exported clip with a new length would otherwise stay trimmed to the old one.
                var old = mi.clipAnimations;
                var takes = mi.defaultClipAnimations;
                foreach (var c in takes)
                {
                    ArtIntegrationBuilder.SetClipImport(c, soldier);
                    var prev = System.Array.Find(old, o => o.name == c.name);
                    if (prev == null || prev.firstFrame != c.firstFrame || prev.lastFrame != c.lastFrame || ArtIntegrationBuilder.SetClipImport(prev, soldier))
                        dirty = true;
                }
                if (old.Length != takes.Length) dirty = true;
                mi.clipAnimations = takes;
            }
            if (dirty) mi.SaveAndReimport();
            var avatar = AssetDatabase.LoadAllAssetsAtPath(path).OfType<Avatar>().FirstOrDefault();
            if (source == null && (avatar == null || !avatar.isHuman || !avatar.isValid))
            {
                Debug.LogWarning($"[Lobby] {path}: humanoid mapping failed, using Generic");
                mi.animationType = ModelImporterAnimationType.Generic;
                mi.SaveAndReimport();
                return null;
            }
            return avatar;
        }

        static List<LobbyAssets.Skin> SkinMaterials()
        {
            var list = new List<LobbyAssets.Skin>();
            var file = JsonUtility.FromJson<SkinsFile>(File.ReadAllText(Chars + "/CharacterSkins.json"));
            foreach (var s in file.skins)
            {
                var col = s.lightColor is { Length: >= 3 } c ? new Color(c[0], c[1], c[2]) : Color.white;
                var mat = Lit($"M_Soldier_{s.id}", Chars + "/" + s.baseColor, Chars + "/" + s.maskMap, Chars + "/" + s.normal,
                    Chars + "/" + s.emission, s.emissionIntensity * 40f, doubleSided: true);
                list.Add(new LobbyAssets.Skin { itemId = "skin_char_" + s.id.ToLowerInvariant(), material = mat, showCrest = s.showCrest, lightColor = col });
            }
            return list;
        }

        static Material ZombieMaterial(string type)
        {
            string t(string k) => $"{Chars}/Textures/T_Zombie_{type}_{k}.png";
            return Lit($"M_Zombie_{type}", t("BaseColor"), t("MaskMap"), t("Normal"), t("Emission"), ArtIntegrationBuilder.ZombieEmission(type));
        }

        /// HDRP Lit material from md's texture set. Emission is in nits, scaled for the lobby's night exposure.
        /// doubleSided: md's remade soldier has no inner faces, so its armour plates are shells that must render
        /// (and cast shadows) from both sides; back faces flip their normal to face the viewer.
        internal static Material Lit(string name, string baseColor, string mask, string normal, string emission, float emissionIntensity,
                                     bool doubleSided = false)
        {
            Directory.CreateDirectory(MatDir);
            var path = $"{MatDir}/{name}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!m) { m = new Material(Shader.Find("HDRP/Lit")); AssetDatabase.CreateAsset(m, path); }
            m.shader = Shader.Find("HDRP/Lit");
            m.SetColor("_BaseColor", Color.white);
            m.SetTexture("_BaseColorMap", AssetDatabase.LoadAssetAtPath<Texture2D>(baseColor));
            var maskTex = AssetDatabase.LoadAssetAtPath<Texture2D>(mask);
            m.SetTexture("_MaskMap", maskTex);
            m.SetFloat("_MetallicRemapMax", 1f);
            m.SetFloat("_SmoothnessRemapMax", 1f);
            m.SetTexture("_NormalMap", AssetDatabase.LoadAssetAtPath<Texture2D>(normal));
            var em = AssetDatabase.LoadAssetAtPath<Texture2D>(emission);
            m.SetTexture("_EmissiveColorMap", em);
            m.SetColor("_EmissiveColor", em ? Color.white * emissionIntensity : Color.black);
            m.SetColor("_EmissiveColorLDR", em ? Color.white : Color.black);
            m.SetFloat("_EmissiveIntensity", emissionIntensity);
            SetDoubleSided(m, doubleSided);
            HDMaterial.ValidateMaterial(m);
            EditorUtility.SetDirty(m);
            return m;
        }

        /// HDRP Lit double-sided (cull off for colour, depth and shadow passes once validated); Flip = 0.
        internal static void SetDoubleSided(Material m, bool on)
        {
            m.SetFloat("_DoubleSidedEnable", on ? 1f : 0f);
            if (on) m.SetFloat("_DoubleSidedNormalMode", 0f);   // Flip: a plate's inside lights like its outside
            m.SetFloat("_CullMode", on ? 0f : 2f);
            m.SetFloat("_CullModeForward", on ? 0f : 2f);
            m.doubleSidedGI = on;
        }
    }
}
