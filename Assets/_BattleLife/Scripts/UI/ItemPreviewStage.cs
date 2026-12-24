using System.Collections.Generic;
using BattleLife.Characters;
using BattleLife.Core;
using BattleLife.Lobby;
using BattleLife.Player;
using BattleLife.Weapons;
using UnityEngine;
using UnityEngine.Animations;
using UnityEngine.Playables;
using UnityEngine.Rendering;
using UnityEngine.Rendering.HighDefinition;
using LightLayer = UnityEngine.Rendering.HighDefinition.RenderingLayerMask;

namespace BattleLife.UI
{
    /// <summary>The Shop's 3D preview: one camera, three lights and a platform far below the map, rendering into
    /// a texture only while <see cref="Draw"/> keeps being called. Models come from <see cref="WeaponViews"/>,
    /// <see cref="LobbyAssets"/> and <see cref="TeleportRingFx"/> (what the match uses), and the framing from
    /// their bounds. Kept apart from the lobby by its own layer (objects, volume), its own light layer and distance.</summary>
    public sealed class ItemPreviewStage : MonoBehaviour
    {
        public const int Layer = 30;
        const uint LightMask = 1u << 6;                    // gp's view model uses bit 7
        const uint FloorMask = 1u << 5;                    // the platform takes the key light only, or the coloured rim floods it
        const float Fov = 28f;
        static readonly Vector3 Place = new(0f, -1500f, 0f);

        /// Look (tunable live). Same exposure as the lobby, which md's emissive values are set for.
        public static float ExposureEV = 7.6f, KeyLux = 4400f, FillLux = 1700f, RimLux = 6500f, SkyEV = 8.8f;
        public static Color Backdrop = new(0.012f, 0.028f, 0.045f);

        readonly Turntable _table = new();
        Camera _cam;
        Light _key, _fill, _rim;
        VolumeProfile _profile;
        Exposure _exposure;
        GradientSky _sky;
        Transform _turn, _platform, _edge;
        GameObject _model;
        PlayableGraph _idle;
        TeleportRingFx _ring;
        float _ringWait;
        PreviewSubject _subject;
        Vector3 _extents = Vector3.one, _centre;           // centre is relative to Place
        RenderTexture _rt;
        int _seenFrame, _wantW = 16, _wantH = 16, _control;
        float _shownAt;

        public Turntable Table => _table;
        public Camera Camera => _cam;
        public RenderTexture Texture => _rt;
        public GameObject Model => _model;
        public Vector3 Extents => _extents;

        public static ItemPreviewStage Create()
        {
            var s = new GameObject("ShopPreviewStage").AddComponent<ItemPreviewStage>();
            s.Build();
            return s;
        }

        public void Close() { ReleaseTexture(); CharacterRig.SafeDestroy(gameObject); }

        // ------------------------------------------------------------------ build

        void Build()
        {
            gameObject.layer = Layer;
            transform.position = Place;
            _turn = Child("Turntable");

            _cam = Child("PreviewCamera").gameObject.AddComponent<Camera>();
            _cam.enabled = false;
            _cam.fieldOfView = Fov;
            _cam.nearClipPlane = PreviewFraming.Near;
            _cam.farClipPlane = 60f;
            _cam.cullingMask = 1 << Layer;
            var hd = _cam.gameObject.AddComponent<HDAdditionalCameraData>();
            hd.volumeLayerMask = 1 << Layer;               // never the lobby's sky, fog or exposure
            hd.clearColorMode = HDAdditionalCameraData.ClearColorMode.Color;
            hd.backgroundColorHDR = Backdrop;
            hd.antialiasing = HDAdditionalCameraData.AntialiasingMode.SubpixelMorphologicalAntiAliasing;
            hd.customRenderingSettings = true;
            Frame(hd, FrameSettingsField.LightLayers, true);
            foreach (var off in new[] { FrameSettingsField.AtmosphericScattering, FrameSettingsField.Volumetrics, FrameSettingsField.ReprojectionForVolumetrics,
                         FrameSettingsField.MotionBlur, FrameSettingsField.DepthOfField, FrameSettingsField.Vignette, FrameSettingsField.FilmGrain,
                         FrameSettingsField.ChromaticAberration, FrameSettingsField.LensDistortion })
                Frame(hd, off, false);

            _key = Spot("Key", new Color(1f, 0.96f, 0.9f), true);
            OwnLight(_key, LightMask | FloorMask);
            _fill = Spot("Fill", new Color(0.65f, 0.82f, 1f), false);
            _rim = Spot("Rim", new Color(0.35f, 0.8f, 1f), false);

            var vol = Child("PreviewVolume").gameObject.AddComponent<Volume>();
            vol.isGlobal = true;
            vol.priority = 100;
            _profile = vol.sharedProfile = ScriptableObject.CreateInstance<VolumeProfile>();
            var env = _profile.Add<VisualEnvironment>();
            env.skyType.Override((int)SkyType.Gradient);
            env.skyAmbientMode.Override(SkyAmbientMode.Dynamic);
            _sky = _profile.Add<GradientSky>();            // not drawn (solid background): soft studio reflections for the metal
            _sky.top.Override(new Color(0.8f, 0.9f, 1f));
            _sky.middle.Override(new Color(0.16f, 0.2f, 0.25f));
            _sky.bottom.Override(new Color(0.02f, 0.03f, 0.04f));
            _exposure = _profile.Add<Exposure>();
            _exposure.mode.Override(ExposureMode.Fixed);
            _profile.Add<Fog>().enabled.Override(false);
            _profile.Add<Tonemapping>().mode.Override(TonemappingMode.ACES);
            _profile.Add<Bloom>().intensity.Override(0.12f);

            _platform = Flat("Platform", Annulus(0f, 1f), GrayboxMaterials.LitColor(new Color(0.02f, 0.025f, 0.03f)));
            _edge = Flat("PlatformEdge", Annulus(1f, 1.012f), GrayboxMaterials.Glow(UiStyle.Accent, 2f));
        }

        Transform Child(string n)
        {
            var t = new GameObject(n) { layer = Layer }.transform;
            t.SetParent(transform, false);
            return t;
        }

        static void Frame(HDAdditionalCameraData hd, FrameSettingsField f, bool on)
        {
            hd.renderingPathCustomFrameSettingsOverrideMask.mask[(uint)f] = true;
            hd.renderingPathCustomFrameSettings.SetEnabled(f, on);
        }

        Light Spot(string n, Color c, bool shadows)
        {
            var l = Child(n).gameObject.AddComponent<Light>();
            l.type = LightType.Spot;
            OwnLight(l);
            l.lightUnit = LightUnit.Candela;
            l.spotAngle = 50f;
            l.color = c;
            l.shadows = shadows ? LightShadows.Soft : LightShadows.None;
            return l;
        }

        /// Lights our objects only.
        static void OwnLight(Light l, uint mask = LightMask)
        {
            if (!l.TryGetComponent<HDAdditionalLightData>(out var hd)) hd = l.gameObject.AddComponent<HDAdditionalLightData>();
            hd.lightlayersMask = (LightLayer)mask;
            l.renderingLayerMask = (int)mask;
        }

        Transform Flat(string n, Mesh mesh, Material m)
        {
            var g = Child(n).gameObject;
            g.AddComponent<MeshFilter>().sharedMesh = mesh;
            g.AddComponent<MeshRenderer>().sharedMaterial = m;
            Adopt(g);
            g.GetComponent<Renderer>().renderingLayerMask = FloorMask;
            return g.transform;
        }

        static readonly Dictionary<(float, float), Mesh> _annuli = new();   // two small meshes, kept for the session

        /// A smooth flat ring facing up (inner 0 = a disc), radius 1 = the platform's edge.
        static Mesh Annulus(float inner, float outer)
        {
            if (_annuli.TryGetValue((inner, outer), out var m) && m) return m;
            const int seg = 128;
            var v = new Vector3[seg * 2];
            var nrm = new Vector3[seg * 2];
            var tri = new int[seg * 6];
            for (int i = 0; i < seg; i++)
            {
                float a = i * Mathf.PI * 2f / seg;
                var d = new Vector3(Mathf.Sin(a), 0, Mathf.Cos(a));
                v[i * 2] = d * inner; v[i * 2 + 1] = d * outer;
                nrm[i * 2] = nrm[i * 2 + 1] = Vector3.up;
                int n = (i + 1) % seg;
                int k = i * 6;
                tri[k] = i * 2; tri[k + 1] = i * 2 + 1; tri[k + 2] = n * 2 + 1;
                tri[k + 3] = i * 2; tri[k + 4] = n * 2 + 1; tri[k + 5] = n * 2;
            }
            m = new Mesh { name = "PreviewAnnulus", vertices = v, normals = nrm, triangles = tri, hideFlags = HideFlags.HideAndDontSave };
            m.RecalculateBounds();
            return _annuli[(inner, outer)] = m;
        }

        /// Moves an object into the preview's own world: layer, light layer, no physics, best detail.
        static void Adopt(GameObject root)
        {
            foreach (var t in root.GetComponentsInChildren<Transform>(true)) t.gameObject.layer = Layer;
            foreach (var c in root.GetComponentsInChildren<Collider>(true)) CharacterRig.SafeDestroy(c);
            foreach (var r in root.GetComponentsInChildren<Renderer>(true)) r.renderingLayerMask = LightMask;
            foreach (var l in root.GetComponentsInChildren<Light>(true)) OwnLight(l);
            foreach (var g in root.GetComponentsInChildren<LODGroup>(true)) g.ForceLOD(0);
        }

        // ------------------------------------------------------------------ subject

        /// Puts an item on the stage and resets the view. False when there is no model for it (draw its picture).
        public bool Show(PreviewSubject subject)
        {
            ClearModel();
            _subject = subject;
            _turn.localRotation = Quaternion.identity;
            _shownAt = Time.unscaledTime;
            float gap = 0f;
            switch (subject.Kind)
            {
                case PreviewKind.Weapon:
                    var views = WeaponViews.Load();
                    var gun = views ? views.ModelFor(subject.WeaponId) : null;
                    if (!gun) return false;
                    _model = Instantiate(gun, _turn);
                    if (DualPistol.IsDualView(subject.WeaponId))
                    {
                        // the pair: the left gun just behind and below the right one, both in the item's skin
                        var pair = Instantiate(gun, _model.transform);
                        pair.name = gun.name + "_L";
                        pair.transform.SetLocalPositionAndRotation(DualPistol.PreviewOffset, Quaternion.identity);
                    }
                    var set = WeaponSkinSet.Load();
                    if (set) set.Apply(_model, set.SkinFor(subject.WeaponId, subject.SkinItem), gun.name);
                    _table.Reset(-68f, 9f);                // muzzle to the right, like the shop pictures
                    gap = 0.3f;
                    break;
                case PreviewKind.Character:
                    var a = LobbyAssets.Load();
                    if (!a || !a.soldier) return false;
                    _model = Instantiate(a.soldier, _turn);
                    CharacterRig.ApplySoldierSkin(_model, a.SkinFor(subject.ItemId), lod0Only: true);
                    CharacterRig.SetLeftGlove(_model.transform, false);   // holds the rifle: open glove
                    PlayIdle(a);
                    _table.Reset(-20f, 6f);
                    break;
                case PreviewKind.Teleport:
                    SpawnRing();
                    _table.Reset(0f, 32f);
                    break;
                default: return false;
            }
            Bounds b;
            if (_model)
            {
                _model.transform.SetLocalPositionAndRotation(Vector3.zero, Quaternion.identity);
                Adopt(_model);
                b = MeasureBounds(_model);
            }
            else b = _ring.FullBounds;
            _extents = b.extents;
            float lift = PreviewFraming.Sweep(_extents) * gap;
            var offset = b.center - Place;
            if (_model) _model.transform.localPosition = new Vector3(-offset.x, lift - (offset.y - _extents.y), -offset.z);   // turns about its own centre, on the platform
            _centre = _model ? new Vector3(0f, lift + _extents.y, 0f) : new Vector3(0f, offset.y, 0f);
            SetUpSet();
            return true;
        }

        void PlayIdle(LobbyAssets a)
        {
            var anim = _model.GetComponentInChildren<Animator>();
            if (anim && a.soldierIdle)
            {
                anim.applyRootMotion = false;
                anim.cullingMode = AnimatorCullingMode.AlwaysAnimate;
                AnimationPlayableUtilities.PlayClip(anim, a.soldierIdle, out _idle);
                _idle.Evaluate(0f);                        // posed now, so the bounds are the idle's and not the T-pose's
            }
            var socket = CharacterRig.RifleSocket(_model.transform);
            if (!a.rifle || !socket) return;
            var rifle = Instantiate(a.rifle, socket, false);
            var set = WeaponSkinSet.Load();
            if (set) set.Apply(rifle, WeaponSkinLoadout.LocalSkinFor("wpn_ar_vanguard"), a.rifle.name);
        }

        void SpawnRing()
        {
            _ring = TeleportRingFx.Spawn(Place);
            _ring.transform.SetParent(transform, true);
            Adopt(_ring.gameObject);
            _ringWait = 0.05f;
        }

        void ClearModel()
        {
            if (_idle.IsValid()) _idle.Destroy();
            if (_model) { _model.SetActive(false); CharacterRig.SafeDestroy(_model); }
            if (_ring) { _ring.gameObject.SetActive(false); CharacterRig.SafeDestroy(_ring.gameObject); }
            _model = null; _ring = null;
        }

        /// World bounds of what is visible: real mesh bounds, and for skinned meshes the vertices in their current pose.
        public static Bounds MeasureBounds(GameObject root)
        {
            Bounds total = default;
            bool any = false;
            Mesh baked = null;
            foreach (var r in root.GetComponentsInChildren<Renderer>())
            {
                if (!r.enabled) continue;
                Bounds local;
                var m = r.transform.localToWorldMatrix;
                if (r is SkinnedMeshRenderer s && s.sharedMesh)
                {
                    if (!baked) baked = new Mesh();
                    s.BakeMesh(baked, true);
                    baked.RecalculateBounds();
                    local = baked.bounds;
                }
                else if (r.TryGetComponent<MeshFilter>(out var f) && f.sharedMesh) local = f.sharedMesh.bounds;
                else continue;
                for (int i = 0; i < 8; i++)
                {
                    var p = m.MultiplyPoint3x4(local.center + Vector3.Scale(local.extents, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1)));
                    if (any) total.Encapsulate(p); else { total = new Bounds(p, Vector3.zero); any = true; }
                }
            }
            if (baked) CharacterRig.SafeDestroy(baked);
            return any ? total : new Bounds(root.transform.position, Vector3.one);
        }

        /// Platform and lights sized to the model, so a pistol and a soldier are lit alike.
        void SetUpSet()
        {
            bool ring = _subject.Kind == PreviewKind.Teleport;
            float r = ring ? Mathf.Max(_extents.x, _extents.z) * 1.15f           // a ring is round already: no corner to sweep
                    : PreviewFraming.Sweep(_extents) * (_subject.Kind == PreviewKind.Weapon ? 0.85f : 1.1f);
            _platform.localScale = _edge.localScale = new Vector3(r, 1f, r);
            _edge.gameObject.SetActive(!ring);   // nothing else cyan next to the ring
            float dim = ring ? 0.03f : 1f;      // the ring glows on a dark floor
            Aim(_key, new Vector3(0.6f, 0.8f, 0.9f), KeyLux * dim);              // the camera looks along -Z: +X is screen left
            Aim(_fill, new Vector3(-0.9f, 0.25f, 0.7f), FillLux * dim);
            Aim(_rim, new Vector3(-0.6f, 0.7f, -1f), RimLux * dim);
        }

        void Aim(Light l, Vector3 dir, float lux)
        {
            float d = _extents.magnitude * 3.2f;
            l.transform.localPosition = _centre + dir.normalized * d;
            l.transform.rotation = Quaternion.LookRotation(-dir);
            l.range = d * 3f;
            l.intensity = lux * d * d;                     // candela for this many lux at the model
        }

        // ------------------------------------------------------------------ run

        void LateUpdate()
        {
            bool on = _subject.Kind != PreviewKind.Picture && Time.frameCount - _seenFrame <= 2;
            if (on) FitTexture();
            if (_cam.enabled != on) _cam.enabled = on;
            if (!on) return;

            if (_subject.Kind == PreviewKind.Teleport && !_ring && (_ringWait -= Time.deltaTime) <= 0f) SpawnRing();
            if (_control == 0 || GUIUtility.hotControl != _control) _table.Tick(Time.deltaTime);
            _exposure.fixedExposure.Override(ExposureEV);
            _sky.exposure.Override(SkyEV);
            _turn.localRotation = Quaternion.Euler(0, _table.Yaw, 0);
            float fit = PreviewFraming.Distance(_extents, Fov, _cam.aspect, _table.Pitch);
            float dist = PreviewFraming.Zoomed(fit, _table.Zoom, _extents);
            var focus = Place + _centre + Vector3.up * PreviewFraming.FocusLift(_extents, _table.Zoom);
            var back = Quaternion.Euler(-_table.Pitch, 0, 0) * Vector3.forward;
            var pos = focus + back * dist;
            _cam.transform.SetPositionAndRotation(pos, Quaternion.LookRotation(-back));
        }

        void FitTexture()
        {
            if (_rt && _rt.width == _wantW && _rt.height == _wantH) return;
            ReleaseTexture();
            _rt = new RenderTexture(_wantW, _wantH, 24, RenderTextureFormat.ARGB32) { name = "ShopPreview", hideFlags = HideFlags.HideAndDontSave };
            _rt.Create();
            _cam.targetTexture = _rt;
            _cam.aspect = (float)_wantW / _wantH;
            _shownAt = Time.unscaledTime;
        }

        void ReleaseTexture()
        {
            if (_cam) { _cam.enabled = false; _cam.targetTexture = null; }
            if (!_rt) return;
            _rt.Release();
            CharacterRig.SafeDestroy(_rt);
            _rt = null;
        }

        /// Draws the stage into an IMGUI rect; the camera renders only while this keeps being called.
        public void Draw(Rect r)
        {
            if (Event.current.type != EventType.Repaint) return;
            _seenFrame = Time.frameCount;
            _wantW = Mathf.Max(16, Mathf.RoundToInt(r.width * UiStyle.Scale));
            _wantH = Mathf.Max(16, Mathf.RoundToInt(r.height * UiStyle.Scale));
            UiStyle.Fill(r, Backdrop);
            if (!_rt) return;
            var old = GUI.color;
            GUI.color = new Color(1, 1, 1, Mathf.Clamp01((Time.unscaledTime - _shownAt - 0.05f) / 0.2f));   // hides the first frames while the lighting settles
            GUI.DrawTexture(r, _rt, ScaleMode.StretchToFill, true);
            GUI.color = old;
        }

        /// Drag and wheel over the view. Call after any buttons that sit on top of it, so they get their clicks first.
        public void HandleInput(Rect r)
        {
            var e = Event.current;
            _control = GUIUtility.GetControlID(FocusType.Passive);
            switch (e.GetTypeForControl(_control))
            {
                case EventType.MouseDown when e.button == 0 && GUI.enabled && r.Contains(e.mousePosition):
                    GUIUtility.hotControl = _control;
                    e.Use();
                    break;
                case EventType.MouseDrag when GUIUtility.hotControl == _control:
                    _table.Drag(e.delta);
                    e.Use();
                    break;
                case EventType.MouseUp when GUIUtility.hotControl == _control:
                    GUIUtility.hotControl = 0;
                    e.Use();
                    break;
                case EventType.ScrollWheel when GUI.enabled && r.Contains(e.mousePosition):
                    _table.Scroll(e.delta.y);
                    e.Use();
                    break;
            }
        }

        void OnDestroy()
        {
            ClearModel();
            ReleaseTexture();
            if (!_profile) return;
            foreach (var c in _profile.components) CharacterRig.SafeDestroy(c);
            CharacterRig.SafeDestroy(_profile);
        }
    }
}
