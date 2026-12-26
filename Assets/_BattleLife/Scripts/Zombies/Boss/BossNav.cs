using UnityEngine;
using UnityEngine.AI;

namespace BattleLife.Zombies
{
    /// <summary>The boss's own navmesh: baked from the arena for a wide agent (Colossus 2.2 m radius), so door and
    /// window openings and the gaps between cover are too narrow and he never walks into buildings or through props.
    /// Baked on the host the first time a boss comes; the agent type is made at run time.</summary>
    public static class BossNav
    {
        static NavMeshDataInstance _data;
        static NavMeshBuildSettings _settings;
        static bool _hasSettings;
        static float _radius;

        public static bool Built => _data.valid;
        public static int AgentTypeId => _hasSettings ? _settings.agentTypeID : -1;
        public static NavMeshQueryFilter Filter => new() { agentTypeID = AgentTypeId, areaMask = NavMesh.AllAreas };

        public static NavMeshBuildSettings SettingsFor(BossProfile p)
        {
            if (!_hasSettings) { _settings = NavMesh.CreateSettings(); _hasSettings = true; }
            _settings.agentRadius = p.navRadius;
            _settings.agentHeight = p.navHeight;
            _settings.agentClimb = p.navClimb;
            _settings.agentSlope = 35f;
            return _settings;
        }

        /// Bakes for this profile from the level ZombieNav baked (once per arena and radius).
        public static bool Ensure(BossProfile p)
        {
            if (_data.valid && Mathf.Approximately(_radius, p.navRadius)) return true;
            if (!ZombieNav.Level) return false;
            if (_data.valid) _data.Remove();
            var s = SettingsFor(p);
            var sources = new System.Collections.Generic.List<NavMeshBuildSource>();
            NavMeshBuilder.CollectSources(ZombieNav.Level, ~(1 << 2), NavMeshCollectGeometry.PhysicsColliders, 0,
                new System.Collections.Generic.List<NavMeshBuildMarkup>(), sources);
            var data = NavMeshBuilder.BuildNavMeshData(s, sources, ZombieNav.LevelBounds, Vector3.zero, Quaternion.identity);
            _data = NavMesh.AddNavMeshData(data);
            _radius = p.navRadius;
            return _data.valid;
        }

        public static void Clear()
        {
            if (_data.valid) _data.Remove();
            _data = default;
            _radius = 0f;
        }

        /// The point on the boss's mesh under / next to `p` (within `range` metres).
        public static bool Sample(Vector3 p, float range, out Vector3 onMesh)
        {
            onMesh = p;
            if (!_data.valid) return false;
            if (!NavMesh.SamplePosition(p, out var hit, range, Filter)) return false;
            onMesh = hit.position;
            return true;
        }

        static readonly NavMeshPath Path = new();

        public static bool Connected(Vector3 from, Vector3 to)
        {
            if (!Sample(from, 3f, out var a) || !Sample(to, 1.5f, out var b)) return false;
            return NavMesh.CalculatePath(a, b, Filter, Path) && Path.status == NavMeshPathStatus.PathComplete;
        }
    }
}
