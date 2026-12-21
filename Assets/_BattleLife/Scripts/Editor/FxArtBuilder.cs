using System.Collections.Generic;
using System.IO;
using System.Linq;
using BattleLife.Fx;
using UnityEditor;
using UnityEngine;

namespace BattleLife.EditorTools
{
    /// <summary>Wires md's VFX art (Assets/_BattleLife/Art/VFX, read only) into Resources/Fx/FxArt.asset:
    /// decal and flipbook textures by effect name, muzzle flash variations packed into 2x2 atlases per class,
    /// and copies of the card meshes with white vertex colours (the Fx shader multiplies by vertex colour).
    /// Generated files live in Resources/Fx/Art; md's files and their import settings are never touched.</summary>
    public static class FxArtBuilder
    {
        public const string ArtDir = "Assets/_BattleLife/Art/VFX";
        public const string OutDir = "Assets/_BattleLife/Resources/Fx/Art";
        public const string AssetPath = "Assets/_BattleLife/Resources/Fx/FxArt.asset";

        static readonly string[] FlashFiles = { "Pistol", "Rifle", "Shotgun", "Heavy", "Energy" };

        [MenuItem("Battle Life/Fx/Build Fx Art")]
        public static string Build()
        {
            if (!AssetDatabase.IsValidFolder(ArtDir)) { Debug.LogWarning("[Fx] md's VFX art is not in the project yet"); return "no art"; }
            Directory.CreateDirectory(OutDir);
            var art = AssetDatabase.LoadAssetAtPath<FxArt>(AssetPath);
            if (!art) { art = ScriptableObject.CreateInstance<FxArt>(); AssetDatabase.CreateAsset(art, AssetPath); }
            var log = new List<string>();

            // decals: base colour (+ opacity in alpha); variations share the effect name
            art.textures.Clear();
            void Decal(string effect, string pattern)
            {
                foreach (var path in Find($"{ArtDir}/Decals", pattern))
                    art.textures.Add(new FxArt.Named { name = effect, texture = AssetDatabase.LoadAssetAtPath<Texture2D>(path) });
            }
            Decal("hole_concrete", "T_VFX_Decal_BulletHole_Concrete_*_BaseColor.png");
            Decal("hole_metal", "T_VFX_Decal_BulletHole_Metal_*_BaseColor.png");
            Decal("hole_wood", "T_VFX_Decal_BulletHole_Wood_*_BaseColor.png");
            Decal("hole_dirt", "T_VFX_Decal_BulletHole_Dirt_*_BaseColor.png");
            Decal("blood_splat", "T_VFX_Decal_Blood_*_BaseColor.png");
            Decal("scorch", "T_VFX_Decal_Scorch_*_BaseColor.png");
            log.Add("decals " + art.textures.Count);

            art.sparksSheet = Tex($"{ArtDir}/Flipbooks/T_VFX_Sparks_Flipbook8x8.png");
            art.dustSheet = Tex($"{ArtDir}/Flipbooks/T_VFX_DustPuff_Flipbook8x8.png");
            art.bloodSheet = Tex($"{ArtDir}/Flipbooks/T_VFX_BloodSpray_Flipbook8x8.png");
            art.sheetTiles = 8;

            // muzzle flashes: four variations per class and card -> one 2x2 atlas
            art.flashAtlases.Clear();
            foreach (var cls in FlashFiles)
            foreach (var side in new[] { "Front", "Side" })
            {
                var files = Enumerable.Range(1, 4).Select(v => $"{ArtDir}/MuzzleFlash/T_VFX_MuzzleFlash_{cls}_{side}_0{v}.png").Where(File.Exists).ToList();
                if (files.Count == 0) continue;
                string outPath = $"{OutDir}/T_FxFlash_{side}_{cls}.png";
                PackAtlas(files, outPath);
                art.flashAtlases.Add(new FxArt.Named { name = $"flash_{side.ToLowerInvariant()}_{cls.ToLowerInvariant()}", texture = AssetDatabase.LoadAssetAtPath<Texture2D>(outPath) });
            }
            log.Add("flash atlases " + art.flashAtlases.Count);

            art.muzzleFlash = WhiteCopy($"{ArtDir}/MuzzleFlash/SM_VFX_MuzzleFlash.fbx", "FxMuzzleFlash");
            art.teleportRing = WhiteCopy($"{ArtDir}/Teleport/SM_VFX_TeleportRing.fbx", "FxTeleportRing");
            art.teleportRingTex = Tex($"{ArtDir}/Teleport/T_VFX_TeleportRing_Emissive.png");
            art.lootBeam = WhiteCopy($"{ArtDir}/Loot/SM_VFX_LootBeam.fbx", "FxLootBeam");
            art.lootBeamTex = Tex($"{ArtDir}/Loot/T_VFX_LootBeam.png");

            art.casingSmall = FbxMesh($"{ArtDir}/Casings/SM_VFX_Casing_9mm.fbx");
            art.casingRifle = FbxMesh($"{ArtDir}/Casings/SM_VFX_Casing_556.fbx");
            art.casingShell = FbxMesh($"{ArtDir}/Casings/SM_VFX_Casing_12Gauge.fbx");
            art.casingBig = FbxMesh($"{ArtDir}/Casings/SM_VFX_Casing_Sniper.fbx");
            art.casingBaseColor = Tex($"{ArtDir}/Casings/T_VFX_Casing_BaseColor.png");

            foreach (var (n, m) in new[] { ("flash", art.muzzleFlash), ("ring", art.teleportRing), ("beam", art.lootBeam), ("9mm", art.casingSmall), ("556", art.casingRifle), ("12ga", art.casingShell), ("sniper", art.casingBig) })
                log.Add(m ? $"{n} {m.bounds.size.x:0.###}x{m.bounds.size.y:0.###}x{m.bounds.size.z:0.###} sub{m.subMeshCount}" : n + " MISSING");

            EditorUtility.SetDirty(art);
            AssetDatabase.SaveAssets();
            string summary = "[Fx] FxArt: " + string.Join(", ", log);
            Debug.Log(summary);
            return summary;
        }

        static IEnumerable<string> Find(string dir, string pattern) =>
            Directory.Exists(dir) ? Directory.GetFiles(dir, pattern).Select(p => p.Replace('\\', '/')).OrderBy(p => p) : Enumerable.Empty<string>();

        static Texture2D Tex(string path) => AssetDatabase.LoadAssetAtPath<Texture2D>(path);

        static Mesh FbxMesh(string path) => AssetDatabase.LoadAllAssetsAtPath(path).OfType<Mesh>().FirstOrDefault();

        static Mesh WhiteCopy(string fbx, string name)
        {
            var src = FbxMesh(fbx);
            if (!src) return null;
            string path = $"{OutDir}/{name}.asset";
            var copy = Object.Instantiate(src);
            copy.name = name;
            copy.colors = Enumerable.Repeat(Color.white, copy.vertexCount).ToArray();
            var existing = AssetDatabase.LoadAssetAtPath<Mesh>(path);
            if (existing) { EditorUtility.CopySerialized(copy, existing); Object.DestroyImmediate(copy); return existing; }
            AssetDatabase.CreateAsset(copy, path);
            return copy;
        }

        static void PackAtlas(List<string> files, string outPath)
        {
            const int tile = 512;
            var atlas = new Texture2D(tile * 2, tile * 2, TextureFormat.RGBA32, false);
            atlas.SetPixels32(new Color32[tile * tile * 4]);
            for (int v = 0; v < 4; v++)
            {
                var src = new Texture2D(2, 2, TextureFormat.RGBA32, false);
                src.LoadImage(File.ReadAllBytes(files[v % files.Count]));
                if (src.width != tile || src.height != tile)
                {   // keep the 2x2 layout whatever md's size
                    var rt = RenderTexture.GetTemporary(tile, tile, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB);
                    Graphics.Blit(src, rt);
                    var prev = RenderTexture.active; RenderTexture.active = rt;
                    src.Reinitialize(tile, tile); src.ReadPixels(new Rect(0, 0, tile, tile), 0, 0); src.Apply();
                    RenderTexture.active = prev; RenderTexture.ReleaseTemporary(rt);
                }
                atlas.SetPixels(v % 2 * tile, v / 2 * tile, tile, tile, src.GetPixels());
                Object.DestroyImmediate(src);
            }
            File.WriteAllBytes(outPath, atlas.EncodeToPNG());
            Object.DestroyImmediate(atlas);
            AssetDatabase.ImportAsset(outPath, ImportAssetOptions.ForceUpdate);
            if (AssetImporter.GetAtPath(outPath) is TextureImporter ti)
            {
                ti.textureType = TextureImporterType.Default;
                ti.sRGBTexture = true;
                ti.alphaIsTransparency = false;
                ti.wrapMode = TextureWrapMode.Clamp;
                ti.mipmapEnabled = true;
                ti.maxTextureSize = 1024;
                ti.SaveAndReimport();
            }
        }
    }
}
