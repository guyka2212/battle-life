using System.Collections.Generic;
using BattleLife.Characters;
using BattleLife.Player;
using BattleLife.Weapons;
using UnityEngine;

namespace BattleLife.Core
{
    /// <summary>Shared graybox geometry + player creation used by every mode's arena.</summary>
    public static class GrayboxBuilder
    {
        public static readonly List<Bounds> Buildings = new();

        public static readonly Color FloorColor = new(0.32f, 0.34f, 0.36f);
        public static readonly Color WallColor = new(0.55f, 0.57f, 0.6f);
        public static readonly Color BuildingColor = new(0.68f, 0.68f, 0.7f);
        public static readonly Color CoverColor = new(0.85f, 0.55f, 0.2f);
        public static readonly Color GrassColor = new(0.25f, 0.45f, 0.2f);

        public static GameObject Box(Transform parent, string name, Vector3 pos, Vector3 scale, Color color)
        {
            var go = GameObject.CreatePrimitive(PrimitiveType.Cube);
            go.name = name;
            go.isStatic = true;
            go.transform.SetParent(parent, false);
            go.transform.position = pos;
            go.transform.localScale = scale;
            go.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(color);
            return go;
        }

        public static void Perimeter(Transform parent, float size, float height = 8f)
        {
            float h = size / 2f;
            Box(parent, "Floor", new Vector3(0, -0.5f, 0), new Vector3(size, 1, size), FloorColor);
            Box(parent, "Wall_N", new Vector3(0, height / 2, h), new Vector3(size, height, 1), WallColor);
            Box(parent, "Wall_S", new Vector3(0, height / 2, -h), new Vector3(size, height, 1), WallColor);
            Box(parent, "Wall_E", new Vector3(h, height / 2, 0), new Vector3(1, height, size), WallColor);
            Box(parent, "Wall_W", new Vector3(-h, height / 2, 0), new Vector3(1, height, size), WallColor);
        }

        /// Hollow box with a doorway on one side (0 N, 1 S, 2 E, 3 W).
        /// With md's environment kit built, the same building is made of his modular walls instead.
        public static void HollowBuilding(Transform parent, Vector3 center, Vector3 sz, int doorSide)
        {
            if (EnvironmentKit.Load()) { EnvironmentDresser.ModularBuilding(parent, center, sz, doorSide); return; }
            float t = 0.5f, door = 2.4f, doorH = 3f;
            Buildings.Add(new Bounds(center + Vector3.up * sz.y / 2f, sz));
            Box(parent, "Roof", center + Vector3.up * (sz.y + t / 2f), new Vector3(sz.x, t, sz.z), BuildingColor);
            for (int side = 0; side < 4; side++)
            {
                bool alongX = side < 2;
                float len = alongX ? sz.x : sz.z;
                var normal = side switch { 0 => Vector3.forward, 1 => Vector3.back, 2 => Vector3.right, _ => Vector3.left };
                var wallCenter = center + Vector3.Scale(normal, sz / 2f) + Vector3.up * sz.y / 2f;
                var along = alongX ? Vector3.right : Vector3.forward;
                if (side != doorSide)
                {
                    Box(parent, "BWall", wallCenter, alongX ? new Vector3(len, sz.y, t) : new Vector3(t, sz.y, len), BuildingColor);
                    continue;
                }
                float seg = (len - door) / 2f;
                var segSize = alongX ? new Vector3(seg, sz.y, t) : new Vector3(t, sz.y, seg);
                Box(parent, "BWall", wallCenter - along * (door / 2f + seg / 2f), segSize, BuildingColor);
                Box(parent, "BWall", wallCenter + along * (door / 2f + seg / 2f), segSize, BuildingColor);
                var lintel = alongX ? new Vector3(door, sz.y - doorH, t) : new Vector3(t, sz.y - doorH, door);
                Box(parent, "Lintel", wallCenter + Vector3.up * (doorH / 2f), lintel, BuildingColor);
            }
        }

        public static void Cover(Transform parent, System.Random rng, float half, int count, float keepClearRadius, Rect[] lanes = null)
        {
            for (int i = 0; i < count; i++)
            {
                var pos = new Vector3((float)(rng.NextDouble() * 2 - 1) * (half - 8), 0, (float)(rng.NextDouble() * 2 - 1) * (half - 8));
                if (pos.magnitude < keepClearRadius || InsideBuilding(pos, 1.5f)) continue;
                // a lane kept open for the big ones: no cover there, and the yaw draw is still taken so nothing else moves
                if (InLane(pos, lanes)) { rng.NextDouble(); continue; }
                bool longWall = i % 3 == 0;
                if (EnvironmentKit.Load())
                {
                    // Same draws from rng as the graybox, so the layout is identical with or without art.
                    EnvironmentDresser.Cover(parent, pos, (float)rng.NextDouble() * 180f, longWall, i);
                    continue;
                }
                var sz = longWall ? new Vector3(4f, 1.3f, 0.5f) : new Vector3(1.4f, 1.4f, 1.4f);
                var c = Box(parent, longWall ? "CoverWall" : "Crate", pos + Vector3.up * sz.y / 2f, sz, CoverColor);
                c.transform.rotation = Quaternion.Euler(0, (float)rng.NextDouble() * 180f, 0);
            }
        }

        /// True when `pos` (flat) lies in one of the lanes (x, z rectangles), widened by a cover piece's half size (2 m).
        public static bool InLane(Vector3 pos, Rect[] lanes, float margin = CoverHalf)
        {
            if (lanes == null) return false;
            foreach (var r in lanes)
                if (pos.x > r.xMin - margin && pos.x < r.xMax + margin && pos.z > r.yMin - margin && pos.z < r.yMax + margin) return true;
            return false;
        }

        /// Half the longest cover piece (the 4 m long wall).
        public const float CoverHalf = 2f;

        public static void Grass(Transform parent, System.Random rng, float half, int count)
        {
            for (int i = 0; i < count; i++)
            {
                var pos = new Vector3((float)(rng.NextDouble() * 2 - 1) * (half - 6), 0.01f, (float)(rng.NextDouble() * 2 - 1) * (half - 6));
                if (EnvironmentKit.Load()) { EnvironmentDresser.GrassPatch(parent, new Vector3(pos.x, 0, pos.z)); continue; }
                var g = GameObject.CreatePrimitive(PrimitiveType.Quad);
                g.name = "GrassPatch";
                Object.Destroy(g.GetComponent<Collider>());
                g.transform.SetParent(parent, false);
                g.transform.SetPositionAndRotation(pos, Quaternion.Euler(90, 0, 0));
                g.transform.localScale = new Vector3(6, 6, 1);
                g.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(GrassColor);
            }
        }

        public static bool InsideBuilding(Vector3 p, float margin)
        {
            foreach (var b in Buildings)
            {
                var e = b; e.Expand(margin * 2f);
                if (e.Contains(new Vector3(p.x, e.center.y, p.z))) return true;
            }
            return false;
        }

        public static GameObject CreatePlayer(Vector3 position, int team = 0, string name = "You")
        {
            var p = new GameObject("Player");
            p.transform.position = position;
            SetupLocalPlayer(p, team, name);
            return p;
        }

        /// Turns any GameObject into the controllable local player (also used on a spawned network player).
        public static void SetupLocalPlayer(GameObject p, int team, string name)
        {
            p.tag = "Player"; p.layer = 2;
            var cc = p.GetOrAdd<CharacterController>();
            cc.radius = 0.35f; cc.stepOffset = 0.4f; cc.slopeLimit = 50f; cc.skinWidth = 0.04f;
            cc.height = 2f; cc.center = new Vector3(0, 1f, 0);

            // md's soldier in the equipped skin; the graybox capsule only when the models are missing.
            var model = CharacterAnimator.AttachSoldier(p, Network.NetBootstrap.LocalSkin, local: true);
            Renderer[] hidden;
            if (model) hidden = model.FirstPersonHidden();
            else
            {
                var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
                body.name = "Body"; body.layer = 2;
                Object.Destroy(body.GetComponent<Collider>());
                body.transform.SetParent(p.transform, false);
                body.transform.localPosition = new Vector3(0, 0.9f, 0);
                body.transform.localScale = new Vector3(0.7f, 0.9f, 0.7f);
                body.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(new Color(0.15f, 0.35f, 0.6f));
                hidden = new[] { body.GetComponent<Renderer>() };
            }

            p.AddComponent<PlayerMotor>();
            var rig = p.AddComponent<PlayerCameraRig>();
            rig.hideInFirstPerson = hidden;
            if (model) rig.hiddenSource = model.FirstPersonHidden;
            if (model) rig.bodyHiddenChanged = model.UseShadowBody;
            Characters.TeamColors.LocalTeam = team;
            if (model) model.SetTeam(team);
            if (model) p.AddComponent<LocalPlayerAnimation>();
            var hp = p.GetOrAdd<Health>();
            hp.regenPerSecond = 8f;
            var c = p.GetOrAdd<Combatant>();
            c.team = team; c.displayName = name; c.isLocalPlayer = true;
            p.AddComponent<BlinkTeleport>();
            p.AddComponent<WeaponHolder>();
            p.AddComponent<ViewModel>();
            p.AddComponent<Interactor>();
        }

        /// What other players look like: md's soldier in their skin (hittable body + head), or the graybox
        /// body + head in a team colour when the models are missing.
        public static CharacterAnimator SetupRemotePlayer(GameObject p, Color color, string skin)
        {
            p.tag = "Player";
            p.GetOrAdd<Health>().regenPerSecond = 8f;
            var model = CharacterAnimator.AttachSoldier(p, skin, local: false);
            if (model) return model;
            var body = GameObject.CreatePrimitive(PrimitiveType.Capsule);
            body.name = "Body";
            body.transform.SetParent(p.transform, false);
            body.transform.localPosition = new Vector3(0, 0.9f, 0);
            body.transform.localScale = new Vector3(0.7f, 0.9f, 0.7f);
            body.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(color);
            var head = GameObject.CreatePrimitive(PrimitiveType.Sphere);
            head.name = "Head";
            head.transform.SetParent(p.transform, false);
            head.transform.localPosition = new Vector3(0, 1.95f, 0);
            head.transform.localScale = Vector3.one * 0.38f;
            head.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.LitColor(color * 0.75f);
            var visor = GameObject.CreatePrimitive(PrimitiveType.Cube);
            visor.name = "Visor";
            Object.Destroy(visor.GetComponent<Collider>());
            visor.transform.SetParent(head.transform, false);
            visor.transform.localPosition = new Vector3(0, 0.05f, 0.42f);
            visor.transform.localScale = new Vector3(0.7f, 0.25f, 0.2f);
            visor.GetComponent<Renderer>().sharedMaterial = GrayboxMaterials.Glow(new Color(0.3f, 0.75f, 1f), 3f);
            return null;
        }
    }
}
