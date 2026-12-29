using BattleLife.Core;
using BattleLife.Zombies;
using Unity.Collections;
using Unity.Netcode;
using UnityEngine;

namespace BattleLife.Network
{
    /// <summary>A boss in a co-op match. The host runs BossAI; clients build the same body and play the clip the
    /// host plays, from the same moment (a late joiner joins mid-clip). Health goes through NetHealth, position and
    /// facing through NetworkTransform, the aim target is each client's own nearest player (looks only).</summary>
    public class NetBoss : NetworkBehaviour
    {
        public readonly NetworkVariable<FixedString64Bytes> Profile = new();
        public readonly NetworkVariable<int> Stage = new();
        /// The clip the host plays and the server time it started, in ONE variable so they always arrive together
        /// (NGO calls OnValueChanged while it is still reading the message: two variables would arrive apart).
        public readonly NetworkVariable<BossClipState> Clip = new(BossClipState.None);
        public readonly NetworkVariable<float> WalkRate = new(1f);
        public readonly NetworkVariable<bool> Landed = new();

        string _initProfile; int _initStage, _initPlayers; BossAI.Entry _initEntry;
        BossBody _body;
        int _serial;

        void Awake() => gameObject.GetOrAdd<BattleLife.Core.Health>();

        public void Init(string profile, int stage, int players, BossAI.Entry entry)
        {
            _initProfile = profile; _initStage = stage; _initPlayers = players; _initEntry = entry;
        }

        public override void OnNetworkSpawn()
        {
            if (IsServer)
            {
                Profile.Value = _initProfile; Stage.Value = _initStage;
                var p = Resources.Load<BossProfile>(_initProfile);
                var ai = BossAI.Create(gameObject, p, _initStage, _initPlayers, _initEntry);
                _body = ai.Body;
                _body.ClipStarted += i =>
                {
                    if (!IsSpawned) return;
                    Clip.Value = new BossClipState(++_serial, i, NetworkManager.ServerTime.Time);
                };
                Clip.Value = new BossClipState(++_serial, Mathf.Max(0, _body.CurrentClip), NetworkManager.ServerTime.Time);
            }
            else
            {
                var p = Resources.Load<BossProfile>(Profile.Value.ToString());
                _body = BossBody.Build(gameObject, p);
                Clip.OnValueChanged += (_, v) => PlayFromHost(v);
                Landed.OnValueChanged += (_, v) => _body.Landed = v;
                _body.Landed = Landed.Value;
                PlayFromHost(Clip.Value);   // late joiner: the right clip at the right moment
            }
        }

        void PlayFromHost(BossClipState v)
        {
            if (!_body || !v.Valid) return;
            _body.Play(v.Index, v.LateAt(NetworkManager.ServerTime.Time));
        }

        void Update()
        {
            if (!_body) return;
            if (IsServer && IsSpawned)
            {
                if (Landed.Value != _body.Landed) Landed.Value = _body.Landed;
                float rate = _body.WalkRateNow;
                if (Mathf.Abs(WalkRate.Value - rate) > 0.05f) WalkRate.Value = rate;
            }
            else if (IsSpawned)
            {
                _body.SetRate("Walk", WalkRate.Value);
                var me = GameObject.FindWithTag("Player");
                _body.AimAt = me && _body.Landed && !_body.Health.IsDead ? me.transform.position + Vector3.up * 1.2f : null;
            }
        }
    }

    /// <summary>One clip start on the host: a serial (changes on every Play, also when the same clip starts
    /// again), the clip index and the server time it started.</summary>
    public struct BossClipState : INetworkSerializable, System.IEquatable<BossClipState>
    {
        public int Serial;
        public int Index;
        public double Start;

        public static BossClipState None => new() { Serial = 0, Index = -1, Start = 0 };

        public BossClipState(int serial, int index, double start) { Serial = serial; Index = index; Start = start; }

        public bool Valid => Serial > 0 && Index >= 0;

        /// How far into the clip a peer is when it hears of it at server time <paramref name="now"/>.
        public float LateAt(double now) => Mathf.Max(0f, (float)(now - Start));

        public void NetworkSerialize<T>(BufferSerializer<T> serializer) where T : IReaderWriter
        {
            serializer.SerializeValue(ref Serial);
            serializer.SerializeValue(ref Index);
            serializer.SerializeValue(ref Start);
        }

        public bool Equals(BossClipState o) => Serial == o.Serial && Index == o.Index && Start.Equals(o.Start);
        public override bool Equals(object obj) => obj is BossClipState o && Equals(o);
        public override int GetHashCode() => (Serial * 397) ^ Index ^ Start.GetHashCode();
    }
}
