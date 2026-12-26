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
        /// serial * 64 + clip index: changes on every Play, also when the same clip starts again.
        public readonly NetworkVariable<int> Clip = new(-1);
        public readonly NetworkVariable<double> ClipStart = new();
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
                    Clip.Value = (++_serial) * 64 + i;
                    ClipStart.Value = NetworkManager.ServerTime.Time;
                };
                Clip.Value = (++_serial) * 64 + Mathf.Max(0, _body.CurrentClip);
                ClipStart.Value = NetworkManager.ServerTime.Time;
            }
            else
            {
                var p = Resources.Load<BossProfile>(Profile.Value.ToString());
                _body = BossBody.Build(gameObject, p);
                Clip.OnValueChanged += (_, v) => PlayFromHost(v);
                Landed.OnValueChanged += (_, v) => _body.Landed = v;
                _body.Landed = Landed.Value;
                if (Clip.Value >= 0) PlayFromHost(Clip.Value);   // late joiner: the right clip at the right moment
            }
        }

        void PlayFromHost(int v)
        {
            if (!_body || v < 0) return;
            float late = (float)(NetworkManager.ServerTime.Time - ClipStart.Value);
            _body.Play(v % 64, Mathf.Max(0f, late));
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
}
