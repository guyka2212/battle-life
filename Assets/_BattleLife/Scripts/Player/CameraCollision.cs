using UnityEngine;

namespace BattleLife.Player
{
    /// <summary>Third / second person camera boom collision: a sphere cast from the pivot that ignores the local
    /// player, pulls in instantly when blocked and eases back out, and says when the camera is so close to the
    /// body that the body should be hidden.</summary>
    public static class CameraCollision
    {
        /// Sphere radius of the camera: covers the near clip plane with margin, so it never sees inside a character.
        public static float Radius = 0.28f;
        /// Gap kept between the camera sphere and whatever it hit.
        public static float Skin = 0.05f;
        /// Ease-out speed (m/s) when the obstruction clears; pulling in is instant.
        public static float ReturnSpeed = 3.5f;
        /// Camera closer than this to the eye hides the local body.
        public static float NearBody = 0.75f;

        static readonly RaycastHit[] Hits = new RaycastHit[24];

        /// How far the camera may go from `origin` along `dir` (up to `max`) before its sphere touches anything
        /// that isn't part of `ignore` (the local player) or a trigger. A collider the sphere starts inside
        /// (a zombie standing on the pivot) blocks at 0.
        public static float FreeDistance(Vector3 origin, Vector3 dir, float max, float radius, Transform ignore)
        {
            if (max <= 0f) return 0f;
            int n = Physics.SphereCastNonAlloc(origin, radius, dir, Hits, max, Physics.DefaultRaycastLayers, QueryTriggerInteraction.Ignore);
            float best = max;
            for (int i = 0; i < n; i++)
            {
                var h = Hits[i];
                if (!h.collider || (ignore && h.collider.transform.IsChildOf(ignore))) continue;
                float d = h.distance <= 0f && h.point == Vector3.zero ? 0f : h.distance;
                best = Mathf.Min(best, Mathf.Max(0f, d - Skin));
            }
            return best;
        }

        /// Instant pull-in, smooth ease-out.
        public static float Smooth(float current, float target, float dt) =>
            target <= current ? target : Mathf.MoveTowards(current, target, ReturnSpeed * dt);

        public static bool HideBody(float cameraToEye) => cameraToEye < NearBody;
    }
}
