using System.Collections.Generic;
using System.IO;
using System.Linq;
using BattleLife.Lobby;
using BattleLife.UI;
using BattleLife.Weapons;
using Newtonsoft.Json.Linq;
using UnityEditor;
using UnityEngine;

namespace BattleLife.EditorTools
{
    /// <summary>Part of "Battle Life/Build Lobby Assets": md's first-person arms (clips, skin materials, reload frames),
    /// team masks, weapon skins (WeaponSkins.json -> Resources/WeaponSkinSet), shop icons (Art/Icons ->
    /// Resources/ShopIconSet) and the walk speed measured from each walk clip.</summary>
    public static class ArtIntegrationBuilder
    {
        const string Root = "Assets/_BattleLife/Art";
        const string Chars = Root + "/Models/Characters";
        const string ArmsFbx = Chars + "/SK_FP_Arms.fbx";
        const string ArmsAnims = Root + "/Animations/SK_FP_Arms_Anims.fbx";
        const string SkinSetPath = "Assets/_BattleLife/Resources/WeaponSkinSet.asset";
        const string IconSetPath = "Assets/_BattleLife/Resources/ShopIconSet.asset";

        static readonly string[] ArmsSets = { "Rifle", "SMG", "Shotgun", "Pistol" };

        /// Arms model, its clips (A_FP_&lt;set&gt;_&lt;Idle|Walk|Fire|Reload&gt;, plus the pistol pair's Fire_R/_L, Equip, ADS and ADSFire_R/_L), skins and team masks into WeaponViews.
        public static void BuildArms(WeaponViews v)
        {
            v.arms = File.Exists(ArmsFbx) ? AssetDatabase.LoadAssetAtPath<GameObject>(ArmsFbx) : null;
            v.armsSets = new WeaponViews.ArmsSet[0];
            v.armsSkins = new List<WeaponViews.ArmsSkin>();
            v.armsTeamMask = MaskTexture(Chars + "/Textures/T_FP_Arms_TeamMask.png");
            v.soldierTeamMask = MaskTexture(Chars + "/Textures/T_Player_Soldier_TeamMask.png");
            v.armsAnimsJson = AssetDatabase.LoadAssetAtPath<TextAsset>(ArmsAnims.Replace(".fbx", ".json"));   // null when md gives none
            if (!v.arms || !File.Exists(ArmsAnims)) return;

            SetupClips(ArmsAnims, ArmsClipLoops);
            var clips = AssetDatabase.LoadAllAssetsAtPath(ArmsAnims).OfType<AnimationClip>().Where(c => !c.name.StartsWith("__preview")).ToList();
            var json = JObject.Parse(File.ReadAllText(Chars + "/FPArms.json"));
            var sets = new List<WeaponViews.ArmsSet>();
            foreach (var set in ArmsSets)
            {
                AnimationClip C(string kind) => clips.Find(c => c.name == $"A_FP_{set}_{kind}");
                var s = new WeaponViews.ArmsSet
                {
                    set = set, idle = C("Idle"), walk = C("Walk"), fire = C("Fire") ?? C("Fire_R"), reload = C("Reload"),
                    fireL = C("Fire_L"), fireR = C("Fire_R"), equip = C("Equip"), ads = C("ADS"),
                    adsFire = C("ADSFire") ?? C("ADSFire_R"), adsFireL = C("ADSFire_L"),
                };
                if (json["reload"]?[set] is JObject r)
                {
                    s.detach = (int)r["detach"]; s.attach = (int)r["attach"]; s.frames = (int)r["frames"];
                }
                if (s.idle) sets.Add(s);
            }
            v.armsSets = sets.ToArray();
            v.weaponReloads = WeaponReloads(v.armsAnimsJson ? v.armsAnimsJson.text : null, clips);

            // Same skin ids and emission as the soldier (CharacterSkins.json), md's T_FP_Arms_<Skin>_* textures.
            var skins = JObject.Parse(File.ReadAllText(Chars + "/CharacterSkins.json"))["skins"] as JArray;
            string tex = Chars + "/Textures/T_FP_Arms_";
            foreach (var sk in skins ?? new JArray())
            {
                string id = (string)sk["id"];
                if (!File.Exists($"{tex}{id}_BaseColor.png")) continue;
                float ei = (float?)sk["emissionIntensity"] ?? 1f;
                var mat = LobbyAssetBuilder.Lit($"M_FP_Arms_{id}", $"{tex}{id}_BaseColor.png", tex + "MaskMap.png", tex + "Normal.png",
                    $"{tex}{id}_Emission.png", ei * 40f);
                v.armsSkins.Add(new WeaponViews.ArmsSkin { itemId = "skin_char_" + id.ToLowerInvariant(), material = mat });
            }
            Debug.Log($"[Arms] {sets.Count} clip sets ({string.Join(",", sets.Select(x => x.set))}), {v.armsSkins.Count} skins");
        }

        /// md's reload_clip_per_weapon + reloads.<clip> (detach_frame, attach_frame, frames) from SK_FP_Arms_Anims.json:
        /// each weapon's own reload clip and magazine frames. Weapons whose clip is missing from the file are left out.
        public static List<WeaponViews.WeaponReload> WeaponReloads(string animsJson, IReadOnlyList<AnimationClip> clips)
        {
            var list = new List<WeaponViews.WeaponReload>();
            if (string.IsNullOrEmpty(animsJson)) return list;
            var root = JObject.Parse(animsJson);
            if (root["reload_clip_per_weapon"] is not JObject per) return list;
            foreach (var p in per.Properties())
            {
                string clipName = (string)p.Value;
                var clip = clips.FirstOrDefault(c => c && c.name == clipName);
                if (!clip) { Debug.LogWarning($"[Arms] {p.Name}: reload clip {clipName} not in the anims file"); continue; }
                var r = root["reloads"]?[clipName] as JObject;
                if (r == null) continue;   // its set's own reload (FPArms.json frames) stays
                list.Add(new WeaponViews.WeaponReload
                {
                    weaponClass = p.Name, clip = clip, detach = (int)r["detach_frame"], attach = (int)r["attach_frame"], frames = (int)r["frames"],
                });
            }
            return list;
        }

        /// Seconds into md's attack clip where the claw lands (hit_second in SK_Zombie_<Type>_Anims.json), 0 when not given.
        public static float AttackHitSecond(string animsJsonPath, string clipName)
        {
            if (!File.Exists(animsJsonPath)) return 0f;
            foreach (var c in JObject.Parse(File.ReadAllText(animsJsonPath))["clips"] as JArray ?? new JArray())
                if (c is JObject o && (string)o["clip"] == clipName && o["hit_second"] is { } h) return (float)h;
            return 0f;
        }

        /// Emission (nits) of a zombie type's eyes, boils and wounds. md's remade Walker and Tank glow like his renders
        /// at 4, and so does the remade Runner.
        public static float ZombieEmission(string type) => WalkerEmission;   // all three remade zombies (Runner 8 -> 4, 2026-12-29)
        public const float WalkerEmission = 4f;

        /// Arms takes that loop: idle, walk and the aimed hold (A_FP_*_ADS); shots, reloads and the draw play once.
        public static bool ArmsClipLoops(string clip) => clip.EndsWith("_Idle") || clip.EndsWith("_Walk") || clip.EndsWith("_ADS");

        /// Loop flags on every take, re-read from the file (a re-export may change frame ranges).
        public static void SetupClips(string path, System.Func<string, bool> loop)
        {
            if (AssetImporter.GetAtPath(path) is not ModelImporter mi) return;
            var clips = mi.defaultClipAnimations;
            bool dirty = mi.clipAnimations.Length != clips.Length || mi.animationType != ModelImporterAnimationType.Generic;
            foreach (var c in clips)
            {
                c.loopTime = loop(c.name);
                var prev = System.Array.Find(mi.clipAnimations, o => o.name == c.name);
                if (prev == null || prev.loopTime != c.loopTime || prev.firstFrame != c.firstFrame || prev.lastFrame != c.lastFrame) dirty = true;
            }
            if (!dirty) return;
            mi.animationType = ModelImporterAnimationType.Generic;
            mi.clipAnimations = clips;
            mi.SaveAndReimport();
        }

        /// Team masks are data: linear, uncompressed so the hard plate edges stay clean.
        static Texture2D MaskTexture(string path)
        {
            if (AssetImporter.GetAtPath(path) is not TextureImporter ti) return null;
            if (ti.sRGBTexture || ti.textureCompression != TextureImporterCompression.Uncompressed)
            {
                ti.sRGBTexture = false;
                ti.textureCompression = TextureImporterCompression.Uncompressed;
                ti.SaveAndReimport();
            }
            return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
        }

        /// WeaponSkins.json -> Resources/WeaponSkinSet.asset.
        // ------------------------------------------------------------ sight glass

        public const string GunGlassPath = "Assets/_BattleLife/Art/Materials/Weapons/M_Wpn_Glass.mat";
        public static readonly Color GunGlassColor = new(0.02f, 0.03f, 0.03f, 0.03f);   // alpha never above 0.05
        public const float GunGlassSmoothness = 0.98f;

        /// One clear HDRP glass for every gun's sight (md's "Glass" slot; the name keeps "Glass" for ViewModel's real-sight
        /// lookup): transparent, alpha 0.03, black-green tint, no refraction, no preserved specular, no SSR, no shadow.
        public static Material GunGlass()
        {
            var m = AssetDatabase.LoadAssetAtPath<Material>(GunGlassPath);
            if (!m)
            {
                Directory.CreateDirectory(Path.GetDirectoryName(GunGlassPath));
                m = new Material(Shader.Find("HDRP/Lit")) { name = "M_Wpn_Glass" };
                AssetDatabase.CreateAsset(m, GunGlassPath);
            }
            m.shader = Shader.Find("HDRP/Lit");
            m.SetFloat("_SurfaceType", 1f);   // transparent
            m.SetFloat("_BlendMode", 0f);     // alpha
            m.SetFloat("_AlphaCutoffEnable", 0f);
            m.SetColor("_BaseColor", GunGlassColor);
            m.SetFloat("_Metallic", 0f);
            m.SetFloat("_Smoothness", GunGlassSmoothness);
            m.SetFloat("_RefractionModel", 0f);
            m.SetFloat("_EnableBlendModePreserveSpecularLighting", 0f);
            m.SetFloat("_ReceivesSSRTransparent", 0f);
            m.SetFloat("_TransparentDepthPrepassEnable", 0f);
            m.SetFloat("_TransparentDepthPostpassEnable", 0f);
            m.SetFloat("_DoubleSidedEnable", 0f);
            m.SetColor("_EmissiveColor", Color.black);
            m.enableInstancing = true;
            UnityEngine.Rendering.HighDefinition.HDMaterial.ValidateMaterial(m);
            m.SetShaderPassEnabled("ShadowCaster", false);
            EditorUtility.SetDirty(m);
            return m;
        }

        /// Points every SM_Wpn_*.fbx's embedded "Glass" material at GunGlass (importer remap: survives re-imports).
        /// Returns how many models were re-imported.
        public static int ShareGunGlass()
        {
            var glass = GunGlass();
            AssetDatabase.SaveAssets();
            var id = new AssetImporter.SourceAssetIdentifier(typeof(Material), "Glass");
            int n = 0;
            foreach (var f in Directory.GetFiles("Assets/_BattleLife/Art/Models/Weapons", "SM_Wpn_*.fbx"))
            {
                var p = f.Replace('\\', '/');
                if (AssetImporter.GetAtPath(p) is not ModelImporter mi) continue;
                bool hasGlass = AssetDatabase.LoadAllAssetsAtPath(p).OfType<Material>().Any(x => x.name == "Glass")
                                || mi.GetExternalObjectMap().ContainsKey(id);
                if (!hasGlass) continue;
                if (mi.GetExternalObjectMap().TryGetValue(id, out var cur) && cur == glass) continue;
                mi.AddRemap(id, glass);
                mi.SaveAndReimport();
                n++;
            }
            return n;
        }

        public static void BuildWeaponSkins()
        {
            const string dir = Root + "/Models/Weapons";
            if (!File.Exists(dir + "/WeaponSkins.json")) return;
            var json = JObject.Parse(File.ReadAllText(dir + "/WeaponSkins.json"));
            var set = AssetDatabase.LoadAssetAtPath<WeaponSkinSet>(SkinSetPath);
            if (!set) { set = ScriptableObject.CreateInstance<WeaponSkinSet>(); AssetDatabase.CreateAsset(set, SkinSetPath); }
            set.skins.Clear();
            set.items.Clear();
            Color Col(JToken t) => t is JArray a && a.Count >= 3 ? new Color((float)a[0], (float)a[1], (float)a[2]) : Color.black;
            Texture2D Tex(JToken t) => t == null ? null : AssetDatabase.LoadAssetAtPath<Texture2D>($"{dir}/{(string)t}");
            foreach (var skin in (json["skins"] as JObject)?.Properties() ?? Enumerable.Empty<JProperty>())
            {
                var s = new WeaponSkinSet.Skin { name = skin.Name };
                foreach (var slot in ((JObject)skin.Value).Properties())
                {
                    var o = (JObject)slot.Value;
                    s.slots.Add(new WeaponSkinSet.Slot
                    {
                        slot = slot.Name, baseColor = Col(o["baseColor"]), metallic = (float?)o["metallic"] ?? 0f,
                        smoothness = (float?)o["smoothness"] ?? 0.5f, emission = Col(o["emission"]),
                        emissionIntensity = (float?)o["emissionIntensity"] ?? 0f, baseMap = Tex(o["baseMap"]),
                        emissionMap = Tex(o["emissionMap"]), tiling = (float?)o["tiling"] ?? 1f,
                    });
                }
                set.skins.Add(s);
            }
            foreach (var item in (json["items"] as JObject)?.Properties() ?? Enumerable.Empty<JProperty>())
                set.items.Add(new WeaponSkinSet.Item { itemId = item.Name, mesh = (string)item.Value["mesh"], skin = (string)item.Value["skin"] });
            set.meshMaps.Clear();
            foreach (var file in Directory.GetFiles(dir, "SM_Wpn_*_Skins.json"))
                AddTextureSetSkins(set, dir, file.Replace('\\', '/'));
            EditorUtility.SetDirty(set);
            Debug.Log($"[WeaponSkins] {set.skins.Count} skins ({set.skins.Count(k => !string.IsNullOrEmpty(k.mesh))} baked per mesh), {set.items.Count} items");
        }

        /// md's SM_Wpn_&lt;X&gt;_Skins.json: one baked BaseColor + Emission per skin (UV0) and a Normal/MaskMap shared by
        /// all of them, for SM_Wpn_&lt;X&gt; only. Other guns keep the shared WeaponSkins.json look.
        static void AddTextureSetSkins(WeaponSkinSet set, string dir, string file)
        {
            string mesh = Path.GetFileNameWithoutExtension(file);
            mesh = mesh.Substring(0, mesh.Length - "_Skins".Length);
            var json = JObject.Parse(File.ReadAllText(file));
            Texture2D Tex(JToken t)
            {
                if (t == null) return null;
                var name = (string)t;
                return AssetDatabase.LoadAssetAtPath<Texture2D>($"{dir}/Textures/{name}") ?? AssetDatabase.LoadAssetAtPath<Texture2D>($"{dir}/{name}");
            }
            set.meshMaps.Add(new WeaponSkinSet.MeshMaps { mesh = mesh, normalMap = Tex(json["normalMap"]), maskMap = Tex(json["maskMap"]) });
            int n = 0;
            foreach (var skin in (json["skins"] as JObject)?.Properties() ?? Enumerable.Empty<JProperty>())
            {
                var o = (JObject)skin.Value;
                var baseMap = Tex(o["baseColor"]);
                if (!baseMap) { Debug.LogWarning($"[WeaponSkins] {mesh} {skin.Name}: base colour map not found"); continue; }
                set.skins.Add(WeaponSkinSet.TextureSetSkin(skin.Name, mesh, baseMap, Tex(o["emission"]), (float?)o["emissionIntensity"] ?? 0f));
                n++;
            }
            Debug.Log($"[WeaponSkins] {mesh}: {n} baked skins");
        }

        /// Art/Icons/icons.json -> Resources/ShopIconSet.asset (references md's PNGs, no copies).
        public static void BuildShopIcons()
        {
            const string dir = Root + "/Icons";
            if (!File.Exists(dir + "/icons.json")) return;
            var json = JObject.Parse(File.ReadAllText(dir + "/icons.json"));
            var set = AssetDatabase.LoadAssetAtPath<ShopIconSet>(IconSetPath);
            if (!set) { set = ScriptableObject.CreateInstance<ShopIconSet>(); AssetDatabase.CreateAsset(set, IconSetPath); }
            set.icons.Clear();
            foreach (var p in (json["icons"] as JObject)?.Properties() ?? Enumerable.Empty<JProperty>())
            {
                string path = $"{dir}/{(string)p.Value["file"]}";
                if (AssetImporter.GetAtPath(path) is TextureImporter ti && (ti.mipmapEnabled || !ti.alphaIsTransparency))
                {
                    ti.mipmapEnabled = false;
                    ti.alphaIsTransparency = true;
                    ti.SaveAndReimport();
                }
                var tex = AssetDatabase.LoadAssetAtPath<Texture2D>(path);
                if (tex) set.icons.Add(new ShopIconSet.Entry { itemId = p.Name, texture = tex });
            }
            EditorUtility.SetDirty(set);
            Debug.Log($"[ShopIcons] {set.icons.Count} icons");
        }

        /// The soldier's clip sets: A_Soldier_&lt;Rifle|Smg|Pistol&gt;&lt;Idle|Walk|Fire|Run|CrouchIdle|CrouchWalk|Roll&gt; from the
        /// soldier anims file. Each set takes what it has: a set without crouch or roll clips keeps the code fallbacks.
        /// clipSpeeds: clip name -> natural speed (m/s, scale 1) from md's SK_Player_Soldier_Anims.json, when there is one.
        public static LobbyAssets.ClipSet[] SoldierSets(IEnumerable<AnimationClip> clips, IReadOnlyDictionary<string, float> clipSpeeds = null)
        {
            var list = clips.ToList();
            var sets = new List<LobbyAssets.ClipSet>();
            foreach (var set in new[] { "Rifle", "Smg", "Pistol" })
            {
                AnimationClip C(string k) => list.Find(c => c.name.EndsWith("_" + set + k) || c.name == set + k);
                float V(AnimationClip c) => c && clipSpeeds != null && clipSpeeds.TryGetValue(c.name, out var v) ? v : 0f;
                var s = new LobbyAssets.ClipSet
                {
                    set = set, idle = C("Idle"), walk = C("Walk"), fire = C("Fire") ?? C("Fire_R"), run = C("Run"),
                    crouchIdle = C("CrouchIdle"), crouchWalk = C("CrouchWalk"), roll = C("Roll"), fireL = C("Fire_L"),
                };
                s.walkSpeed = V(s.walk); s.runSpeed = V(s.run); s.crouchWalkSpeed = V(s.crouchWalk);
                if (s.walk) sets.Add(s);
            }
            return sets.ToArray();
        }

        /// md's SK_Player_Soldier_Anims.json: {"clips":[{"clip":"A_Soldier_RifleWalk","speed":1.5,...}]} -> clip name -> speed.
        public static Dictionary<string, float> ClipSpeeds(string json)
        {
            var d = new Dictionary<string, float>();
            if (string.IsNullOrEmpty(json)) return d;
            foreach (var c in JObject.Parse(json)["clips"] as JArray ?? new JArray())
                if (c is JObject o && (string)o["clip"] is { } name && o["speed"] is { } v && v.Type is JTokenType.Float or JTokenType.Integer)
                    d[name] = (float)v;
            return d;
        }

        /// Import settings for one of md's humanoid clips. Soldier clips keep md's authored facing and ground position
        /// (keepOriginal*): his bladed rifle stance would otherwise be turned ~20 degrees off the aim by Unity's body-orientation
        /// default. The roll plays once and its travel is not baked into the pose: the motor moves the player
        /// (root motion is off), so the body must not travel a second time inside the clip.
        public static bool SetClipImport(ModelImporterClipAnimation c, bool soldier)
        {
            bool roll = c.name.EndsWith("Roll"), death = c.name.Contains("Death");
            bool once = c.name.EndsWith("_Attack") || c.name.EndsWith("_Hit");   // md's zombie swing and flinch play once
            bool loop = !death && !roll && !once, lockXZ = !roll;
            bool changed = c.loopTime != loop || !c.lockRootRotation || !c.lockRootHeightY || c.lockRootPositionXZ != lockXZ
                           || (soldier && (!c.keepOriginalOrientation || !c.keepOriginalPositionXZ));
            c.loopTime = loop;
            c.lockRootRotation = c.lockRootHeightY = true;
            c.lockRootPositionXZ = lockXZ;
            // Everything else (height base, zombies) stays at the file's defaults.
            if (soldier) c.keepOriginalOrientation = c.keepOriginalPositionXZ = true;
            return changed;
        }

        /// md's zombie looks from ZombieVariants.json: one shared material per variant (BaseColor + Emission swapped,
        /// the type's MaskMap and Normal kept), in the order of `zombies`.
        public static LobbyAssets.ZombieVariants[] ZombieVariants(GameObject[] zombies, string charsDir)
        {
            var path = charsDir + "/ZombieVariants.json";
            var result = new LobbyAssets.ZombieVariants[zombies.Length];
            JObject root = System.IO.File.Exists(path) ? JObject.Parse(System.IO.File.ReadAllText(path)) : null;
            for (int i = 0; i < zombies.Length; i++)
            {
                var v = new LobbyAssets.ZombieVariants { type = zombies[i] ? zombies[i].name.Replace("SK_Zombie_", "") : "" };
                result[i] = v;
                if (root?["variants"]?[v.type] is not JObject types) continue;
                var names = new List<string>(); var mats = new List<Material>();
                foreach (var p in types.Properties())
                {
                    if (p.Name == "base") continue;
                    string tex(string k) => $"{charsDir}/Textures/T_Zombie_{v.type}_{k}.png";
                    var m = LobbyAssetBuilder.Lit($"M_Zombie_{v.type}_{p.Name}", (string)p.Value["baseColor"], tex("MaskMap"), tex("Normal"),
                        (string)p.Value["emission"], ZombieEmission(v.type));
                    names.Add(p.Name); mats.Add(m);
                }
                v.names = names.ToArray(); v.materials = mats.ToArray();
            }
            return result;
        }

        /// Ground speed (m/s, model at scale 1) of an in-place walk clip: how fast the planted foot slides back.
        /// Samples the clip on the model; median foot speed while it is near its lowest.
        /// 0 when it can't tell.
        /// The skull of a humanoid model as a sphere in its head bone's space: the bounds of the LOD0 vertices skinned mostly
        /// to the head bone (bind pose); radius 0.85 of the largest half extent so the jaw and ears don't widen it much.
        /// Zero when the model has no head bone or no such vertices.
        public static Vector4 MeasureHead(GameObject model)
        {
            if (!model) return Vector4.zero;
            var anim = model.GetComponentInChildren<Animator>();
            var headBone = anim && anim.avatar && anim.avatar.isHuman ? FindBone(model.transform, anim.avatar, "Head") : null;
            if (!headBone) return Vector4.zero;
            foreach (var smr in model.GetComponentsInChildren<SkinnedMeshRenderer>(true).Where(r => BattleLife.Characters.CharacterRig.LodLevel(r.name) <= 0))
            {
                int hi = System.Array.IndexOf(smr.bones, headBone);
                var mesh = smr.sharedMesh;
                if (hi < 0 || !mesh) continue;
                var bind = mesh.bindposes[hi]; var w = mesh.boneWeights; var v = mesh.vertices;
                bool any = false; var b = new Bounds();
                for (int k = 0; k < v.Length && k < w.Length; k++)
                {
                    if (w[k].boneIndex0 != hi || w[k].weight0 < 0.5f) continue;
                    var p = bind.MultiplyPoint3x4(v[k]);
                    if (!any) { b = new Bounds(p, Vector3.zero); any = true; } else b.Encapsulate(p);
                }
                if (any) return new Vector4(b.center.x, b.center.y, b.center.z, 0.85f * Mathf.Max(b.extents.x, Mathf.Max(b.extents.y, b.extents.z)));
            }
            return Vector4.zero;
        }

        static Transform FindBone(Transform root, Avatar avatar, string human)
        {
            var hb = avatar.humanDescription.human.FirstOrDefault(h => h.humanName == human);
            if (string.IsNullOrEmpty(hb.boneName)) return null;
            return root.GetComponentsInChildren<Transform>(true).FirstOrDefault(t => t.name == hb.boneName);
        }

        public static float MeasureWalkSpeed(GameObject model, AnimationClip clip)
        {
            if (!model || !clip || clip.length <= 0f) return 0f;
            var go = Object.Instantiate(model);
            go.hideFlags = HideFlags.HideAndDontSave;
            try
            {
                var anim = go.GetComponentInChildren<Animator>();
                if (!anim || !anim.avatar || !anim.avatar.isHuman) return 0f;
                var feet = new[] { anim.GetBoneTransform(HumanBodyBones.LeftFoot), anim.GetBoneTransform(HumanBodyBones.RightFoot) };
                const int n = 90;
                float dt = clip.length / n;
                var pos = new Vector3[2, n + 1];
                for (int i = 0; i <= n; i++)
                {
                    clip.SampleAnimation(anim.gameObject, i * dt);   // (an edit-time playable graph does not move the bones)
                    for (int f = 0; f < 2; f++) pos[f, i] = go.transform.InverseTransformPoint(feet[f].position);
                }
                var speeds = new List<float>();
                for (int f = 0; f < 2; f++)
                {
                    float minY = float.MaxValue;
                    for (int i = 0; i <= n; i++) minY = Mathf.Min(minY, pos[f, i].y);
                    for (int i = 1; i < n; i++)
                        if (pos[f, i].y < minY + 0.015f)
                            speeds.Add(-(pos[f, i + 1].z - pos[f, i - 1].z) / (2f * dt));
                }
                if (speeds.Count < 4) return 0f;
                speeds.Sort();
                return Mathf.Max(0f, speeds[speeds.Count / 2]);
            }
            finally { Object.DestroyImmediate(go); }
        }
    }
}
