using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Security.Cryptography;
using System.Text.RegularExpressions;
using BattleLife.Audio;
using BattleLife.Fx;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// <summary>Synthesised sounds: the committed WAVs are exactly what tools/audio/synth.py made (sha256 in
    /// the manifest; the Python side checks re-rendering is bit-identical), and every key the game plays exists.</summary>
    public class SynthAudioTests
    {
        static string AudioDir => Path.Combine(Application.dataPath, "_BattleLife", "Audio");

        static List<(string file, string sha)> ManifestFiles()
        {
            var json = File.ReadAllText(Path.Combine(AudioDir, "manifest.json"));
            var rx = new Regex("\"file\": \"([^\"]+)\",\\s*\"seconds\": [0-9.]+,\\s*\"sha256\": \"([0-9a-f]+)\"");
            return rx.Matches(json).Cast<Match>().Select(m => (m.Groups[1].Value, m.Groups[2].Value)).ToList();
        }

        [Test] public void Wavs_MatchManifestHashes_Deterministic()
        {
            var files = ManifestFiles();
            Assert.Greater(files.Count, 200);
            using var sha = SHA256.Create();
            foreach (var (file, hash) in files)
            {
                var bytes = File.ReadAllBytes(Path.Combine(AudioDir, file));
                var hex = string.Concat(sha.ComputeHash(bytes).Select(b => b.ToString("x2")));
                Assert.AreEqual(hash, hex, file + " differs from the synth output: re-run python tools/audio/synth.py");
            }
        }

        [Test] public void Wavs_Are48kMono16()
        {
            foreach (var (file, _) in ManifestFiles().Take(20))
            {
                var b = File.ReadAllBytes(Path.Combine(AudioDir, file));
                Assert.AreEqual(1, System.BitConverter.ToInt16(b, 22), file + " channels");
                Assert.AreEqual(48000, System.BitConverter.ToInt32(b, 24), file + " rate");
                Assert.AreEqual(16, System.BitConverter.ToInt16(b, 34), file + " bits");
            }
        }

        [Test] public void Bank_HasEveryKeyTheGameUses()
        {
            var bank = SoundBank.Load();
            if (!bank) Assert.Inconclusive("Build the sound bank first");
            var keys = new HashSet<string>(bank.entries.Select(e => e.key));
            foreach (var c in new[] { "pistol", "smg", "rifle", "shotgun", "sniper", "lmg", "energy" })
                foreach (var part in new[] { "fire", "tail", "dry", "magout", "magin", "bolt", "equip" })
                    Assert.Contains($"wpn_{c}_{part}", keys.ToList());
            foreach (SurfaceKind k in System.Enum.GetValues(typeof(SurfaceKind)))
            {
                Assert.IsTrue(keys.Contains(Surfaces.ImpactKey(k)), Surfaces.ImpactKey(k));
                Assert.IsTrue(keys.Contains(Surfaces.StepKey(k)), Surfaces.StepKey(k));
            }
            foreach (var z in new[] { "walker", "runner", "tank" })
                foreach (var part in new[] { "idle", "pain", "death" }) Assert.IsTrue(keys.Contains($"zmb_{z}_{part}"));
            foreach (var k in new[] { "ui_hover", "ui_click", "ui_purchase", "ui_error", "ui_levelup", "ui_wave_start", "ui_wave_clear",
                                      "ui_zone_warning", "ui_cashout", "ui_hitmarker", "ui_headshot", "ui_kill", "amb_wind_loop",
                                      "amb_rumble_loop", "amb_lamp_hum_loop", "mus_menu_loop", "mus_combat_loop", "ply_tp_whoosh",
                                      "ply_tp_charge", "ply_heartbeat_loop", "ply_slide_loop", "zmb_swipe", "zmb_step", "zmb_tank_step" })
                Assert.IsTrue(keys.Contains(k), k);
            Assert.IsTrue(bank.mixer, "mixer");
            Assert.IsTrue(bank.entries.All(e => e.clips.Length > 0 && e.clips.All(c => c)));
        }

        [Test] public void Specs_RouteFamiliesToBuses()
        {
            Assert.AreEqual(AudioBus.Music, SoundSpec.For("mus_menu_loop").bus);
            Assert.IsTrue(SoundSpec.For("mus_menu_loop").loop);
            Assert.AreEqual(AudioBus.UI, SoundSpec.For("ui_click").bus);
            Assert.IsFalse(SoundSpec.For("ui_click").spatial);
            Assert.AreEqual(AudioBus.Ambience, SoundSpec.For("amb_wind_loop").bus);
            Assert.IsTrue(SoundSpec.For("amb_lamp_hum_loop").spatial);
            var fire = SoundSpec.For("wpn_rifle_fire"); var tail = SoundSpec.For("wpn_rifle_tail");
            Assert.Greater(tail.maxDistance, fire.maxDistance, "the distant tail carries further than the close layer");
            Assert.Greater(SoundSpec.For("zmb_tank_idle").maxDistance, SoundSpec.For("zmb_walker_idle").maxDistance);
            Assert.AreEqual("zombievoice", SoundSpec.For("zmb_runner_idle").group);
        }

        [Test] public void Rolloff_FullInsideMin_SilentAtMax_Monotonic()
        {
            Assert.AreEqual(1f, AudioManager.RolloffGain(1f, 4f, 90f));
            Assert.AreEqual(0f, AudioManager.RolloffGain(90f, 4f, 90f), 1e-4f);
            float last = 2f;
            for (float d = 0; d <= 90f; d += 2f) { float g = AudioManager.RolloffGain(d, 4f, 90f); Assert.LessOrEqual(g, last + 1e-5f); last = g; }
            Assert.AreEqual(-80f, AudioManager.ToDecibels(0f));
            Assert.AreEqual(0f, AudioManager.ToDecibels(1f), 1e-4f);
        }
    }

    public class VoicePoolTests
    {
        [Test] public void GroupCap_StealsOldestInGroup()
        {
            var caps = new Dictionary<string, int> { { "zombievoice", 3 }, { "gunfire", 10 } };
            var pool = new VoicePool(8, caps);
            var used = new List<int>();
            for (int i = 0; i < 3; i++) used.Add(pool.Acquire("zombievoice", 2, i * 0.1f, 5f));
            Assert.AreEqual(3, pool.ActiveCount("zombievoice", 0.3f));
            int stolen = pool.Acquire("zombievoice", 2, 0.4f, 5f);
            Assert.AreEqual(used[0], stolen, "the oldest groan makes way");
            Assert.AreEqual(3, pool.ActiveCount("zombievoice", 0.4f), "never more than the cap");
        }

        [Test] public void GlobalCap_NeverExceeded_LowPriorityDropped()
        {
            var pool = new VoicePool(4, new Dictionary<string, int> { { "gunfire", 10 }, { "steps", 10 } });
            for (int i = 0; i < 4; i++) Assert.GreaterOrEqual(pool.Acquire("gunfire", 5, 0f, 5f), 0);
            Assert.AreEqual(-1, pool.Acquire("steps", 1, 0.1f, 1f), "a footstep can't steal a gunshot");
            Assert.GreaterOrEqual(pool.Acquire("gunfire", 5, 0.1f, 1f), 0, "equal priority steals the oldest");
            Assert.AreEqual(4, pool.ActiveCount(0.1f));
            for (int i = 0; i < 100; i++) pool.Acquire(i % 2 == 0 ? "gunfire" : "steps", i % 6, 0.2f + i * 0.01f, 3f);
            Assert.LessOrEqual(pool.ActiveCount(1f), 4);
        }

        [Test] public void Voices_ExpireAndRelease()
        {
            var pool = new VoicePool(2);
            int a = pool.Acquire("ui", 6, 0f, 0.5f);
            pool.Acquire("ui", 6, 0f, 0.5f);
            Assert.AreEqual(0, pool.ActiveCount(0.6f));
            int b = pool.Acquire("ui", 6, 1f, 10f);
            pool.Release(b);
            Assert.AreEqual(0, pool.ActiveCount(1.1f));
            Assert.GreaterOrEqual(a, 0);
        }

        [Test] public void Picker_NeverRepeatsBackToBack()
        {
            var p = new VariationPicker(7);
            int last = -1;
            var seen = new HashSet<int>();
            for (int i = 0; i < 200; i++) { int n = p.Next("k", 4); Assert.AreNotEqual(last, n); last = n; seen.Add(n); }
            Assert.AreEqual(4, seen.Count);
            Assert.AreEqual(0, p.Next("single", 1));
        }
    }

    public class FxRulesTests
    {
        [Test] public void RingSlots_CapsAndReusesOldest()
        {
            var r = new RingSlots(3);
            Assert.AreEqual(0, r.Take(0f, 10f)); Assert.AreEqual(1, r.Take(0f, 10f)); Assert.AreEqual(2, r.Take(0f, 10f));
            Assert.AreEqual(0, r.Take(1f, 10f), "full: the oldest is reused");
            Assert.AreEqual(3, r.Live(1f));
            Assert.AreEqual(0, r.Live(100f));
        }

        [Test] public void PoolCaps_AreSane()
        {
            Assert.LessOrEqual(Decals.HoleCap, 128);
            Assert.LessOrEqual(Decals.BloodCap, 64);
            Assert.LessOrEqual(Casings.Capacity, 64);
            Assert.LessOrEqual(Tracers.Capacity, 64);
            Assert.LessOrEqual(AudioManager.PoolSize, 64);
        }

        [Test] public void Surfaces_ClassifyByMaterialThenName()
        {
            Assert.AreEqual(SurfaceKind.Metal, Surfaces.Classify("Metal", "Floor"));
            Assert.AreEqual(SurfaceKind.Wood, Surfaces.Classify(null, "SM_Prop_Crate_Wood"));
            Assert.AreEqual(SurfaceKind.Metal, Surfaces.Classify(null, "SM_Prop_Crate_SciFi"));
            Assert.AreEqual(SurfaceKind.Metal, Surfaces.Classify(null, "SM_Prop_Barrel_Rusted"));
            Assert.AreEqual(SurfaceKind.Grass, Surfaces.Classify(null, "Grass_12"));
            Assert.AreEqual(SurfaceKind.Grass, Surfaces.Classify(null, "Bush"));
            Assert.AreEqual(SurfaceKind.Dirt, Surfaces.Classify(null, "SM_Prop_DebrisPile_Small"));
            Assert.AreEqual(SurfaceKind.Concrete, Surfaces.Classify(null, "Wall_N"));
            Assert.AreEqual(SurfaceKind.Concrete, Surfaces.Classify(null, "Floor"));
            Assert.AreEqual(SurfaceKind.Dirt, Surfaces.Classify(null, "Floor", "M_Ground_Dirt"));
            Assert.AreEqual("imp_dirt", Surfaces.ImpactKey(SurfaceKind.Grass));
            Assert.AreEqual("step_concrete", Surfaces.StepKey(SurfaceKind.Wood));
        }

        [Test] public void ReloadCues_FollowArmsFrames()
        {
            var cues = ReloadCues.For("rifle", 13, 46, 60);
            Assert.AreEqual("magout", cues[0].part);
            Assert.AreEqual(11f / 60f, cues[0].at, 1e-4f);
            Assert.AreEqual(46f / 60f, cues[1].at, 1e-4f);
            Assert.Greater(cues[2].at, cues[1].at);
            Assert.LessOrEqual(cues[2].at, 1f);
            var hit = new List<string>();
            ReloadCues.Crossed(cues, 0f, 0.5f, hit);
            CollectionAssert.AreEqual(new[] { "magout" }, hit);
            hit.Clear();
            ReloadCues.Crossed(cues, 0.5f, 1f, hit);
            CollectionAssert.AreEqual(new[] { "magin", "bolt" }, hit);
        }

        [Test] public void FootPlant_CrossingAndWrap()
        {
            var plants = Characters.CharacterAnimMath.FootPlantPhase;
            Assert.AreEqual(1, Characters.CharacterAnimMath.FootPlantCrossed(0.4f, 0.6f, plants));
            Assert.AreEqual(0, Characters.CharacterAnimMath.FootPlantCrossed(0.95f, 0.05f, plants), "wrapped past 1");
            Assert.AreEqual(-1, Characters.CharacterAnimMath.FootPlantCrossed(0.1f, 0.3f, plants));
        }

        [Test] public void MdArt_IsWired_WithVariationsAndClassAtlases()
        {
            var art = Resources.Load<FxArt>("Fx/FxArt");
            if (!art) Assert.Inconclusive("Run Battle Life/Fx/Build Fx Art");
            Assert.AreEqual(2, art.Variants("hole_concrete").Count);
            Assert.AreEqual(2, art.Variants("hole_metal").Count);
            Assert.AreEqual(4, art.Variants("blood_splat").Count);
            foreach (var g in FxArt.FlashGroups)
            {
                Assert.IsTrue(art.FlashAtlas("front", g), "front " + g);
                Assert.IsTrue(art.FlashAtlas("side", g), "side " + g);
            }
            Assert.IsTrue(art.sparksSheet && art.dustSheet && art.bloodSheet);
            Assert.AreEqual(2, art.muzzleFlash.subMeshCount, "front star + side cones");
            Assert.AreEqual(art.muzzleFlash.vertexCount, art.muzzleFlash.colors.Length, "white vertex colours for the Fx shader");
            Assert.Less(art.teleportRing.bounds.size.y, 0.05f, "ring lies flat");
            Assert.Greater(art.lootBeam.bounds.size.y, 2f, "beam stands up");
            Assert.Less(art.casingSmall.bounds.size.z, 0.03f, "casings are real size");
            Assert.Greater(art.casingBig.bounds.size.z, art.casingSmall.bounds.size.z);
        }

        [Test] public void FlashGroups_FollowMdsClasses()
        {
            Assert.AreEqual("rifle", FxArt.FlashGroup("smg"));
            Assert.AreEqual("rifle", FxArt.FlashGroup("rifle"));
            Assert.AreEqual("heavy", FxArt.FlashGroup("sniper"));
            Assert.AreEqual("heavy", FxArt.FlashGroup("lmg"));
            Assert.AreEqual("energy", FxArt.FlashGroup("energy"));
            Assert.AreEqual(0.6f, FxMath.FlashMeshScale("pistol"));
            Assert.AreEqual(1.4f, FxMath.FlashMeshScale("sniper"));
            Assert.LessOrEqual(MuzzleCards.Capacity, 16);
            Assert.AreEqual(-5f, AudioManager.BusHeadroomDb[0], "SFX headroom keeps a horde fight under full scale");
        }

        [Test] public void WeaponClass_And_Feedback()
        {
            Assert.AreEqual("shotgun", FxMath.WeaponClass("wpn_shotgun_breach"));
            Assert.AreEqual("energy", FxMath.WeaponClass("wpn_energy_arc"));
            Assert.AreEqual("rifle", FxMath.WeaponClass("wpn_ar_vanguard"));
            foreach (var w in Weapons.WeaponCatalog.All) Assert.IsNotNull(FxMath.WeaponClass(w.id));
            Assert.Greater(FxMath.FireShake("sniper"), FxMath.FireShake("smg"));
            Assert.AreEqual(0f, FxMath.LowHealthWeight(0.8f));
            Assert.AreEqual(1f, FxMath.LowHealthWeight(0f));
            Assert.IsNull(FxMath.CasingKind("energy"));
            Assert.AreEqual(0f, MusicMath.CombatTarget(0, false));
            Assert.AreEqual(1f, MusicMath.CombatTarget(10, false));
            Assert.GreaterOrEqual(MusicMath.CombatTarget(0, true), 0.4f);
        }
    }
}
