using System;
using System.Collections.Generic;
using System.Linq;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Where every piece of md's building kit goes, copied one to one from his placement rules
    /// (tools/blender_scripts/remake/buildings/bld_layout.py: layout, stairs, tiles, furnish, crown, style).
    /// The walls keep the game's own random draws (EnvironmentDresser.ModularBuilding's seed per centre),
    /// everything else is plain arithmetic, so every client builds the same building and nothing else on
    /// the maps moves. Positions are world space, yaw in degrees.</summary>
    public static class BuildingLayout
    {
        public const float Storey = EnvironmentDresser.Storey;

        public struct Piece
        {
            public string id;
            public Vector3 pos;
            public float yaw;
            public Piece(string id, Vector3 pos, float yaw) { this.id = id; this.pos = pos; this.yaw = yaw; }
            public override string ToString() => $"{id} {pos:F2} {yaw:F0}";
        }

        /// Upper-floor stair: yaw, middle of the opening (relative to the centre, x/z) and its two open 2 m
        /// cells counted from the -X / -Z corner.
        public struct Stair
        {
            public float yaw;
            public Vector2 mid;
            public Vector2Int[] hole;
        }

        /// Which of the four colour sets a building wears (0 = M_Bld_Kit, 1 = _B, 2 = _C, 3 = _D), from its
        /// centre in whole metres.
        public static int Style(Vector3 center)
        {
            int x = Mathf.RoundToInt(center.x) + 1000, z = Mathf.RoundToInt(center.z) + 1000;
            return (x * 5 + z * 3 + x / 4 + z / 7) % 4;
        }

        /// md's stair rule (see bld_layout.stairs): only 2-3 storeys, at least 8 m long and 6 m wide; along
        /// the longer side, in the second 2 m lane from a wall without the door, climbing away from the door.
        public static Stair? Stairs(float sx, float sz, int n, int door)
        {
            if (n < 2 || Mathf.Max(sx, sz) < 8f || Mathf.Min(sx, sz) < 6f) return null;
            bool ax = sx >= sz;
            float L = ax ? sx : sz, B = ax ? sz : sx;
            int nl = (int)(L / 2f), nb = (int)(B / 2f);
            int near = ax ? 1 : 3, foot = ax ? 3 : 1;
            int lane = door == near ? nb - 2 : 1;
            int up = door == foot ? -1 : 1;
            int k = (nl - 1) / 2;
            int c0 = up > 0 ? k : nl - 1 - k, c1 = up > 0 ? k + 1 : nl - 2 - k;
            float mid = -L / 2f + 2f * (Mathf.Min(c0, c1) + 1);
            float side = -B / 2f + 2f * lane + 1f;
            float yaw = ax ? (up > 0 ? 0f : 180f) : (up > 0 ? 270f : 90f);
            return new Stair
            {
                yaw = yaw,
                mid = ax ? new Vector2(mid, side) : new Vector2(side, mid),
                hole = ax ? new[] { new Vector2Int(c0, lane), new Vector2Int(c1, lane) } : new[] { new Vector2Int(lane, c0), new Vector2Int(lane, c1) },
            };
        }

        /// Covers nx x nz cells of 2 m with 4 m plates, the rest with 2 m plates; (piece, x, z) from the
        /// -X / -Z corner.
        public static List<(string id, float x, float z)> Tiles(int nx, int nz, IEnumerable<Vector2Int> used, string big, string small)
        {
            var u = new HashSet<Vector2Int>(used ?? Enumerable.Empty<Vector2Int>());
            var o = new List<(string, float, float)>();
            for (int i = 0; i < nx; i++)
                for (int j = 0; j < nz; j++)
                {
                    var c = new Vector2Int(i, j);
                    if (u.Contains(c)) continue;
                    Vector2Int b = new(i + 1, j), d = new(i, j + 1), e = new(i + 1, j + 1);
                    if (i + 1 < nx && j + 1 < nz && !u.Contains(b) && !u.Contains(d) && !u.Contains(e))
                    {
                        u.Add(c); u.Add(b); u.Add(d); u.Add(e);
                        o.Add((big, 2 * i + 2, 2 * j + 2));
                    }
                    else { u.Add(c); o.Add((small, 2 * i + 1, 2 * j + 1)); }
                }
            return o;
        }

        // Room props: width along the wall, depth.
        static readonly string[] RoomNames = { "Room_Desk", "Room_Bunk", "Room_Shelf", "Room_Crates" };
        static readonly Vector2[] RoomSize = { new(1.6f, .75f), new(2.0f, .95f), new(1.7f, .50f), new(1.5f, .80f) };

        static Vector2 Side(float y) { float r = y * Mathf.Deg2Rad; return new Vector2(-Mathf.Sin(r), -Mathf.Cos(r)); }
        static Vector2 Along(float y) { float r = y * Mathf.Deg2Rad; return new Vector2(Mathf.Cos(r), -Mathf.Sin(r)); }

        /// (minx, minz, maxx, maxz) of a strip w wide along a wall at p, from d0 to d1 into the room.
        static Vector4 Rect(Vector3 p, float y, float w, float d0, float d1)
        {
            Vector2 N = Side(y), A = Along(y);
            float x0 = float.MaxValue, z0 = float.MaxValue, x1 = float.MinValue, z1 = float.MinValue;
            foreach (var e in new[] { -w / 2f, w / 2f })
                foreach (var d in new[] { d0, d1 })
                {
                    float x = p.x + A.x * e + N.x * d, z = p.z + A.y * e + N.y * d;
                    x0 = Mathf.Min(x0, x); z0 = Mathf.Min(z0, z); x1 = Mathf.Max(x1, x); z1 = Mathf.Max(z1, z);
                }
            return new Vector4(x0, z0, x1, z1);
        }

        static bool Hit(Vector4 a, Vector4 b, float g = 0f) => a.x < b.z + g && b.x < a.z + g && a.y < b.w + g && b.y < a.w + g;

        static int StoreyOf(float y) => Mathf.RoundToInt(y / Storey);

        /// md's room props (bld_layout.furnish): in front of closed walls, keeping doors, windows, breaches
        /// and the stair lane free, at most one per 12 m2 of floor. Walls and results relative to the centre.
        public static List<Piece> Furnish(List<Piece> walls, float sx, float sz, int n, Stair? st, int seed)
        {
            var o = new List<Piece>();
            var keep = new List<Vector4>[n];
            for (int s = 0; s < n; s++) keep[s] = new List<Vector4>();
            foreach (var w in walls)
            {
                int s = StoreyOf(w.pos.y);
                if (s < 0 || s >= n) continue;
                string k = w.id;
                if (k.Contains("Door")) keep[s].Add(Rect(w.pos, w.yaw, 2.1f, 0, 2.2f));
                else if (k.Contains("OpenBay")) keep[s].Add(Rect(w.pos, w.yaw, 4f, 0, 2.2f));
                else if (k.Contains("Window")) keep[s].Add(Rect(w.pos, w.yaw, k.Contains("4m") ? 1.8f : 1.2f, 0, 1.3f));
                else if (k.Contains("Damaged")) keep[s].Add(Rect(w.pos, w.yaw, k.Contains("4m") ? 2.4f : 1.4f, 0, 1.3f));
            }
            if (st.HasValue)
            {
                var t = st.Value;
                var A = Along(t.yaw);
                bool ax = Mathf.Abs(A.x) > .5f;
                int g = (ax ? A.x : A.y) > 0 ? 1 : -1;
                float mid = ax ? t.mid.x : t.mid.y, lane = ax ? t.mid.y : t.mid.x, B = ax ? sz : sx;
                float a = Mathf.Min(mid - g * 3.9f, mid + g * 3.8f), b = Mathf.Max(mid - g * 3.9f, mid + g * 3.8f);
                float lo = lane - 1f, hi = lane + 1f;
                if (lo + B / 2f < 2.5f) lo = -B / 2f;
                if (B / 2f - hi < 2.5f) hi = B / 2f;
                for (int s = 0; s < n; s++) keep[s].Add(ax ? new Vector4(a, lo, b, hi) : new Vector4(lo, a, hi, b));
            }
            int most = Mathf.Max(1, (int)(sx * sz / 12f));
            for (int s = 0; s < n; s++)
            {
                var got = new List<Vector4>();
                int r = (seed + s) % 4;
                var names = RoomNames.Skip(r).Concat(RoomNames.Take(r)).ToList();
                var used = names.ToDictionary(x => x, _ => 0);
                foreach (var w in walls)
                {
                    if (StoreyOf(w.pos.y) != s || (w.id != "Wall_4m" && w.id != "Wall_2m")) continue;
                    foreach (var nm in names.OrderBy(x => used[x]).ToList())
                    {
                        var size = RoomSize[Array.IndexOf(RoomNames, nm)];
                        if (w.id == "Wall_2m" && size.x > 1.75f) continue;
                        var q = Rect(w.pos, w.yaw, size.x, .1f, .25f + size.y);
                        if (got.Count >= most || keep[s].Any(k => Hit(q, k)) || got.Any(k => Hit(q, k, 1.1f))) continue;
                        got.Add(q);
                        o.Add(new Piece(nm, w.pos, w.yaw));
                        used[nm]++;
                        break;
                    }
                }
            }
            return o;
        }

        /// The whole building: walls (the game's random draws; broken walls only on the top storey), corner
        /// pillars, floor plates, upper floors with stair openings and flights, roof deck with its low edge,
        /// room props, roof props and ivy. Footprint out: (sx, height, sz).
        public static List<Piece> Layout(Vector3 center, Vector3 size, int door, out Vector3 footprint, out Stair? stair,
                                         bool props = true, bool ivy = true, bool room = true)
        {
            float sx = EnvironmentDresser.SnapFootprint(size.x), sz = EnvironmentDresser.SnapFootprint(size.z);
            return Layout(center, sx, sz, EnvironmentDresser.Storeys(size.y), door, out footprint, out stair, props, ivy, room);
        }

        public static List<Piece> Layout(Vector3 center, float sx, float sz, int n, int door, out Vector3 footprint, out Stair? stair,
                                         bool props = true, bool ivy = true, bool room = true)
        {
            float h = n * Storey;
            footprint = new Vector3(sx, h, sz);
            var o = new List<Piece>();
            Vector3 V(float x, float y, float z) => center + new Vector3(x, y, z);

            // Walls, exactly as EnvironmentDresser.ModularBuilding has always drawn them.
            var rng = new System.Random(EnvironmentDresser.SeedFor(center, 11));
            for (int side = 0; side < 4; side++)
            {
                bool alongX = side < 2;
                float len = alongX ? sx : sz;
                var normal = side switch { 0 => Vector3.forward, 1 => Vector3.back, 2 => Vector3.right, _ => Vector3.left };
                var along = alongX ? Vector3.right : Vector3.forward;
                float yaw = side switch { 0 => 0f, 1 => 180f, 2 => 90f, _ => 270f };
                var line = center + Vector3.Scale(normal, new Vector3(sx, 0, sz) / 2f);
                var pieces = EnvironmentDresser.SplitWall(len);
                int doorIndex = side == door ? pieces.Count / 2 : -1;
                for (int s = 0; s < n; s++)
                {
                    float x = -len / 2f;
                    for (int i = 0; i < pieces.Count; i++)
                    {
                        float w = pieces[i];
                        var pos = line + along * (x + w / 2f) + Vector3.up * (s * Storey);
                        x += w;
                        string kind;
                        if (s == 0 && i == doorIndex) kind = "WallDoor";
                        else
                        {
                            double r = rng.NextDouble();
                            kind = s == 0
                                ? (r < 0.5 ? "Wall" : r < 0.88 ? "WallWindow" : "WallDamaged")
                                : (r < 0.45 ? "WallWindow" : r < 0.9 ? "Wall" : "WallDamaged");
                        }
                        if (kind == "WallDamaged" && s < n - 1) kind = s == 0 ? "WallWindow" : "Wall";   // broken walls only on the top storey
                        o.Add(new Piece($"{kind}_{(w > 3f ? "4m" : "2m")}", pos, yaw));
                    }
                }
            }
            for (int s = 0; s < n; s++)
                foreach (var cx in new[] { -1f, 1f })
                    foreach (var cz in new[] { -1f, 1f })
                        o.Add(new Piece("Wall_CornerPillar", V(cx * sx / 2f, s * Storey, cz * sz / 2f), 0));

            var walls = o.Select(p => new Piece(p.id, p.pos - center, p.yaw)).ToList();
            int nx = (int)(sx / 2f), nz = (int)(sz / 2f);
            foreach (var (id, x, z) in Tiles(nx, nz, null, "Building_FloorPlate_4x4", "Building_FloorPlate_2x2")) o.Add(new Piece(id, V(-sx / 2f + x, 0, -sz / 2f + z), 0));
            foreach (var (id, x, z) in Tiles(nx, nz, null, "Roof_Deck_4x4", "Roof_Deck_2x2")) o.Add(new Piece(id, V(-sx / 2f + x, h, -sz / 2f + z), 0));

            stair = Stairs(sx, sz, n, door);
            int look = Style(center);
            if (stair.HasValue)
            {
                var t = stair.Value;
                for (int s = 1; s < n; s++)
                {
                    foreach (var (id, x, z) in Tiles(nx, nz, t.hole, "Floor_Slab_4x4", "Floor_Slab_2x2")) o.Add(new Piece(id, V(-sx / 2f + x, s * Storey, -sz / 2f + z), 0));
                    o.Add(new Piece("Floor_StairOpening_2x4", V(t.mid.x, s * Storey, t.mid.y), t.yaw));
                    o.Add(new Piece("Stair_3m5", V(t.mid.x, (s - 1) * Storey, t.mid.y), t.yaw));
                }
            }

            // Low edge walls and corners round the roof.
            foreach (var (yaw, ex, ez, L) in new[] { (0f, 0, 1, sx), (180f, 0, -1, sx), (90f, 1, 0, sz), (270f, -1, 0, sz) })
            {
                float x = -L / 2f;
                foreach (var w in EnvironmentDresser.SplitWall(L))
                {
                    float t = x + w / 2f; x += w;
                    o.Add(new Piece($"Roof_Edge_{(int)w}m", V(ex * sx / 2f + (ez != 0 ? t : 0), h, ez * sz / 2f + (ex != 0 ? t : 0)), yaw));
                }
            }
            foreach (var (yaw, a, b) in new[] { (0f, 1, 1), (90f, 1, -1), (180f, -1, -1), (270f, -1, 1) })
                o.Add(new Piece("Roof_Corner", V(a * sx / 2f, h, b * sz / 2f), yaw));

            if (room) o.AddRange(Furnish(walls, sx, sz, n, stair, look).Select(p => new Piece(p.id, center + p.pos, p.yaw)));
            if (props)
            {
                // The same three places, mirrored by the look: 1 and 3 swap left and right, 2 and 3 front and back.
                int a = 1 - 2 * (look % 2), b = 1 - 2 * (look / 2);
                o.Add(new Piece("Roof_AirUnit", V(a * (sx / 2f - 2.6f), h + .3f, b * (-sz / 2f + 2.2f)), a > 0 ? 0 : 180));
                o.Add(new Piece("Roof_Antenna", V(a * (-sx / 2f + 1.7f), h + .3f, b * (-sz / 2f + 1.7f)), 0));
                if (Mathf.Min(sx, sz) >= 8f) o.Add(new Piece("Roof_Hatch", V(a * (-sx / 2f + 2.6f), h + .3f, b * (sz / 2f - 3.0f)), 0));
            }
            if (ivy)
            {
                // Creepers only in front of closed walls, never over a window or a door.
                bool Same(float a, float b) => Mathf.Abs(Mathf.DeltaAngle(a, b)) < 0.5f;
                foreach (var (yaw, a, b) in new[] { (0f, true, false), (90f, false, true), (180f, false, true), (270f, true, true) })
                {
                    var lo = o.Where(p => p.id == "Wall_4m" && Same(p.yaw, yaw) && Mathf.Abs(p.pos.y - center.y) < .1f).ToList();
                    var hi = o.Where(p => p.id == "Wall_4m" && Same(p.yaw, yaw) && Mathf.Abs(p.pos.y - center.y - (n - 1) * Storey) < .1f).ToList();
                    if (a && lo.Count > 0) o.Add(new Piece("Ivy_Climb_A", lo[^1].pos, yaw));
                    if (b && hi.Count > 0) o.Add(new Piece("Ivy_Hang", hi[0].pos + Vector3.up * Storey, yaw));
                }
                var w2 = o.FirstOrDefault(p => p.id == "Wall_2m" && Mathf.Abs(p.pos.y - center.y) < .1f);
                if (w2.id != null) o.Add(new Piece("Ivy_Climb_B", w2.pos, w2.yaw));
            }
            return o;
        }

        /// mt: at least 1.5 m between buildings. The game's draws stay as they are (nothing else moves);
        /// a building that would come closer to one already placed gives up 2 m steps of footprint on the
        /// axis that needs the least, keeping its centre. Returns false if even 4 m does not fit.
        public const float MinGap = 1.5f;

        public static bool FitFootprint(Vector3 center, ref float sx, ref float sz, IEnumerable<Bounds> placed)
        {
            bool ok = true;
            foreach (var b in placed)
            {
                float gx = Mathf.Abs(center.x - b.center.x) - b.extents.x - sx / 2f;
                float gz = Mathf.Abs(center.z - b.center.z) - b.extents.z - sz / 2f;
                if (gx >= MinGap || gz >= MinGap) continue;
                // Shrinking one side by 2 m gains 1 m of gap on each side.
                int stepsX = Mathf.CeilToInt(MinGap - gx - 1e-4f), stepsZ = Mathf.CeilToInt(MinGap - gz - 1e-4f);
                bool canX = sx - 2f * stepsX >= 4f, canZ = sz - 2f * stepsZ >= 4f;
                if (canX && (!canZ || stepsX * sz <= stepsZ * sx)) sx -= 2f * stepsX;
                else if (canZ) sz -= 2f * stepsZ;
                else ok = false;
            }
            return ok;
        }
    }
}
