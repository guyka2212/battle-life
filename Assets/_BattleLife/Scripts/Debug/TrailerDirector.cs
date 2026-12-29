using System;
using System.Collections.Generic;
using System.Linq;
using System.Text;
using BattleLife.BattleRoyale;
using BattleLife.Characters;
using BattleLife.Core;
using BattleLife.Lobby;
using BattleLife.Zombies;
using UnityEngine;
using UnityEngine.Rendering.HighDefinition;
using UnityEngine.UIElements;
using BattleLife.UI;

namespace BattleLife.DebugTools
{
    /// <summary>Pure camera-move maths for the trailer shots (EditMode-tested).</summary>
    public static class TrailerMath
    {
        /// Smootherstep: zero velocity and acceleration at both ends, so every shot eases in and out.
        public static float Ease(float u)
        {
            u = Mathf.Clamp01(u);
            return u * u * u * (u * (u * 6f - 15f) + 10f);
        }

        /// Point on a horizontal circle round `center` at `degrees` (0 = +Z, clockwise seen from above).
        public static Vector3 Orbit(Vector3 center, float radius, float degrees, float height)
        {
            float r = degrees * Mathf.Deg2Rad;
            return new Vector3(center.x + Mathf.Sin(r) * radius, height, center.z + Mathf.Cos(r) * radius);
        }

        /// 0..1 progress of `t` through the window [from, to], eased.
        public static float Window(float t, float from, float to) => to <= from ? (t >= to ? 1f : 0f) : Ease((t - from) / (to - from));

        /// Start times of shots played back to back.
        public static float[] Starts(IReadOnlyList<float> durations)
        {
            var s = new float[durations.Count];
            for (int i = 1; i < s.Length; i++) s[i] = s[i - 1] + durations[i - 1];
            return s;
        }

        /// Index of the shot playing at time t (clamped to the last one).
        public static int ShotAt(IReadOnlyList<float> durations, float t)
        {
            float end = 0f;
            for (int i = 0; i < durations.Count; i++) { end += durations[i]; if (t < end) return i; }
            return durations.Count - 1;
        }
    }

    /// <summary>Runs the trailer camera in a running match: hides the HUD, the view model and the player,
    /// stops the fight (zombie waves / bots), then plays eased cinematic shots back to back on its own
    /// camera. Shots find their subjects in the generated level (outposts, watch tower, grass, cover lines,
    /// street lights, windows), so they work with any arena seed. Recording is the editor's job
    /// (Battle Life/Record Trailer); this only moves the camera and the actors.</summary>
    public class TrailerDirector : MonoBehaviour
    {
        public class Shot
        {
            public string name;
            public float duration;
            public Action begin, end;
            /// u = 0..1 raw progress through the shot; returns camera position and look target.
            public Func<float, (Vector3 pos, Vector3 look)> pose;
            public float fov = 50f;
            /// Sun height for the shot: golden hour by default, true dusk for the street-light shot.
            public float sunElevation = TrailerDirector.GoldenHour;
        }

        public const float GoldenHour = 10f, Dusk = 2.5f, Afternoon = 20f;

        public readonly List<Shot> Shots = new();
        public bool Done { get; private set; }
        public bool Started { get; private set; }
        public float Length => Shots.Sum(s => s.duration);
        public string Log => _log.ToString();

        Camera _cam;
        Transform _level;
        int _current = -1;
        float _t0;
        readonly StringBuilder _log = new();
        readonly List<GameObject> _actors = new();
        readonly System.Random _rng = new(4242);
        /// Direction the sunlight travels, flattened: shots look along it so subjects are front-lit at dusk.
        Vector3 _sun = Vector3.forward;
        /// Half size of the arena inside the perimeter walls.
        float _half = 60f;

        // ------------------------------------------------------------------ setup

        public static TrailerDirector Create()
        {
            var go = new GameObject("TrailerDirector");
            var d = go.AddComponent<TrailerDirector>();
            d.Prepare();
            return d;
        }

        void Prepare()
        {
            _level = GameObject.Find("Level")?.transform;
            var sun = RenderSettings.sun;
            if (sun) { var f = Flat(sun.transform.forward); if (f.sqrMagnitude > 1e-4f) _sun = f.normalized; }
            float wall = 0f;
            if (_level)
                foreach (Transform t in _level)
                    if (t.name.StartsWith("Wall_")) wall = Mathf.Max(wall, Mathf.Abs(t.position.x), Mathf.Abs(t.position.z));
            if (wall > 10f) _half = wall;
            CleanFrame();

            var camGo = new GameObject("TrailerCam");
            camGo.transform.SetParent(transform, false);
            _cam = camGo.AddComponent<Camera>();
            _cam.depth = 100;
            _cam.nearClipPlane = BattleLife.Player.PlayerCameraRig.NearClip;   // same view model as the player camera
            _cam.farClipPlane = 1500f;
            _cam.fieldOfView = 50f;
            var hd = camGo.AddComponent<HDAdditionalCameraData>();
            hd.antialiasing = HDAdditionalCameraData.AntialiasingMode.TemporalAntialiasing;
            hd.TAAQuality = HDAdditionalCameraData.TAAQualityLevel.High;
            camGo.tag = "MainCamera";
            _cam.enabled = true;

            if (FindAnyObjectByType<ZombiesMode>()) BuildZombiesShots();
            else BuildBattleShots();
            if (Shots.Count > 0) SetSun(Shots[0].sunElevation);   // exposure settles during the lead-in
        }

        /// No HUD, menus, debug overlay, view model or player body; no fighting during the shots.
        void CleanFrame()
        {
            foreach (var doc in FindObjectsByType<UIDocument>(FindObjectsInactive.Exclude)) doc.enabled = false;
            foreach (var dbg in FindObjectsByType<DebugTools>(FindObjectsInactive.Exclude)) dbg.enabled = false;
            foreach (var hud in FindObjectsByType<GameHud>(FindObjectsInactive.Exclude)) hud.enabled = false;   // IMGUI
            foreach (var upd in FindObjectsByType<UpdateChecker>(FindObjectsInactive.Exclude)) upd.enabled = false;
            foreach (var cam in FindObjectsByType<Camera>(FindObjectsInactive.Exclude))
            {
                cam.enabled = false;
                if (cam.CompareTag("MainCamera")) cam.tag = "Untagged";   // the recorder captures the MainCamera
            }

            var player = GameObject.FindWithTag("Player");
            if (player)
            {
                if (player.TryGetComponent<Health>(out var hp)) hp.Invulnerable = () => true;
                foreach (var r in player.GetComponentsInChildren<Renderer>(true)) r.enabled = false;
            }
            foreach (var m in FindObjectsByType<ZombiesMode>(FindObjectsInactive.Exclude)) { m.StopAllCoroutines(); m.enabled = false; }
            foreach (var m in FindObjectsByType<BattleMode>(FindObjectsInactive.Exclude)) { m.StopAllCoroutines(); m.enabled = false; }
            foreach (var lr in FindObjectsByType<LineRenderer>(FindObjectsInactive.Exclude))
                if (lr.name == "ZoneRing") lr.enabled = false;   // the storm rings read as lines across the sky
            ClearFighters();

            // Cuts change the sun: let auto exposure settle within a few frames.
            var vol = GameObject.Find("EnvironmentVolume")?.GetComponent<UnityEngine.Rendering.Volume>();
            if (vol && vol.profile.TryGet<Exposure>(out var exp))
            {
                exp.adaptationSpeedDarkToLight.Override(12f);
                exp.adaptationSpeedLightToDark.Override(12f);
            }
        }

        /// Match zombies and bots (ours are visual-only copies without ZombieAI).
        static void ClearFighters()
        {
            foreach (var z in FindObjectsByType<ZombieAI>(FindObjectsInactive.Exclude)) Destroy(z.gameObject);
            foreach (var b in FindObjectsByType<BotSoldier>(FindObjectsInactive.Exclude)) b.gameObject.SetActive(false);
        }

        void SetSun(float elevation)
        {
            var sun = RenderSettings.sun;
            if (sun) sun.transform.rotation = Quaternion.Euler(elevation, sun.transform.eulerAngles.y, 0f);
        }

        public void Play()
        {
            Started = true;
            _t0 = Time.time;
            _log.AppendLine($"scene={UnityEngine.SceneManagement.SceneManager.GetActiveScene().name} shots={Shots.Count} length={Length:F1}s");
            float at = 0f;
            foreach (var s in Shots) { _log.AppendLine($"{at,6:F2}s  {s.duration:F1}s  {s.name}"); at += s.duration; }
        }

        void LateUpdate()
        {
            if (!Started || Done || Shots.Count == 0) return;
            ClearFighters();
            float t = Time.time - _t0;
            if (t >= Length)
            {
                Shots[_current].end?.Invoke();
                ClearActors();
                Done = true;
                return;
            }
            int i = TrailerMath.ShotAt(Shots.Select(s => s.duration).ToList(), t);
            if (i != _current)
            {
                if (_current >= 0) Shots[_current].end?.Invoke();
                ClearActors();
                _current = i;
                SetSun(Shots[i].sunElevation);
                Shots[i].begin?.Invoke();
                _cam.fieldOfView = Shots[i].fov;
            }
            float start = TrailerMath.Starts(Shots.Select(s => s.duration).ToList())[i];
            var (pos, look) = Shots[i].pose((t - start) / Shots[i].duration);
            _cam.transform.SetPositionAndRotation(pos, Quaternion.LookRotation(look - pos, Vector3.up));
        }

        // ------------------------------------------------------------------ shot lists

        void BuildZombiesShots()
        {
            var two = Find("SM_Env_Outpost_TwoStory", Vector3.zero);
            var wide = Find("SM_Env_Outpost_Wide", Vector3.zero);
            AddAerial(Vector3.zero, 70f, 5f);
            if (two) AddDolly("dolly to the two-story outpost", two, 5f);
            AddGrassGlide(Vector3.zero, 5f);
            AddStreetLight(Vector3.zero, 5f);
            AddCoverPass(Vector3.zero, 5f);
            if (wide) AddWindow("through a window into the wide outpost", wide, 5f);
            AddZombieWalk(Vector3.zero, 6f);
            AddSquad(Vector3.zero, 6f);
        }

        void BuildBattleShots()
        {
            var towers = FindAll("SM_Env_WatchTower");
            var tower = towers.OrderBy(t => t.position.sqrMagnitude).FirstOrDefault();
            var hub = tower ? tower.position : Vector3.zero;
            var two = Find("SM_Env_Outpost_TwoStory", hub);
            AddAerial(hub, 110f, 5f);
            if (tower) AddTowerOrbit(tower, 6f);
            if (two) AddDolly("dolly to a two-story outpost", two, 5f);
            AddGrassGlide(hub, 5f);
            AddCoverPass(hub, 5f);
            AddStreetLight(hub, 5f);
            var wide = Find("SM_Env_Outpost_Wide", hub);
            if (wide) AddWindow("through a window into a wide outpost", wide, 5f);
            AddSquad(hub, 6f);
        }

        // ------------------------------------------------------------------ shots

        void AddAerial(Vector3 center, float radius, float dur)
        {
            float a0 = Mathf.Atan2(-_sun.x, -_sun.z) * Mathf.Rad2Deg - 12f;   // camera on the sun side, looking with the light
            Shots.Add(new Shot
            {
                name = "aerial establishing", duration = dur, fov = 55f,
                pose = u =>
                {
                    float e = TrailerMath.Ease(u);
                    var p = TrailerMath.Orbit(center, Mathf.Lerp(radius * 1.15f, radius * 0.9f, e), a0 + 25f * e, Mathf.Lerp(radius * 0.55f, radius * 0.42f, e));
                    return (p, center + Vector3.up * 2f);
                }
            });
        }

        void AddDolly(string name, Transform building, float dur)
        {
            var b = BoundsOf(building);
            var c = new Vector3(b.center.x, 0f, b.center.z);
            float reach = Mathf.Max(b.extents.x, b.extents.z);
            var dir = ClearSide(c, reach, reach + 22f, 1.8f, -_sun);
            Shots.Add(new Shot
            {
                name = name, duration = dur, fov = 45f,
                pose = u =>
                {
                    float e = TrailerMath.Ease(u);
                    var p = c + dir * Mathf.Lerp(reach + 20f, reach + 9f, e) + Vector3.up * Mathf.Lerp(1.6f, 2.6f, e);
                    return (p, c + Vector3.up * Mathf.Lerp(3.2f, 3.8f, e));
                }
            });
        }

        void AddTowerOrbit(Transform tower, float dur)
        {
            var c = tower.position;
            var eye = c + Vector3.up * (6f + 1.65f);
            const float sweep = 160f;
            // The orbit ends on the sun side (tower front-lit), then rises onto the deck and looks out with the light.
            float aEnd = Mathf.Atan2(-_sun.x, -_sun.z) * Mathf.Rad2Deg;
            float bestR = 15f, bestHits = float.MaxValue, a0 = aEnd - sweep;
            foreach (var r in new[] { 15f, 12f, 18f, 10f, 21f })
                foreach (var dirSign in new[] { 1f, -1f })
                {
                    float start = aEnd - sweep * dirSign, hits = 0;
                    for (int k = 0; k <= 24; k++)
                    {
                        float f = k / 24f;
                        var p = TrailerMath.Orbit(c, Mathf.Lerp(r, r * 0.65f, f), Mathf.Lerp(start, aEnd, f), Mathf.Lerp(3f, 9f, f));
                        if (Physics.CheckSphere(p, 1.2f, ~0, QueryTriggerInteraction.Ignore)) hits++;
                    }
                    if (hits < bestHits) { bestHits = hits; bestR = r; a0 = start; }
                }
            float r0 = bestR;
            Shots.Add(new Shot
            {
                name = "orbit the watch tower, end on its platform", duration = dur, fov = 50f,
                pose = u =>
                {
                    float orbit = TrailerMath.Ease(Mathf.Clamp01(u / 0.78f));
                    var p = TrailerMath.Orbit(c, Mathf.Lerp(r0, r0 * 0.65f, orbit), Mathf.Lerp(a0, aEnd, orbit), Mathf.Lerp(3f, 9f, orbit));
                    var look = c + Vector3.up * Mathf.Lerp(4f, 6.5f, orbit);
                    float land = TrailerMath.Window(u, 0.6f, 1f);
                    p = Vector3.Lerp(p, eye, land);
                    look = Vector3.Lerp(look, eye + _sun * 30f - Vector3.up * 2.5f, land);
                    return (p, look);
                }
            });
            _log.AppendLine($"tower orbit: radius {r0} blocked samples {bestHits}");
        }

        void AddGrassGlide(Vector3 near, float dur)
        {
            var grass = FindAll("SM_Fol_Grass").Where(g => Inner(g.position, 12f) && (g.position - near).sqrMagnitude < 90f * 90f).ToList();
            if (grass.Count == 0) grass = FindAll("SM_Fol_Grass").Where(g => Inner(g.position, 5f)).ToList();
            if (grass.Count == 0) return;
            // The densest patch that has a rock or bush near it.
            var sample = grass.OrderBy(_ => _rng.Next()).Take(150).ToList();
            var rocks = FindAll("SM_Fol_Rock").Concat(FindAll("SM_Fol_Bush")).Select(r => r.position).ToList();
            Vector3 best = sample[0].position; float bestScore = -1f;
            foreach (var g in sample)
            {
                int n = grass.Count(o => (o.position - g.position).sqrMagnitude < 36f);
                bool rock = rocks.Any(r => (r - g.position).sqrMagnitude < 100f);
                float score = n + (rock ? 8f : 0f);
                if (score > bestScore) { bestScore = score; best = g.position; }
            }
            const float len = 11f, h = 0.45f;
            var dir = ClearLane(best, len, 0.35f, h, _sun);
            var a = best - dir * len * 0.55f + Vector3.up * h;
            var bEnd = best + dir * len * 0.45f + Vector3.up * h;
            Shots.Add(new Shot
            {
                name = "low glide through grass and rocks", duration = dur, fov = 55f,
                pose = u =>
                {
                    float e = Mathf.Lerp(u, TrailerMath.Ease(u), 0.5f);
                    var p = Vector3.Lerp(a, bEnd, e);
                    return (p, p + dir * 6f + Vector3.up * 0.25f);
                }
            });
        }

        void AddStreetLight(Vector3 near, float dur)
        {
            var lamp = FindAll("SM_Prop_StreetLight").Where(l => !l.name.Contains("Broken") && Inner(l.position, 10f))
                .OrderBy(l => (l.position - near).sqrMagnitude).FirstOrDefault();
            if (!lamp) return;
            var light = lamp.GetComponentInChildren<Light>();
            var head = light ? light.transform.position : lamp.position + Vector3.up * 6f;
            var pool = new Vector3(head.x, 0f, head.z);
            var side = ClearSide(pool, 1.5f, 9f, 1.4f, -_sun);
            Shots.Add(new Shot
            {
                name = "street light at dusk", duration = dur, fov = 48f, sunElevation = Dusk,
                pose = u =>
                {
                    float e = TrailerMath.Ease(u);
                    var dir = Quaternion.Euler(0, Mathf.Lerp(-18f, 18f, e), 0) * side;
                    var p = pool + dir * Mathf.Lerp(8.5f, 7f, e) + Vector3.up * Mathf.Lerp(0.8f, 1.6f, e);
                    return (p, Vector3.Lerp(pool + Vector3.up * 1.2f, head - Vector3.up * 0.8f, 0.45f + 0.15f * e));
                }
            });
        }

        void AddCoverPass(Vector3 near, float dur)
        {
            var cover = FindAll("SM_Env_Sandbags_2m").Concat(FindAll("SM_Env_JerseyBarrier"))
                .Where(c => Inner(c.position, 14f) && (c.position - near).sqrMagnitude < 120f * 120f).ToList();
            if (cover.Count == 0) return;
            // The longest line: the piece with the most pieces within 7 m, then its farthest neighbour gives the line.
            var mid = cover.OrderByDescending(c => cover.Count(o => (o.position - c.position).sqrMagnitude < 49f)).First();
            var line = cover.Where(o => (o.position - mid.position).sqrMagnitude < 49f).Select(o => o.position).ToList();
            var far = line.OrderByDescending(p => (p - mid.position).sqrMagnitude).First();
            var along = Flat(far - mid.position);
            if (along.sqrMagnitude < 0.01f) along = mid.forward;
            along.Normalize();
            var centre = line.Aggregate(Vector3.zero, (s, p) => s + p) / line.Count;
            var normal = Vector3.Cross(Vector3.up, along);
            if (Vector3.Dot(-normal, _sun) < 0f) normal = -normal;   // look at the lit face
            if (!PathClear(centre + normal * 2.6f - along * 7f + Vector3.up, along, 12f, 0.3f)) normal = -normal;
            if (Vector3.Dot(along, _sun) < 0f) along = -along;
            var start = centre + normal * 2.6f - along * 7f + Vector3.up * 1.0f;
            var end = centre + normal * 2.2f + along * 5f + Vector3.up * 1.3f;
            Shots.Add(new Shot
            {
                name = "pass along a cover line", duration = dur, fov = 50f,
                pose = u =>
                {
                    float e = TrailerMath.Ease(u);
                    var p = Vector3.Lerp(start, end, e);
                    return (p, p - normal * 2.4f + along * 4f - Vector3.up * 0.5f);
                }
            });
        }

        void AddWindow(string name, Transform building, float dur)
        {
            var b = BoundsOf(building);
            var c = b.center;
            float best = -1f; Vector3 bestDir = Vector3.forward; float bestH = 1.5f; float edge = b.extents.magnitude;
            for (int deg = 0; deg < 360; deg += 3)
            {
                var dir = Quaternion.Euler(0, deg, 0) * Vector3.forward;
                foreach (var h in new[] { 1.3f, 1.5f, 1.7f })
                {
                    var origin = new Vector3(c.x, h, c.z) + dir * (edge + 8f);
                    var side = Vector3.Cross(Vector3.up, dir);
                    var ray = new Ray(new Vector3(c.x, h, c.z) + dir * (edge + 8f), -dir);
                    if (!b.IntersectRay(ray, out float wallAt)) continue;
                    float through = float.MaxValue;
                    foreach (var off in new[] { -0.3f, 0f, 0.3f })
                    {
                        var o = origin + side * off;
                        float d = Physics.Raycast(o, -dir, out var hit, 60f, ~0, QueryTriggerInteraction.Ignore) ? hit.distance : 60f;
                        through = Mathf.Min(through, d - wallAt);   // how far past the outer wall the ray gets
                    }
                    // Ray reaches the wall line unobstructed (> -0.2) and carries on inside.
                    if (through > best) { best = through; bestDir = dir; bestH = h; }
                }
            }
            var wallRay = new Ray(new Vector3(c.x, bestH, c.z) + bestDir * (edge + 8f), -bestDir);
            b.IntersectRay(wallRay, out float at);
            var window = wallRay.GetPoint(at);
            Shots.Add(new Shot
            {
                name = name, duration = dur, fov = 55f,
                pose = u =>
                {
                    float e = TrailerMath.Ease(u);
                    var p = window + bestDir * Mathf.Lerp(5f, -1.2f, e);
                    return (p, p - bestDir * 6f - Vector3.up * 0.15f);
                }
            });
            _log.AppendLine($"window shot: inside reach {best:F1} m at h {bestH}");
        }

        void AddZombieWalk(Vector3 near, float dur)
        {
            const float len = 12f;
            var (from, dir) = FindLane(near, len, 2.2f);
            var cam = from + dir * len;
            // No Runner: md's remade Runner is a full sprint (5.2 m/s at rate 1), this shot walks them slowly.
            var types = new[] { ZombieType.Walker, ZombieType.Walker, ZombieType.Walker, ZombieType.Walker, ZombieType.Tank, ZombieType.Walker, ZombieType.Walker };
            var offsets = new[] { new Vector2(0, 0), new Vector2(-1.6f, -1.8f), new Vector2(1.5f, -1.2f), new Vector2(-0.6f, -3.6f), new Vector2(2.4f, -4.4f), new Vector2(-2.6f, -5f), new Vector2(0.8f, -6.2f) };
            Shots.Add(new Shot
            {
                name = "zombies shambling toward camera between buildings", duration = dur, fov = 45f, sunElevation = Afternoon,
                begin = () =>
                {
                    var side = Vector3.Cross(Vector3.up, dir);
                    for (int i = 0; i < types.Length; i++)
                    {
                        var root = new GameObject("TrailerZombie");
                        root.transform.position = from + side * offsets[i].x + dir * (offsets[i].y + 2f);
                        root.transform.rotation = Quaternion.LookRotation(dir);
                        ZombieAI.Build(root, types[i], 1f, false);
                        float speed = types[i] == ZombieType.Runner ? 1.5f : types[i] == ZombieType.Tank ? 0.9f : 1.05f + 0.1f * (i % 3);
                        Walk(root, dir * speed);
                    }
                },
                pose = u =>
                {
                    float e = TrailerMath.Ease(u);
                    var p = cam + dir * Mathf.Lerp(0f, 1.5f, e) + Vector3.up * 0.9f;
                    return (p, p - dir * 10f + Vector3.up * 0.35f);
                }
            });
        }

        void AddSquad(Vector3 near, float dur)
        {
            var a = LobbyAssets.Load();
            if (a == null || !a.soldier) return;
            const float len = 16f;
            var (from, dir) = FindLane(near + new Vector3(10f, 0, -8f), len, 2.4f);
            var cam = from + dir * len;
            var skins = a.skins.Select(s => s.itemId).Distinct().Take(5).ToList();
            var offsets = new[] { new Vector2(0, 0), new Vector2(-1.8f, -1.6f), new Vector2(1.8f, -1.6f), new Vector2(-3.4f, -3.2f), new Vector2(3.4f, -3.2f) };
            Shots.Add(new Shot
            {
                name = "squad in different skins walking toward camera", duration = dur, fov = 42f, sunElevation = Afternoon,
                begin = () =>
                {
                    var side = Vector3.Cross(Vector3.up, dir);
                    for (int i = 0; i < Mathf.Min(skins.Count, offsets.Length); i++)
                    {
                        var root = new GameObject("TrailerSoldier");
                        root.transform.position = from + side * offsets[i].x + dir * (offsets[i].y + 3f);
                        root.transform.rotation = Quaternion.LookRotation(dir);
                        CharacterAnimator.AttachSoldier(root, skins[i], false);
                        Walk(root, dir * 1.55f);
                    }
                },
                pose = u =>
                {
                    float e = TrailerMath.Ease(u);
                    var p = cam + dir * Mathf.Lerp(0f, 2.5f, e) + Vector3.up * Mathf.Lerp(1.1f, 1.35f, e);
                    return (p, p - dir * 10f + Vector3.up * 0.15f);
                }
            });
        }

        // ------------------------------------------------------------------ actors

        void Walk(GameObject root, Vector3 velocity)
        {
            var mover = root.AddComponent<TrailerWalker>();
            mover.velocity = velocity;
            if (root.TryGetComponent<CharacterAnimator>(out var ca)) ca.VelocitySource = () => velocity;
            _actors.Add(root);
        }

        void ClearActors()
        {
            foreach (var a in _actors) if (a) Destroy(a);
            _actors.Clear();
        }

        // ------------------------------------------------------------------ finding things

        List<Transform> FindAll(string prefix)
        {
            var root = _level ? _level : null;
            var all = root ? root.GetComponentsInChildren<Transform>() : FindObjectsByType<Transform>(FindObjectsInactive.Exclude);
            return all.Where(t => t.name.StartsWith(prefix) && t.name.EndsWith("(Clone)")).ToList();
        }

        Transform Find(string prefix, Vector3 near) => FindAll(prefix).OrderBy(t => (t.position - near).sqrMagnitude).FirstOrDefault();

        static Bounds BoundsOf(Transform t)
        {
            var rs = t.GetComponentsInChildren<Renderer>();
            if (rs.Length == 0) return new Bounds(t.position, Vector3.one);
            var b = rs[0].bounds;
            foreach (var r in rs) b.Encapsulate(r.bounds);
            return b;
        }

        static Vector3 Flat(Vector3 v) => new(v.x, 0f, v.z);

        static bool PathClear(Vector3 from, Vector3 dir, float len, float radius) =>
            !Physics.SphereCast(from, radius, dir, out _, len, ~0, QueryTriggerInteraction.Ignore);

        /// Horizontal direction from `center` along which a camera at `far` can see in to `near` unobstructed.
        /// `prefer` biases the choice (e.g. towards the sun side, so the camera looks with the light).
        Vector3 ClearSide(Vector3 center, float near, float far, float height, Vector3 prefer)
        {
            Vector3 best = Vector3.back; float bestScore = float.MinValue;
            for (int deg = 0; deg < 360; deg += 15)
            {
                var dir = Quaternion.Euler(0, deg, 0) * Vector3.forward;
                var o = new Vector3(center.x, height, center.z) + dir * far;
                if (!Inner(o, 2f)) continue;
                float clear = Physics.SphereCast(o, 0.6f, -dir, out var hit, far - near, ~0, QueryTriggerInteraction.Ignore) ? hit.distance : far - near;
                float score = clear / (far - near) * 10f + Vector3.Dot(dir, prefer) * 4f;
                if (score > bestScore) { bestScore = score; best = dir; }
            }
            return best;
        }

        /// The horizontal direction through `center` with the longest clear path either side.
        static Vector3 ClearLane(Vector3 center, float len, float radius, float height, Vector3 prefer)
        {
            Vector3 best = Vector3.forward; float bestScore = float.MinValue;
            for (int deg = 0; deg < 360; deg += 20)
            {
                var dir = Quaternion.Euler(0, deg, 0) * Vector3.forward;
                var o = center - dir * len * 0.6f + Vector3.up * height;
                float clear = Physics.SphereCast(o, radius, dir, out var hit, len * 1.2f, ~0, QueryTriggerInteraction.Ignore) ? hit.distance : len * 1.2f;
                float score = clear / (len * 1.2f) * 10f + Vector3.Dot(dir, prefer) * 4f;
                if (score > bestScore) { bestScore = score; best = dir; }
            }
            return best;
        }

        /// Inside the perimeter walls with `margin` metres to spare.
        bool Inner(Vector3 p, float margin) => Mathf.Abs(p.x) < _half - margin && Mathf.Abs(p.z) < _half - margin;

        /// A flat, open lane of `len` metres near `near` (actors walk from `from` along `dir`),
        /// framed by buildings where possible.
        (Vector3 from, Vector3 dir) FindLane(Vector3 near, float len, float halfWidth)
        {
            (Vector3, Vector3) best = (near, Vector3.forward); float bestScore = float.MinValue;
            // Bushes and grass have no colliders: keep them out of the lane by position.
            var foliage = FindAll("SM_Fol_").Where(f => !f.name.Contains("Rock")).Select(f => f.position).ToList();
            for (int i = 0; i < 220; i++)
            {
                var start = near + new Vector3((float)_rng.NextDouble() * 70f - 35f, 0f, (float)_rng.NextDouble() * 70f - 35f);
                // Actors walk against the light so the camera, looking back at them, has the sun behind it.
                var dir = Quaternion.Euler(0, (float)_rng.NextDouble() * 100f - 50f, 0) * -_sun;
                if (!Inner(start, 8f) || !Inner(start + dir * len, 8f)) continue;
                if (!Ground(start, out var g0) || !Ground(start + dir * (len + 2f), out var g1)) continue;
                start.y = g0;
                if (Mathf.Abs(g1 - g0) > 0.3f) continue;
                float clear = Physics.SphereCast(start + Vector3.up * 1.1f - dir * 7f, halfWidth, dir, out var hit, len + 10f, ~0, QueryTriggerInteraction.Ignore) ? hit.distance : len + 10f;
                if (clear < len + 9f) continue;
                // Prefer lanes with buildings either side (between buildings).
                var side = Vector3.Cross(Vector3.up, dir);
                float framed = 0f;
                foreach (var s in new[] { side, -side })
                    if (Physics.Raycast(start + dir * len * 0.5f + Vector3.up * 2f, s, out var w, 16f, ~0, QueryTriggerInteraction.Ignore) && w.collider.bounds.size.y > 3f) framed += 1f;
                // Actors in the sun at golden hour, not in a wall's shadow.
                int lit = 0;
                for (int k = 0; k <= 5; k++) if (Lit(start + dir * (len * k / 5f) + Vector3.up * 1.4f, Afternoon)) lit++;
                int bushes = 0;
                foreach (var f in foliage)
                {
                    var rel = f - start;
                    float along = Vector3.Dot(rel, dir), across = Mathf.Abs(Vector3.Dot(rel, Vector3.Cross(Vector3.up, dir)));
                    if (along > -1f && along < len + 5f && across < halfWidth + 1.2f) bushes++;
                }
                float score = lit * 12f + framed * 10f - Mathf.Min(bushes, 10) * 5f - (start - near).magnitude * 0.05f;
                if (score > bestScore) { bestScore = score; best = (start, dir); }
            }
            return best;
        }

        /// True when sunlight at the given sun elevation reaches `p` (shadow ray towards the sun).
        bool Lit(Vector3 p, float elevation)
        {
            var toSun = Quaternion.AngleAxis(elevation, Vector3.Cross(Vector3.up, _sun)) * -_sun;
            return !Physics.Raycast(p, toSun, 400f, ~0, QueryTriggerInteraction.Ignore);
        }

        static bool Ground(Vector3 at, out float y)
        {
            y = 0f;
            if (!Physics.Raycast(new Vector3(at.x, 30f, at.z), Vector3.down, out var hit, 40f, ~0, QueryTriggerInteraction.Ignore)) return false;
            y = hit.point.y;
            return y < 0.4f;   // on the ground, not on a roof or a prop
        }
    }

    /// Moves a trailer actor at a constant ground velocity (no AI, no physics).
    public class TrailerWalker : MonoBehaviour
    {
        public Vector3 velocity;
        void Update() => transform.position += velocity * Time.deltaTime;
    }
}
