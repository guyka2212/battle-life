using System.Collections.Generic;
using BattleLife.Core;
using Unity.AI.Navigation;
using UnityEngine;
using UnityEngine.AI;

namespace BattleLife.BattleRoyale
{
    /// <summary>md's kit stairs start between low rails, often a metre from a wall: a player walks in, but the bots'
    /// baked mesh (0.4 m climb, eroded by the agent radius) leaves the stair and the floor above it as an island.
    /// After the bake, each stair whose foot is cut off from the ground outside its building gets a short level link
    /// from the foot to the nearest connected ground point with a clear line between them.</summary>
    public static class StairLinks
    {
        const int SolidMask = ~(1 << 2);

        /// A sloped box at least `minWidth` wide (not a rail) whose tilt is a stair's (20-50 degrees).
        public static bool IsStairBox(BoxCollider c, float minWidth = 0.5f)
        {
            float tilt = Vector3.Angle(c.transform.up, Vector3.up);
            return tilt > 20f && tilt < 50f && Mathf.Abs(c.size.z * c.transform.lossyScale.z) >= minWidth;
        }

        /// The low end of a stair box (on its walking face) and the flat direction up it.
        public static void Foot(BoxCollider c, out Vector3 foot, out Vector3 up)
        {
            var half = c.transform.TransformDirection(Vector3.right) * (c.size.x * c.transform.lossyScale.x / 2f);
            var mid = c.transform.TransformPoint(c.center);
            Vector3 lo = mid - half, hi = mid + half;
            if (lo.y > hi.y) (lo, hi) = (hi, lo);
            up = hi - lo; up.y = 0f; up.Normalize();
            foot = lo + up * 0.25f;
        }

        /// Adds the links under `parent` for the given agent type; returns how many it added. Repeats (up to three
        /// passes) so a second flight joins once the first one is linked.
        public static int Add(Transform parent, IEnumerable<Bounds> buildings, int agentTypeId)
        {
            var list = new List<Bounds>(buildings);
            int total = 0;
            for (int pass = 0; pass < 3; pass++)
            {
                int n = AddPass(parent, list, agentTypeId);
                total += n;
                if (n == 0) break;
            }
            return total;
        }

        static int AddPass(Transform parent, List<Bounds> buildings, int agentTypeId)
        {
            var filter = new NavMeshQueryFilter { agentTypeID = agentTypeId, areaMask = NavMesh.AllAreas };
            var path = new NavMeshPath();
            int added = 0;
            foreach (var b in buildings)
            {
                if (!Outside(b, filter, out var outside)) continue;
                foreach (var col in Physics.OverlapBox(b.center, b.extents * 0.98f, Quaternion.identity, SolidMask, QueryTriggerInteraction.Ignore))
                {
                    if (col is not BoxCollider c || !IsStairBox(c) || !b.Contains(c.bounds.center)) continue;
                    Foot(c, out var foot, out var dir);
                    if (!NavMesh.SamplePosition(foot + Vector3.up * 0.2f, out var fh, 0.6f, filter)) continue;
                    if (Joined(outside, fh.position, filter, path)) continue;
                    // nearest ground point round the foot that is joined to the outside and in clear sight of it
                    Vector3? best = null; float bestD = float.MaxValue;
                    for (float r = 1.0f; r <= 2.8f; r += 0.3f)
                        for (int k = 0; k < 16; k++)
                        {
                            var d = Quaternion.Euler(0, k * 22.5f, 0) * Vector3.forward;
                            if (Vector3.Dot(d, dir) > 0.5f) continue;   // not up the stair itself
                            var q = fh.position + d * r - Vector3.up * 0.3f;   // the foot sits ~0.5 m above the floor
                            if (!NavMesh.SamplePosition(q, out var qh, 0.45f, filter) || Mathf.Abs(qh.position.y - fh.position.y) > 0.65f) continue;
                            if (Physics.Linecast(fh.position + Vector3.up * 1.2f, qh.position + Vector3.up * 1.2f, SolidMask, QueryTriggerInteraction.Ignore)) continue;
                            if (!Joined(outside, qh.position, filter, path)) continue;
                            if (r < bestD) { bestD = r; best = qh.position; }
                        }
                    if (best is not { } to) continue;
                    var go = new GameObject("StairLink");
                    go.transform.SetParent(parent, false);
                    var link = go.AddComponent<NavMeshLink>();
                    link.agentTypeID = agentTypeId;
                    link.startPoint = go.transform.InverseTransformPoint(fh.position);
                    link.endPoint = go.transform.InverseTransformPoint(to);
                    link.width = 0.6f;
                    link.bidirectional = true;
                    added++;
                }
            }
            return added;
        }

        static bool Joined(Vector3 a, Vector3 b, NavMeshQueryFilter f, NavMeshPath path) =>
            NavMesh.CalculatePath(a, b, f, path) && path.status == NavMeshPathStatus.PathComplete;

        /// A point on the mesh just outside the building (the ground the stair must be joined to).
        static bool Outside(Bounds b, NavMeshQueryFilter f, out Vector3 at)
        {
            foreach (var o in new[] { Vector3.right, Vector3.left, Vector3.forward, Vector3.back })
            {
                var p = new Vector3(b.center.x, b.min.y + 0.2f, b.center.z) + Vector3.Scale(o, b.extents + Vector3.one * 2.5f);
                if (NavMesh.SamplePosition(p, out var h, 2f, f) && h.position.y < b.min.y + 0.6f) { at = h.position; return true; }
            }
            at = default;
            return false;
        }
    }
}
