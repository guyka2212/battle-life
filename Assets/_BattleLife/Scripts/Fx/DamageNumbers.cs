using BattleLife.Core;
using BattleLife.Network;
using BattleLife.UI;
using UnityEngine;

namespace BattleLife.Fx
{
    /// <summary>Pure rules for floating damage numbers (EditMode tested): what amount to show, merging of
    /// quick repeated hits on one target into one growing number, the pool cap and the pop / drift / fade.</summary>
    public class DamageNumberPool
    {
        public const int DefaultCapacity = 16;
        /// Hits on the same target closer together than this add to the same number (pellets, auto fire).
        public const float MergeWindow = 0.35f;
        /// A number lives this long after the last hit merged into it.
        public const float Life = 0.9f;
        public const float Rise = 0.7f;   // metres drifted up over its life

        public struct Entry
        {
            public object key;
            public float amount, born, last;
            public bool head, kill, active;
            public float jitter;          // -1..1 sideways offset so neighbours don't overlap
            public int hits;
        }

        public readonly Entry[] Items;
        int _seed = 1;

        public DamageNumberPool(int capacity = DefaultCapacity) => Items = new Entry[capacity];

        /// Shown amount: what was really taken off, never more than the health that was left.
        public static float Applied(float healthBefore, float amount) => Mathf.Clamp(amount, 0f, Mathf.Max(0f, healthBefore));

        public static string Format(float amount) => Mathf.Max(1, Mathf.RoundToInt(amount)).ToString();

        public bool Alive(int i, float now) => Items[i].active && now - Items[i].last < Life;

        /// Adds a hit; returns the slot used. A hit within the merge window of a live number on the same
        /// target grows that number (a kill or head shot upgrades its style); otherwise a free slot is used,
        /// or the oldest number is replaced when all are busy.
        public int Add(object key, float amount, bool head, bool kill, float now)
        {
            if (amount <= 0f || key == null) return -1;
            for (int i = 0; i < Items.Length; i++)
            {
                ref var e = ref Items[i];
                if (!Alive(i, now) || !ReferenceEquals(e.key, key) || now - e.last > MergeWindow || e.kill) continue;
                e.amount += amount; e.last = now; e.hits++;
                e.head |= head; e.kill |= kill;
                return i;
            }
            int slot = -1; float oldest = float.MaxValue;
            for (int i = 0; i < Items.Length; i++)
            {
                if (!Alive(i, now)) { slot = i; break; }
                if (Items[i].last < oldest) { oldest = Items[i].last; slot = i; }
            }
            _seed = _seed * 1103515245 + 12345;
            Items[slot] = new Entry
            {
                key = key, amount = amount, born = now, last = now, head = head, kill = kill, active = true, hits = 1,
                jitter = ((_seed >> 8) & 1023) / 511.5f - 1f,
            };
            return slot;
        }

        public int ActiveCount(float now)
        {
            int n = 0;
            for (int i = 0; i < Items.Length; i++) if (Alive(i, now)) n++;
            return n;
        }

        public void Clear() { for (int i = 0; i < Items.Length; i++) Items[i].active = false; }

        /// Scale pop: big on a new hit, settling within ~0.12 s (re-pops when a merged hit lands).
        /// <summary>GUI-space centre kept inside the view and below the top HUD band (stage banner, compass),
        /// so a number over a target right in front of the camera doesn't sit on the banner or leave the screen.</summary>
        public static Vector2 KeepOnScreen(Vector2 p, float w, float h)
        {
            // p is the text's centre: leave half a (large) number between it and the banner.
            float y = Mathf.Clamp(p.y, h * 0.215f, h * 0.82f);
            // Beside the banner the top corners belong to the minimap (left) and the kill feed (right).
            bool corner = y < h * 0.36f;
            return new Vector2(Mathf.Clamp(p.x, w * (corner ? 0.21f : 0.06f), w * (corner ? 0.80f : 0.94f)), y);
        }

        public static float Pop(float sinceLastHit) => 1f + 0.4f * Mathf.Clamp01(1f - sinceLastHit / 0.12f);

        /// Opacity: solid, then fading out over the last 40% of its life.
        public static float Alpha(float sinceLastHit) => Mathf.Clamp01((Life - sinceLastHit) / (Life * 0.4f));

        /// Metres above the anchor (eased drift up since it appeared).
        public static float Height(float sinceBorn) { float u = Mathf.Clamp01(sinceBorn / Life); return Rise * (1f - (1f - u) * (1f - u)); }
    }

    /// <summary>Floating damage numbers over what the local player hurt: zombies, bots, enemy players.
    /// Offline and on the host the amount comes from <see cref="DamageRouter.Dealt"/> (the hit as applied);
    /// a client gets its own hits confirmed by the host (NetPlayer.DamageDealtRpc → <see cref="Confirmed"/>),
    /// never a local guess. Team mates' hits, self damage and zone damage never show. Numbers follow their
    /// target, hide behind the camera or a wall, and are pooled (16).</summary>
    public class DamageNumbers : MonoBehaviour
    {
        public static DamageNumbers Instance { get; private set; }
        public readonly DamageNumberPool Pool = new();

        readonly Health[] _targets = new Health[DamageNumberPool.DefaultCapacity];
        readonly Vector3[] _anchor = new Vector3[DamageNumberPool.DefaultCapacity];   // last known head-top position
        readonly float[] _top = new float[DamageNumberPool.DefaultCapacity];          // height of the head top above the root
        readonly float[] _vis = new float[DamageNumberPool.DefaultCapacity];          // 0..1 visibility (occlusion fades)
        GUIStyle _style;
        static readonly RaycastHit[] Ray = new RaycastHit[8];

        void Awake()
        {
            Instance = this;
            useGUILayout = false;   // draws on Repaint only: skip IMGUI's Layout pass
            DamageRouter.Dealt += OnDealt;
        }

        void OnDestroy()
        {
            DamageRouter.Dealt -= OnDealt;
            if (Instance == this) Instance = null;
        }

        static GameObject LocalPlayer => CombatFx.Instance ? CombatFx.Instance.LocalPlayer : null;

        /// Host / offline: a hit was applied. Only the local player's hits on someone else count.
        void OnDealt(GameObject attacker, Health target, float dealt, bool head, bool killed)
        {
            var me = LocalPlayer;
            if (!me || attacker != me || !target || target.gameObject == me) return;
            Show(target, dealt, head, killed);
        }

        /// Client: the host confirmed damage this player dealt.
        public static void Confirmed(Health target, float dealt, bool head, bool killed)
        {
            if (Instance && target && target.gameObject != LocalPlayer) Instance.Show(target, dealt, head, killed);
        }

        public void Show(Health target, float dealt, bool head, bool killed)
        {
            if (!GameSettings.DamageNumbers || dealt <= 0f) return;
            int i = Pool.Add(target, dealt, head, killed, Time.time);
            if (i < 0) return;
            if (_targets[i] != target)
            {
                _targets[i] = target;
                _top[i] = TopOf(target);
                _vis[i] = 1f;
            }
            _anchor[i] = target.transform.position + Vector3.up * _top[i];
        }

        /// Height of the target's highest collider above its root (head top), plus a little air.
        static float TopOf(Health h)
        {
            float top = 1.8f;
            bool any = false;
            foreach (var c in h.GetComponentsInChildren<Collider>())
            {
                if (!c.enabled || c.isTrigger) continue;
                float y = c.bounds.max.y - h.transform.position.y;
                top = any ? Mathf.Max(top, y) : y; any = true;
            }
            return Mathf.Clamp(top, 0.8f, 4f) + 0.25f;
        }

        void LateUpdate()
        {
            if (!GameSettings.DamageNumbers) { Pool.Clear(); return; }
            var cam = Camera.main;
            float now = Time.time;
            for (int i = 0; i < Pool.Items.Length; i++)
            {
                if (!Pool.Alive(i, now)) { _targets[i] = null; continue; }
                var t = _targets[i];
                if (t) _anchor[i] = t.transform.position + Vector3.up * _top[i];   // follow (stays where it died)
                if (!cam) continue;
                bool seen = Visible(cam, _anchor[i], t);
                _vis[i] = Mathf.MoveTowards(_vis[i], seen ? 1f : 0f, Time.deltaTime * (seen ? 8f : 12f));
            }
        }

        /// In front of the camera and not behind a wall (the target's own colliders don't count).
        static bool Visible(Camera cam, Vector3 p, Health target)
        {
            var from = cam.transform.position;
            var d = p - from;
            if (Vector3.Dot(d, cam.transform.forward) <= 0.1f) return false;
            float len = d.magnitude;
            int n = Physics.RaycastNonAlloc(from, d / len, Ray, Mathf.Max(0f, len - 0.2f), ~(1 << 2), QueryTriggerInteraction.Ignore);
            for (int k = 0; k < n; k++)
            {
                var c = Ray[k].collider;
                if (target && c.transform.IsChildOf(target.transform)) continue;
                if (c.GetComponentInParent<Health>()) continue;   // other bodies don't hide numbers
                return false;
            }
            return true;
        }

        void OnGUI()
        {
            if (Event.current.type != EventType.Repaint || !GameSettings.DamageNumbers) return;
            var cam = Camera.main;
            if (!cam) return;
            float now = Time.time;
            UiStyle.BeginScaled();
            float scale = UiStyle.Scale;
            _style ??= new GUIStyle { font = UiStyle.Font, alignment = TextAnchor.MiddleCenter, fontStyle = FontStyle.Bold };
            var oldColor = GUI.color;
            for (int i = 0; i < Pool.Items.Length; i++)
            {
                if (!Pool.Alive(i, now) || _vis[i] <= 0.01f) continue;
                var e = Pool.Items[i];
                float since = now - e.last;
                var world = _anchor[i] + Vector3.up * DamageNumberPool.Height(now - e.born) + cam.transform.right * (e.jitter * 0.25f);
                var sp = cam.WorldToScreenPoint(world);
                if (sp.z <= 0f) continue;
                float dist = sp.z;
                float size = (e.kill ? 40f : e.head ? 34f : 26f) * DamageNumberPool.Pop(since) * Mathf.Lerp(1.1f, 0.75f, Mathf.InverseLerp(4f, 40f, dist));
                var col = e.kill ? UiStyle.Danger : e.head ? UiStyle.Accent2 : Color.white;
                float a = DamageNumberPool.Alpha(since) * _vis[i];
                _style.fontSize = Mathf.RoundToInt(size);
                string text = DamageNumberPool.Format(e.amount);
                var c = DamageNumberPool.KeepOnScreen(new Vector2(sp.x / scale, (Screen.height - sp.y) / scale), Screen.width / scale, Screen.height / scale);
                var r = new Rect(c.x - 80f, c.y - 30f, 160f, 60f);
                // dark outline so white reads on bright sky and sand
                _style.normal.textColor = new Color(0f, 0f, 0f, a * 0.85f);
                for (int k = 0; k < 4; k++)
                    GUI.Label(new Rect(r.x + (k < 2 ? -2f : 2f), r.y + (k % 2 == 0 ? -2f : 2f), r.width, r.height), text, _style);
                _style.normal.textColor = new Color(col.r, col.g, col.b, a);
                GUI.Label(r, text, _style);
            }
            GUI.color = oldColor;
        }
    }
}
