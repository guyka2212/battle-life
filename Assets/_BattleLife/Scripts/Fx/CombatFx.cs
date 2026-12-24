using System.Collections.Generic;
using BattleLife.Audio;
using BattleLife.Characters;
using BattleLife.Core;
using BattleLife.Player;
using BattleLife.Weapons;
using BattleLife.Zombies;
using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>The hub that turns game events into sound and effects: gunfire (sound, muzzle flash, shell),
    /// impacts by surface (sparks, dust, debris, blood, bullet holes), hit markers, zombie deaths, teleports,
    /// footsteps, loot. Listens to WeaponFire / Health / CharacterAnimator / BlinkTeleport events, so local,
    /// host and network-replicated actions all go through the same place. Created automatically.</summary>
    [DefaultExecutionOrder(-400)]
    public class CombatFx : MonoBehaviour
    {
        public static CombatFx Instance { get; private set; }

        FxEmitter _sparks, _glow, _smoke, _debris, _blood, _bloodMist, _tpSparks, _flashFront, _flashSide;
        FxEmitter _sparkCard, _dustCard, _bloodCard;   // md's 8x8 flipbooks (null until delivered)
        GameObject _localPlayer;
        Health _lastHitTarget;
        float _lastHitTime;
        readonly Dictionary<GameObject, float> _lastFireSound = new();
        readonly List<string> _tmp = new();
        float _nextPlayerScan, _nextLootScan;

        [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
        static void Boot()
        {
            if (Instance) return;
            var go = new GameObject("CombatFx");
            DontDestroyOnLoad(go);
            Instance = go.AddComponent<CombatFx>();
        }

        void Awake()
        {
            Instance = this;
            Shader.SetGlobalVector("_BL_FxAmbient", new Vector4(0.55f, 0.55f, 0.58f, 1f));
            var orange = new Color(1f, 0.6f, 0.25f);
            _sparks = new FxEmitter(transform, new FxEmitter.Settings
            {
                name = "Sparks", material = FxAssets.Additive("spark", 4f), max = 400, gravity = 1.2f, drag = 0.05f, stretch = true, stretchScale = 0.035f,
                color = FxEmitter.Fade(Color.white, orange, 0.4f),
            });
            _glow = new FxEmitter(transform, new FxEmitter.Settings
            {
                name = "Glow", material = FxAssets.Additive("dot", 3f), max = 64,
                color = FxEmitter.Fade(Color.white, orange, 0.05f), size = AnimationCurve.EaseInOut(0, 0.6f, 1, 1.4f),
            });
            _smoke = new FxEmitter(transform, new FxEmitter.Settings
            {
                name = "Smoke", material = FxAssets.Alpha("smoke"), max = 200, gravity = -0.03f, drag = 0.12f, rotationSpeed = 40f,
                color = FxEmitter.Fade(Color.white, Color.white, 0.1f), size = AnimationCurve.Linear(0, 0.5f, 1, 1.8f),
            });
            _debris = new FxEmitter(transform, new FxEmitter.Settings
            {
                name = "Debris", material = FxAssets.Alpha("solid"), max = 200, gravity = 2.2f, mesh = true,
                color = FxEmitter.Fade(Color.white, Color.white, 0.8f),
            });
            _blood = new FxEmitter(transform, new FxEmitter.Settings
            {
                name = "Blood", material = FxAssets.Alpha("blood_drop", 1.3f), max = 300, gravity = 1.6f, drag = 0.04f,
                color = FxEmitter.Fade(Color.white, new Color(0.6f, 0.6f, 0.6f), 0.6f), size = AnimationCurve.Linear(0, 1f, 1, 0.6f),
            });
            _bloodMist = new FxEmitter(transform, new FxEmitter.Settings
            {
                name = "BloodMist", material = FxAssets.Alpha("smoke", 0.9f), max = 80, gravity = 0.15f, drag = 0.2f,
                color = FxEmitter.Fade(Color.white, Color.white, 0.05f), size = AnimationCurve.Linear(0, 0.5f, 1, 1.6f),
            });
            _tpSparks = new FxEmitter(transform, new FxEmitter.Settings
            {
                name = "TeleportMotes", material = FxAssets.Additive("dot", 5f), max = 300, gravity = -0.05f, drag = 0.05f,
                color = FxEmitter.Fade(Color.white, TeleportRingFx.Blue, 0.3f), size = AnimationCurve.Linear(0, 1f, 1, 0.2f),
            });
            _flashFront = new FxEmitter(transform, new FxEmitter.Settings
            {
                name = "MuzzleFront", material = FxAssets.Additive("flash", 3.5f), max = 32,
                color = FxEmitter.Fade(Color.white, Color.white, 0.5f),
            });
            _flashSide = new FxEmitter(transform, new FxEmitter.Settings
            {
                name = "MuzzleSide", material = FxAssets.Additive("flash_side", 3f), max = 32, stretch = true, stretchScale = 0.04f,
                color = FxEmitter.Fade(Color.white, Color.white, 0.5f),
            });

            var art = FxAssets.Art;
            if (art && art.sparksSheet)
                _sparkCard = new FxEmitter(transform, new FxEmitter.Settings
                {
                    name = "SparkCards", material = FxAssets.ArtAdditive(art.sparksSheet, 1.6f), max = 40, sheet = art.sheetTiles, sheetPlay = true,
                    color = FxEmitter.Fade(Color.white, Color.white, 0.75f),
                });
            if (art && art.dustSheet)
                _dustCard = new FxEmitter(transform, new FxEmitter.Settings
                {
                    name = "DustCards", material = FxAssets.ArtAlpha(art.dustSheet), max = 60, sheet = art.sheetTiles, sheetPlay = true, gravity = -0.01f,
                    color = FxEmitter.Fade(Color.white, Color.white, 0.6f),
                });
            if (art && art.bloodSheet)
                _bloodCard = new FxEmitter(transform, new FxEmitter.Settings
                {
                    name = "BloodCards", material = FxAssets.ArtAlpha(art.bloodSheet, 1.1f), max = 40, sheet = art.sheetTiles, sheetPlay = true,
                    color = FxEmitter.Fade(Color.white, Color.white, 0.8f),
                });

            if (_sparkCard != null) _sparkCard.System.GetComponent<ParticleSystemRenderer>().sharedMaterial.SetFloat("_NearFade", 1.5f);

            if (!GetComponent<DamageNumbers>()) gameObject.AddComponent<DamageNumbers>();

            WeaponFire.Discharged += OnDischarged;
            WeaponFire.Impacted += OnImpacted;
            Health.AnyDied += OnAnyDied;
            CharacterAnimator.FootPlant += OnFootPlant;
            BattleRoyale.LootCrate.AnyOpened += OnLootOpened;
            UnityEngine.SceneManagement.SceneManager.sceneLoaded += OnSceneLoaded;
            OnSceneLoaded(UnityEngine.SceneManagement.SceneManager.GetActiveScene(), UnityEngine.SceneManagement.LoadSceneMode.Single);
        }

        static void OnSceneLoaded(UnityEngine.SceneManagement.Scene scene, UnityEngine.SceneManagement.LoadSceneMode mode)
        {
            if (mode == UnityEngine.SceneManagement.LoadSceneMode.Single && FxPrewarm.ShouldPrewarm(scene.name)) FxPrewarm.All();
        }

        void OnDestroy()
        {
            WeaponFire.Discharged -= OnDischarged;
            WeaponFire.Impacted -= OnImpacted;
            Health.AnyDied -= OnAnyDied;
            CharacterAnimator.FootPlant -= OnFootPlant;
            BattleRoyale.LootCrate.AnyOpened -= OnLootOpened;
            UnityEngine.SceneManagement.SceneManager.sceneLoaded -= OnSceneLoaded;
            if (Instance == this) Instance = null;
        }

        void Update()
        {
            if (Time.unscaledTime >= _nextPlayerScan)
            {
                _nextPlayerScan = Time.unscaledTime + 0.5f;
                var p = FindLocalPlayer();
                if (p && p != _localPlayer)
                {
                    _localPlayer = p;
                    if (!p.GetComponent<PlayerFeedback>()) p.AddComponent<PlayerFeedback>();
                }
            }
            if (Time.unscaledTime >= _nextLootScan)
            {
                _nextLootScan = Time.unscaledTime + 2f;
                foreach (var c in BattleRoyale.LootCrate.All)
                    if (c && !c.Opened && !c.GetComponent<LootGlow>()) c.gameObject.AddComponent<LootGlow>();
                if (BattleRoyale.BattleMode.Instance && !BattleRoyale.BattleMode.Instance.GetComponent<ZoneWallFx>())
                    BattleRoyale.BattleMode.Instance.gameObject.AddComponent<ZoneWallFx>();
            }
        }

        public static GameObject FindLocalPlayer()
        {
            var nl = Network.NetPlayer.Local;
            if (nl) return nl.gameObject;
            if (Network.NetBootstrap.IsRunning) return null;
            var h = FindAnyObjectByType<WeaponHolder>();
            return h ? h.gameObject : null;
        }

        public bool IsLocal(GameObject go) => go && go == _localPlayer;
        public GameObject LocalPlayer => _localPlayer;

        // ------------------------------------------------------------ gunfire

        void OnDischarged(GameObject shooter, WeaponStats w, Vector3 muzzle, Vector3 dir)
        {
            if (!shooter) return;
            Gunshot(shooter, w.id, muzzle, dir, IsLocal(shooter));
        }

        /// Remote shots (NetPlayer / NetBot RPC): one call per pellet, so sound and flash once per 40 ms.
        public static void RemoteShot(GameObject shooter, string weaponId, Vector3 a, Vector3 b)
        {
            var fx = Instance;
            if (!fx || !shooter) return;
            if (!fx._lastFireSound.TryGetValue(shooter, out var t) || Time.time - t > 0.04f)
            {
                DualPistol.Advance(shooter, weaponId, Time.time);   // same shot order as the owner: right, left, ...
                fx.Gunshot(shooter, weaponId, a, (b - a).normalized, false);
            }
            fx.ImpactAtEnd(a, b, FxMath.WeaponClass(weaponId));
        }

        void Gunshot(GameObject shooter, string weaponId, Vector3 muzzle, Vector3 dir, bool local)
        {
            _lastFireSound[shooter] = Time.time;
            string cls = FxMath.WeaponClass(weaponId);
            var am = AudioManager.Instance;
            if (am)
            {
                if (local)
                {
                    am.Play2D($"wpn_{cls}_fire", 0.9f);
                    am.Play2D($"wpn_{cls}_tail", 0.35f);
                }
                else
                {
                    am.Play($"wpn_{cls}_fire", muzzle);
                    am.Play($"wpn_{cls}_tail", muzzle);
                }
            }
            // Muzzle: where the visible gun is (view model in first person, the body's gun otherwise).
            Vector3 pos = muzzle, fwd = dir.sqrMagnitude > 0.01f ? dir.normalized : shooter.transform.forward, right = Vector3.Cross(Vector3.up, fwd).normalized;
            bool firstPerson = false, aiming = false;
            var hand = DualPistol.Last(shooter);
            Transform gun = null;
            if (local && shooter.TryGetComponent<ViewModel>(out var vm) && shooter.TryGetComponent<PlayerCameraRig>(out var rig)
                && rig.EffectiveMode == ViewMode.FirstPerson)
            {
                hand = DualPistol.ViewHand(hand, vm.GunL);   // one pistol on screen: all of it from that gun
                pos = vm.MuzzlePositionFor(hand);
                firstPerson = true; aiming = vm.Aiming;
                fwd = rig.Cam.transform.forward; right = rig.Cam.transform.right;
                gun = hand == GunHand.Left && vm.GunL ? vm.GunL : vm.Gun;
            }
            else if (shooter.TryGetComponent<CharacterAnimator>(out var ca) && ca.Weapon)
            {
                gun = ca.WeaponFor(hand);   // dual pistols: the gun that fired
                var m = FindMuzzle(gun);
                pos = m ? m.position : gun.position + fwd * 0.45f;
            }
            MuzzleFlash(pos, fwd, cls, firstPerson);
            if (local && shooter.TryGetComponent<CameraFeedback>(out var cf)) cf.AddShake(FxMath.FireShake(cls));
            string casing = FxMath.CasingKind(cls);
            if (casing != null && (local || DistanceToListener(pos) < 25f))
            {
                // md: brass leaves from Socket_Eject (the gun's left, -x). Long guns throw it left and up; pistols eject
                // from the top of the slide, outward (right gun right, left gun left).
                var port = gun ? FindSocket(gun, "Socket_Eject", EjectCache) : null;
                var gunRight = gun ? gun.right : right;
                var gunUp = gun ? gun.up : Vector3.up;
                var e = FxMath.Ejection(cls, DualPistol.EjectSide(hand), gunRight, gunUp, right, firstPerson, aiming);
                var at = port ? port.position : pos - fwd * (cls == "pistol" ? 0.12f : 0.28f) + e.side * 0.03f;
                if (cls == "pistol") at += gunUp * 0.015f;   // top of the slide
                Casings.Eject(at, fwd, e.side, casing, e.up, e.sideScale, e.backScale);
            }
        }

        static readonly Dictionary<Transform, Transform> EjectCache = new();
        static Transform FindSocket(Transform weapon, string name, Dictionary<Transform, Transform> cache)
        {
            if (cache.TryGetValue(weapon, out var s) && s) return s;
            s = null;
            foreach (var t in weapon.GetComponentsInChildren<Transform>(true))
                if (t.name.StartsWith(name)) { s = t; break; }
            if (cache.Count > 256) cache.Clear();
            cache[weapon] = s;
            return s;
        }

        static readonly Dictionary<Transform, Transform> MuzzleCache = new();
        static Transform FindMuzzle(Transform weapon)
        {
            if (MuzzleCache.TryGetValue(weapon, out var m) && m) return m;
            m = null;
            foreach (var t in weapon.GetComponentsInChildren<Transform>(true))
                if (t.name.StartsWith("Socket_Muzzle") || t.name == "Muzzle") { m = t; break; }
            if (MuzzleCache.Count > 256) MuzzleCache.Clear();
            MuzzleCache[weapon] = m;
            return m;
        }

        public void MuzzleFlash(Vector3 pos, Vector3 fwd, string cls, bool firstPerson = false)
        {
            float s = FxMath.FlashSize(cls);
            var c = cls == "energy" ? new Color(0.5f, 0.85f, 1f) : Color.white;
            if (MuzzleCards.Available)
                MuzzleCards.Show(pos, fwd, cls, FxMath.FlashMeshScale(cls) * (firstPerson ? 0.75f : 1f), Color.white);
            else
            {
            _flashFront.Burst(pos + fwd * s * 0.2f, fwd, 1, new Vector2(0f, 0f), new Vector2(s * 0.9f, s * 1.2f), new Vector2(0.03f, 0.045f), c, 0f);
            // side flame: a stretched particle flying forward a little
            _flashSide.Burst(pos + fwd * s * 0.3f, fwd, 2, new Vector2(5f, 9f), new Vector2(s * 0.45f, s * 0.6f), new Vector2(0.025f, 0.04f), c, 8f);
            }
            if (cls == "shotgun" || cls == "sniper") _smoke.Burst(pos + fwd * 0.1f, fwd, 2, new Vector2(0.4f, 1.2f), new Vector2(0.15f, 0.3f), new Vector2(0.5f, 0.9f), new Color(0.8f, 0.8f, 0.8f, 0.35f), 40f);
            FlashLights.Flash(pos + fwd * 0.2f, FxMath.FlashColor(cls), cls == "shotgun" || cls == "sniper" ? 30000f : 15000f, 7f, 0.045f);
        }

        float DistanceToListener(Vector3 p)
        {
            var l = AudioManager.Instance ? AudioManager.Instance.Listener() : null;
            return l ? Vector3.Distance(l.position, p) : 0f;
        }

        // ------------------------------------------------------------ impacts

        void OnImpacted(WeaponFire.ImpactInfo hit)
        {
            string cls = FxMath.WeaponClass(hit.weapon?.id);
            var kind = hit.target ? SurfaceKind.Flesh : Surfaces.Of(hit.collider);
            Impact(hit.point, hit.normal, (hit.point - hit.from).normalized, kind, cls, hit.collider);
            if (!IsLocal(hit.shooter) || !hit.target) return;

            // hit marker, head ding, kill confirm (the kill is known now on the host, a moment later on clients)
            HitFeedback.Register(hit.head, hit.killed);
            Sfx.UI(hit.head ? "ui_headshot" : "ui_hitmarker", hit.head ? 0.9f : 0.8f);
            if (hit.killed) Sfx.UI("ui_kill", 0.9f);
            _lastHitTarget = hit.target;
            _lastHitTime = Time.time;
        }

        /// The far end of a remote tracer: find what it touched for a matching impact.
        void ImpactAtEnd(Vector3 a, Vector3 b, string cls)
        {
            var d = b - a;
            float len = d.magnitude;
            if (len < 0.05f) return;
            d /= len;
            var start = b - d * Mathf.Min(0.5f, len);
            if (Physics.Raycast(start, d, out var hit, 1f, ~0, QueryTriggerInteraction.Ignore))
            {
                bool flesh = hit.collider.GetComponentInParent<Health>();
                Impact(hit.point, hit.normal, d, flesh ? SurfaceKind.Flesh : Surfaces.Of(hit.collider), cls, hit.collider);
            }
        }

        public void Impact(Vector3 p, Vector3 n, Vector3 shotDir, SurfaceKind kind, string cls, Collider col)
        {
            var am = AudioManager.Instance;
            bool shotgun = cls == "shotgun";
            float mul = shotgun ? 0.5f : 1f;   // nine pellets: smaller each
            if (kind == SurfaceKind.Flesh)
            {
                bool player = col && col.GetComponentInParent<Combatant>();
                am?.Play(player ? "hit_flesh_player" : "hit_flesh", p, shotgun ? 0.6f : 1f);
                BloodBurst(p, n, shotDir, mul);
                return;
            }
            am?.Play(Surfaces.ImpactKey(kind), p, shotgun ? 0.55f : 1f);
            var refl = Vector3.Reflect(shotDir, n);
            ImpactCards(p, n, kind, shotgun ? 0.6f : cls == "sniper" ? 1.3f : 1f);
            switch (kind)
            {
                case SurfaceKind.Metal:
                    _sparks.Burst(p + n * 0.02f, Vector3.Lerp(n, refl, 0.5f), (int)(14 * mul) + 2, new Vector2(4f, 11f), new Vector2(0.02f, 0.035f), new Vector2(0.15f, 0.4f), Color.white, 70f);
                    _glow.Burst(p + n * 0.03f, n, 1, Vector2.zero, new Vector2(0.18f, 0.25f) * (shotgun ? 0.6f : 1f), new Vector2(0.05f, 0.07f), Color.white, 0f);
                    _smoke.Burst(p + n * 0.05f, n, 1, new Vector2(0.2f, 0.6f), new Vector2(0.12f, 0.2f), new Vector2(0.4f, 0.7f), new Color(0.6f, 0.6f, 0.62f, 0.35f), 50f);
                    break;
                case SurfaceKind.Wood:
                    _debris.Burst(p + n * 0.03f, n, (int)(6 * mul) + 1, new Vector2(2f, 5f), new Vector2(0.01f, 0.025f), new Vector2(0.4f, 0.8f), new Color(0.45f, 0.3f, 0.16f), 60f);
                    _smoke.Burst(p + n * 0.05f, n, 2, new Vector2(0.3f, 0.9f), new Vector2(0.12f, 0.22f), new Vector2(0.4f, 0.8f), new Color(0.62f, 0.52f, 0.4f, 0.45f), 40f);
                    break;
                case SurfaceKind.Dirt:
                case SurfaceKind.Grass:
                    var dirt = kind == SurfaceKind.Grass ? new Color(0.3f, 0.36f, 0.16f) : new Color(0.36f, 0.27f, 0.18f);
                    _debris.Burst(p + n * 0.03f, Vector3.Lerp(n, Vector3.up, 0.5f), (int)(10 * mul) + 2, new Vector2(2.5f, 6f), new Vector2(0.012f, 0.03f), new Vector2(0.4f, 0.8f), dirt, 35f);
                    _smoke.Burst(p + n * 0.05f, Vector3.Lerp(n, Vector3.up, 0.6f), 3, new Vector2(0.6f, 1.6f), new Vector2(0.2f, 0.4f), new Vector2(0.6f, 1.1f), new Color(0.5f, 0.42f, 0.32f, 0.55f), 30f);
                    break;
                default:   // concrete
                    _sparks.Burst(p + n * 0.02f, Vector3.Lerp(n, refl, 0.4f), (int)(5 * mul) + 1, new Vector2(3f, 8f), new Vector2(0.015f, 0.025f), new Vector2(0.08f, 0.22f), new Color(1f, 0.9f, 0.7f), 60f);
                    _debris.Burst(p + n * 0.03f, n, (int)(5 * mul) + 1, new Vector2(1.5f, 4.5f), new Vector2(0.01f, 0.022f), new Vector2(0.3f, 0.7f), new Color(0.55f, 0.55f, 0.53f), 55f);
                    _smoke.Burst(p + n * 0.05f, n, 2, new Vector2(0.4f, 1.1f), new Vector2(0.15f, 0.28f), new Vector2(0.5f, 1f), new Color(0.7f, 0.69f, 0.66f, 0.5f), 35f);
                    break;
            }
            if (cls == "energy") _glow.Burst(p + n * 0.04f, n, 1, Vector2.zero, new Vector2(0.3f, 0.4f), new Vector2(0.08f, 0.1f), new Color(0.4f, 0.85f, 1f), 0f);
            // bullet hole on static geometry only (no rigidbodies, no characters)
            if (col && !col.attachedRigidbody && col.gameObject.layer != 2)
                Decals.BulletHole(p, n, kind, shotgun ? 0.08f : cls == "sniper" ? 0.2f : 0.13f);
        }

        /// md's flipbooks on top of the streaks: a spark burst card on metal/concrete, a dust puff on
        /// concrete/dirt/wood. Cards are billboards, so the pivot (impact point low in the frame) is
        /// matched by lifting the card centre along the surface normal and world up.
        void ImpactCards(Vector3 p, Vector3 n, SurfaceKind kind, float scale)
        {
            if (DistanceToListener(p) < 1.2f) return;   // a card at the lens would fill the screen
            var lift = (n + Vector3.up).normalized;
            if (_sparkCard != null && (kind == SurfaceKind.Metal || (kind == SurfaceKind.Concrete && Random.value < 0.5f)))
            {
                float s = (kind == SurfaceKind.Metal ? 0.7f : 0.45f) * scale;
                _sparkCard.Burst(p + lift * s * 0.32f, n, 1, Vector2.zero, new Vector2(s * 0.85f, s * 1.15f), new Vector2(0.4f, 0.55f), Color.white, 0f);
            }
            if (_dustCard != null && kind != SurfaceKind.Metal)
            {
                float s = (kind == SurfaceKind.Dirt || kind == SurfaceKind.Grass ? 1.1f : 0.8f) * scale;
                var tint = kind == SurfaceKind.Wood ? new Color(0.75f, 0.62f, 0.48f, 0.8f)
                         : kind == SurfaceKind.Concrete ? new Color(0.85f, 0.84f, 0.82f, 0.75f) : new Color(0.72f, 0.6f, 0.46f, 0.85f);
                _dustCard.Burst(p + lift * s * 0.4f, n, 1, new Vector2(0.05f, 0.2f), new Vector2(s * 0.85f, s * 1.15f), new Vector2(0.9f, 1.3f), tint, 30f);
            }
        }

        void BloodBurst(Vector3 p, Vector3 n, Vector3 shotDir, float mul)
        {
            if (_bloodCard != null)
            {
                float s = Mathf.Lerp(0.55f, 0.9f, mul);
                _bloodCard.Burst(p + Vector3.up * s * 0.2f, n, 1, Vector2.zero, new Vector2(s * 0.85f, s * 1.15f), new Vector2(0.45f, 0.6f), Color.white, 0f);
            }
            var spray = Vector3.Lerp(n, shotDir, 0.5f).normalized;
            _blood.Burst(p, spray, (int)(12 * mul) + 3, new Vector2(1.5f, 4.5f), new Vector2(0.03f, 0.07f), new Vector2(0.35f, 0.7f), Color.white, 55f);
            _blood.Burst(p, shotDir, (int)(6 * mul) + 1, new Vector2(2f, 5f), new Vector2(0.03f, 0.06f), new Vector2(0.3f, 0.6f), Color.white, 30f);   // exit spray
            _bloodMist.Burst(p, spray, 2, new Vector2(0.3f, 1f), new Vector2(0.2f, 0.35f), new Vector2(0.3f, 0.5f), new Color(0.45f, 0.03f, 0.03f, 0.55f), 40f);
            if (Random.value < 0.35f * mul + 0.1f) GroundBlood(p + shotDir * Random.Range(0.3f, 1.2f), Random.Range(0.5f, 0.9f));
        }

        void GroundBlood(Vector3 above, float size)
        {
            if (Physics.Raycast(above + Vector3.up * 0.3f, Vector3.down, out var g, 4f, ~(1 << 2), QueryTriggerInteraction.Ignore)
                && !g.collider.GetComponentInParent<Health>())
                Decals.Blood(g.point, g.normal, size);
        }

        // ------------------------------------------------------------ deaths

        void OnAnyDied(Health h)
        {
            if (!h) return;
            if (h.GetComponent<ZombieAI>() || h.GetComponent<ZombieAudio>())
            {
                var c = h.transform.position + Vector3.up * 1.1f;
                _blood.Burst(c, Vector3.up, 30, new Vector2(1.5f, 5f), new Vector2(0.04f, 0.09f), new Vector2(0.5f, 1f), Color.white, 150f, 0.3f);
                _bloodMist.Burst(c, Vector3.up, 6, new Vector2(0.3f, 1.2f), new Vector2(0.4f, 0.7f), new Vector2(0.5f, 0.9f), new Color(0.4f, 0.03f, 0.03f, 0.6f), 120f, 0.3f);
                GroundBlood(h.transform.position, Random.Range(1.1f, 1.6f));
            }
            // a client's kill shows up a moment after its hit: confirm it then
            if (h == _lastHitTarget && Time.time - _lastHitTime < 1.5f && !HitFeedback.KillRecent)
            {
                HitFeedback.Register(HitFeedback.LastHead, true);
                Sfx.UI("ui_kill", 0.9f);
            }
        }

        // ------------------------------------------------------------ teleport, steps, loot

        public void TeleportFx(Vector3 from, Vector3 to, bool local)
        {
            if (!local) { TeleportRingFx.Spawn(from); TeleportRingFx.Spawn(to); }   // BlinkTeleport already drew the local ones
            Dissolve(from, true);
            Dissolve(to, false);
            if (local) { Sfx.UI("ply_tp_charge", 0.7f); Sfx.UI("ply_tp_whoosh", 0.9f); }
            else { Sfx.At("ply_tp_charge", from + Vector3.up); Sfx.At("ply_tp_whoosh", to + Vector3.up); }
        }

        /// Blue motes: rising out of a body-sized column where you left, converging into it where you arrive.
        void Dissolve(Vector3 feet, bool leaving)
        {
            for (int i = 0; i < 46; i++)
            {
                float h = Random.Range(0.05f, 1.8f);
                var ring = Random.insideUnitCircle.normalized * Random.Range(0.15f, 0.4f);
                var pos = feet + new Vector3(ring.x, h, ring.y);
                var vel = leaving ? new Vector3(ring.x, 0, ring.y) * 1.5f + Vector3.up * Random.Range(1f, 2.5f)
                                  : -new Vector3(ring.x, 0, ring.y) * 3f + Vector3.up * Random.Range(0.2f, 0.8f);
                _tpSparks.Burst(pos, vel, 1, new Vector2(vel.magnitude, vel.magnitude), new Vector2(0.03f, 0.07f), new Vector2(0.35f, 0.7f), Color.white, 0f);
            }
            _glow.Burst(feet + Vector3.up * 0.9f, Vector3.up, 1, Vector2.zero, new Vector2(1.4f, 1.6f), new Vector2(0.12f, 0.15f), new Color(0.3f, 0.6f, 1f), 0f);
        }

        public static void RemoteTeleport(GameObject who, Vector3 from, Vector3 to) => Instance?.TeleportFx(from, to, false);

        public void Dust(Vector3 feet, int count, float spread, float size = 0.35f)
        {
            _smoke.Burst(feet + Vector3.up * 0.1f, Vector3.up, count, new Vector2(0.5f, 1.6f) * spread, new Vector2(size * 0.7f, size * 1.3f),
                new Vector2(0.6f, 1.2f), new Color(0.62f, 0.58f, 0.52f, 0.45f), 160f, 0.15f);
        }

        void OnFootPlant(CharacterAnimator ca, int foot)
        {
            if (!ca) return;
            var am = AudioManager.Instance;
            if (!am) return;
            var pos = ca.transform.position;
            if (ca.Kind == CharacterKind.Zombie)
            {
                if (ca.TryGetComponent<ZombieAudio>(out var za)) za.Step();
                return;
            }
            bool local = IsLocal(ca.gameObject);
            var motor = local ? ca.GetComponent<PlayerMotor>() : null;
            float vol = local ? (motor && motor.State == MoveState.Sneak ? 0.25f : 0.65f) : (ca.Crouch > 0.5f ? 0.35f : 1f);
            am.Play(Surfaces.StepKey(Surfaces.Ground(pos)), pos, vol);
        }

        void OnLootOpened(BattleRoyale.LootCrate crate)
        {
            if (!crate) return;
            var p = crate.transform.position + Vector3.up * 0.5f;
            _tpSparks.Burst(p, Vector3.up, 40, new Vector2(1.5f, 4f), new Vector2(0.03f, 0.06f), new Vector2(0.5f, 1f), new Color(0.6f, 0.95f, 1f), 70f, 0.3f);
            _glow.Burst(p, Vector3.up, 1, Vector2.zero, new Vector2(1.2f, 1.5f), new Vector2(0.15f, 0.2f), new Color(0.3f, 0.75f, 1f), 0f);
            Sfx.At("ui_purchase", p);
        }

        public void LootSparkle(Vector3 p) =>
            _tpSparks.Burst(p, Vector3.up, 1, new Vector2(0.2f, 0.6f), new Vector2(0.025f, 0.05f), new Vector2(0.6f, 1.1f), new Color(0.5f, 0.9f, 1f), 60f, 0.4f);

        /// For the debug overlay and tests: particles alive in all emitters.
        public int LiveParticles => _sparks.Alive + _glow.Alive + _smoke.Alive + _debris.Alive + _blood.Alive + _bloodMist.Alive + _tpSparks.Alive + _flashFront.Alive + _flashSide.Alive
            + (_sparkCard?.Alive ?? 0) + (_dustCard?.Alive ?? 0) + (_bloodCard?.Alive ?? 0);
    }
}
