using System.Collections.Generic;
using UnityEngine;
using UnityEngine.AI;

namespace BattleLife.Zombies
{
    /// <summary>The big ones' own navmeshes: baked from the arena for a wide agent (Colossus 2.2 m, Brood 1.5 m radius),
    /// so door and window openings and the gaps between cover are too narrow and they never walk into buildings or
    /// through props. One mesh per radius, baked on the host the first time one comes; the agent types are made at run
    /// time. The static Sample / Connected use the last mesh baked (the entrance choice before the boss exists).</summary>
    public static class BossNav
    {
        /// One baked mesh for one agent radius.
        public sealed class Mesh
        {
            NavMeshDataInstance _data;
            NavMeshBuildSettings _settings;
            public float Radius { get; private set; }
            public bool Built => _data.valid;
            public int AgentTypeId => _settings.agentTypeID;
            public NavMeshQueryFilter Filter => new() { agentTypeID = AgentTypeId, areaMask = NavMesh.AllAreas };
            readonly NavMeshPath _path = new();

            internal Mesh(BossProfile p)
            {
                Radius = p.navRadius;
                _settings = NavMesh.CreateSettings();
                _settings.agentRadius = p.navRadius;
                _settings.agentHeight = p.navHeight;
                _settings.agentClimb = p.navClimb;
                _settings.agentSlope = 35f;
            }

            public NavMeshBuildSettings Settings => _settings;

            internal bool Bake()
            {
                if (_data.valid) return true;
                if (!ZombieNav.Level) return false;
                var sources = new List<NavMeshBuildSource>();
                NavMeshBuilder.CollectSources(ZombieNav.Level, ~(1 << 2), NavMeshCollectGeometry.PhysicsColliders, 0,
                    new List<NavMeshBuildMarkup>(), sources);
                var data = NavMeshBuilder.BuildNavMeshData(_settings, sources, ZombieNav.LevelBounds, Vector3.zero, Quaternion.identity);
                _data = NavMesh.AddNavMeshData(data);
                return _data.valid;
            }

            internal void Remove()
            {
                if (_data.valid) _data.Remove();
                _data = default;
            }

            /// The point on this mesh under / next to `p` (within `range` metres).
            public bool Sample(Vector3 p, float range, out Vector3 onMesh)
            {
                onMesh = p;
                if (!_data.valid) return false;
                if (!NavMesh.SamplePosition(p, out var hit, range, Filter)) return false;
                onMesh = hit.position;
                return true;
            }

            public bool Connected(Vector3 from, Vector3 to)
            {
                if (!Sample(from, 3f, out var a) || !Sample(to, 1f, out var b)) return false;
                return NavMesh.CalculatePath(a, b, Filter, _path) && _path.status == NavMeshPathStatus.PathComplete;
            }

            /// A straight run on this mesh from `from` toward `to` (the charge's line). The last `offMeshEnd` metres may
            /// leave it: a player by a wall stands off his wide mesh.
            public bool StraightLine(Vector3 from, Vector3 to, float offMeshEnd = 2.5f)
            {
                if (!Sample(from, 2f, out var a)) return false;
                if (!NavMesh.Raycast(a, to, out var hit, Filter)) return true;
                return BossRules.LineReaches(hit.distance, Vector3.Distance(a, to), offMeshEnd);
            }
        }

        static readonly Dictionary<int, Mesh> Meshes = new();
        static Mesh _last;

        static int Key(float radius) => Mathf.RoundToInt(radius * 100f);

        /// This profile's mesh, baked from the level ZombieNav baked (once per arena and radius). Null when there is no level.
        public static Mesh For(BossProfile p)
        {
            // no arena (edit mode, tests): no agent type is made, so none lands in ProjectSettings/NavMeshAreas.asset
            if (!ZombieNav.Level) return null;
            if (!Meshes.TryGetValue(Key(p.navRadius), out var m)) Meshes[Key(p.navRadius)] = m = new Mesh(p);
            if (!m.Bake()) return null;
            _last = m;
            return m;
        }

        public static bool Ensure(BossProfile p) => For(p) != null;

        /// The meshes baked now (tests).
        public static int BakedCount
        {
            get { int n = 0; foreach (var m in Meshes.Values) if (m.Built) n++; return n; }
        }

        public static void Clear()
        {
            foreach (var m in Meshes.Values) m.Remove();
            _last = null;
        }

        public static bool Built => _last != null && _last.Built;
        public static int AgentTypeId => _last != null ? _last.AgentTypeId : -1;
        public static bool Sample(Vector3 p, float range, out Vector3 onMesh)
        {
            onMesh = p;
            return _last != null && _last.Sample(p, range, out onMesh);
        }
        public static bool Connected(Vector3 from, Vector3 to) => _last != null && _last.Connected(from, to);
    }
}
