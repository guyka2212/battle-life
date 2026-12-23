using System;
using System.Globalization;
using System.Linq;
using BattleLife.Backend;
using BattleLife.Weapons;
using UnityEngine;

namespace BattleLife.UI
{
    /// What the preview shows for an item: a 3D subject on the stage, or a flat picture.
    public enum PreviewKind { Picture, Weapon, Character, Teleport }

    /// <summary>Which model, skin or effect stands for a catalogue item. Resolved from the same skin set and
    /// weapon catalogue the match uses, so a new skin or gun needs no entry here.</summary>
    public readonly struct PreviewSubject
    {
        public readonly PreviewKind Kind;
        public readonly string ItemId;
        /// Weapon: the catalogue gun shown (for a weapon skin, the gun that wears it).
        public readonly string WeaponId;
        /// Weapon: the weapon-skin item on it, null for the gun's own look.
        public readonly string SkinItem;

        PreviewSubject(PreviewKind kind, string itemId, string weaponId = null, string skinItem = null)
        { Kind = kind; ItemId = itemId; WeaponId = weaponId; SkinItem = skinItem; }

        public static PreviewSubject For(string kind, string itemId)
        {
            switch (kind)
            {
                case "weapon" when WeaponCatalog.All.Any(w => w.id == itemId):
                    return new PreviewSubject(PreviewKind.Weapon, itemId, itemId);
                case "weapon_skin" when GunForSkin(itemId) is { } gun:
                    return new PreviewSubject(PreviewKind.Weapon, itemId, gun, itemId);
                case "character_skin": return new PreviewSubject(PreviewKind.Character, itemId);
                case "teleport_effect": return new PreviewSubject(PreviewKind.Teleport, itemId);
                default: return new PreviewSubject(PreviewKind.Picture, itemId);
            }
        }

        /// The catalogue gun a weapon-skin item paints, from md's skin set (skin item -> mesh -> gun).
        public static string GunForSkin(string skinItem)
        {
            var set = WeaponSkinSet.Load();
            var item = set ? set.ItemFor(skinItem) : null;
            return item == null ? null : WeaponCatalog.All.FirstOrDefault(w => "SM_Wpn_" + WeaponViews.ModelKey(w.id) == item.mesh)?.id;
        }
    }

    /// One gun figure: the text to print and how full its bar is against the best gun in the catalogue.
    public readonly struct GunStat
    {
        public readonly string Label, Value;
        public readonly float Fill;
        public GunStat(string label, string value, float fill) { Label = label; Value = value; Fill = fill; }

        /// Damage, fire rate and magazine straight from <see cref="WeaponCatalog"/>.
        public static GunStat[] For(string weaponId)
        {
            var w = WeaponCatalog.All.FirstOrDefault(s => s.id == weaponId);
            if (w == null) return Array.Empty<GunStat>();
            var inv = CultureInfo.InvariantCulture;
            string damage = w.damage.ToString("0.#", inv) + (w.pellets > 1 ? " x " + w.pellets : "");
            return new[]
            {
                new GunStat("DAMAGE", damage, w.damage * w.pellets / WeaponCatalog.All.Max(s => s.damage * s.pellets)),
                new GunStat("FIRE RATE", w.roundsPerMinute.ToString("0", inv) + " RPM", w.roundsPerMinute / WeaponCatalog.All.Max(s => s.roundsPerMinute)),
                new GunStat("MAGAZINE", w.magazine.ToString(inv), w.magazine / (float)WeaponCatalog.All.Max(s => s.magazine)),
            };
        }
    }

    /// <summary>Camera distance and limits for a turning model, from its bounds alone.</summary>
    public static class PreviewFraming
    {
        public const float MinZoom = 0.45f, MaxZoom = 1.35f, Near = 0.02f;

        /// Radius of the circle the model sweeps while it turns about its vertical axis.
        public static float Sweep(Vector3 extents) => Mathf.Max(0.001f, Mathf.Sqrt(extents.x * extents.x + extents.z * extents.z));

        /// Distance from the model's centre at which every yaw stays inside the picture, seen from `pitch` degrees above.
        public static float Distance(Vector3 extents, float verticalFov, float aspect, float pitch, float margin = 1.04f)
        {
            float r = Sweep(extents), p = Mathf.Abs(pitch) * Mathf.Deg2Rad;
            float tanV = Mathf.Tan(verticalFov * 0.5f * Mathf.Deg2Rad), halfH = Mathf.Atan(tanV * Mathf.Max(0.1f, aspect));
            float wide = r / Mathf.Sin(halfH);                                                       // tangent to the swept circle
            float tall = r * Mathf.Cos(p) + extents.y * Mathf.Sin(p) + (extents.y * Mathf.Cos(p) + r * Mathf.Sin(p)) / tanV;   // nearest edge, top and bottom
            return Mathf.Max(wide, tall) * margin;
        }

        /// Zoomed distance, never inside the swept circle.
        public static float Zoomed(float fitDistance, float zoom, Vector3 extents) =>
            Mathf.Max(fitDistance * Mathf.Clamp(zoom, MinZoom, MaxZoom), Mathf.Sqrt(Sweep(extents) * Sweep(extents) + extents.y * extents.y * 0.1f) + Near * 4f);

        /// Tall models: zooming in climbs from the middle towards the head and chest.
        public static float FocusLift(Vector3 extents, float zoom) =>
            Mathf.Max(0f, extents.y - Sweep(extents)) * Mathf.InverseLerp(1f, MinZoom, zoom);
    }

    /// <summary>Turntable input: slow turn on its own, drag to rotate, wheel to zoom.</summary>
    public sealed class Turntable
    {
        public const float TurnSpeed = 22f, ResumeAfter = 1.2f, MinPitch = -12f, MaxPitch = 60f;
        public float Yaw { get; private set; }
        public float Pitch { get; private set; }
        public float Zoom { get; private set; } = 1f;
        float _hold;

        public void Reset(float yaw, float pitch) { Yaw = yaw; Pitch = pitch; Zoom = 1f; _hold = 0f; }
        public void Tick(float dt)
        {
            if (_hold > 0f) { _hold -= dt; return; }
            Yaw = Mathf.Repeat(Yaw + TurnSpeed * dt, 360f);
        }
        /// Pointer movement in layout units (IMGUI: y grows downwards).
        public void Drag(Vector2 delta)
        {
            Yaw = Mathf.Repeat(Yaw - delta.x * 0.4f, 360f);
            Pitch = Mathf.Clamp(Pitch + delta.y * 0.25f, MinPitch, MaxPitch);
            _hold = ResumeAfter;
        }
        /// Wheel notches, positive = away.
        public void Scroll(float amount) => Zoom = Mathf.Clamp(Zoom * Mathf.Exp(amount * 0.04f), PreviewFraming.MinZoom, PreviewFraming.MaxZoom);
    }

    /// What the player can do with an item right now; the same rules for the Shop, Locker and Fight Pass.
    public enum ItemAction { None, Buy, CannotAfford, Claim, EquipSkin, EquipWeaponSkin, RemoveWeaponSkin, SetStartGun }

    public static class ItemActions
    {
        public static ItemAction Resolve(string id, string kind, Profile profile, ShopItem shop, FightPassTier tier, out string status)
        {
            status = null;
            bool owned = profile.OwnedItemIds.Contains(id);
            if (!owned)
            {
                if (shop != null)
                {
                    if (profile.Money >= shop.Price) return ItemAction.Buy;
                    status = "NEED $ " + (shop.Price - profile.Money).ToString("N0") + " MORE";
                    return ItemAction.CannotAfford;
                }
                if (tier != null && tier.Unlocked && !tier.Claimed) return ItemAction.Claim;
                status = tier == null ? "NOT OWNED" : tier.Claimed ? "CLAIMED" : "LOCKED  -  FIGHT PASS TIER " + tier.Tier;
                return ItemAction.None;
            }
            switch (kind)
            {
                case "character_skin":
                    if (profile.EquippedSkin != id) return ItemAction.EquipSkin;
                    status = "EQUIPPED"; return ItemAction.None;
                case "weapon_skin":
                    var skin = WeaponSkinSet.Load() ? WeaponSkinSet.Load().ItemFor(id) : null;
                    if (skin == null) break;
                    if (WeaponSkinLoadout.Equipped(skin.mesh) != id) return ItemAction.EquipWeaponSkin;
                    status = "EQUIPPED"; return ItemAction.RemoveWeaponSkin;
                case "weapon":
                    if (!StartingGun.IsShopGun(id)) { status = "ALWAYS CARRIED"; return ItemAction.None; }
                    if (StartingGun.Current != id) return ItemAction.SetStartGun;
                    status = StartingGun.Choice == id ? "ZOMBIES START GUN" : "ZOMBIES START GUN (AUTO)"; return ItemAction.None;
            }
            status = "OWNED";
            return ItemAction.None;
        }
    }

    /// <summary>The "Buy X for $Y?" step. One purchase per question: the first confirm wins, later clicks do
    /// nothing until it has finished, and a click that lands right as the window opens (a double click on
    /// the price) is ignored.</summary>
    public sealed class BuyConfirm
    {
        public const float ArmDelay = 0.4f;
        public ShopItem Item { get; private set; }
        public long Balance { get; private set; }
        public bool Running { get; private set; }
        public bool Open => Item != null;
        public long After => Balance - Item.Price;
        public string Question { get; private set; }
        public string BalanceText { get; private set; }
        public string AfterText { get; private set; }
        float _openedAt;

        /// Opens the question. Refused while a purchase runs, or when the item is owned or too expensive.
        public bool Ask(ShopItem item, Profile profile, float now)
        {
            if (Running || Open || item == null || profile == null) return false;
            if (profile.OwnedItemIds.Contains(item.Id) || profile.Money < item.Price) return false;
            Item = item; Balance = profile.Money; _openedAt = now;
            Question = $"Buy {item.Name} for ${item.Price:N0}?";
            BalanceText = "$ " + Balance.ToString("N0");
            AfterText = "$ " + After.ToString("N0");
            return true;
        }

        public bool Armed(float now) => Open && !Running && now - _openedAt >= ArmDelay;

        /// True exactly once per question: the caller then sends the purchase.
        public bool Confirm(float now, out string itemId)
        {
            itemId = null;
            if (!Armed(now)) return false;
            Running = true;
            itemId = Item.Id;
            return true;
        }

        /// Closes without buying. A purchase already sent can't be cancelled.
        public void Cancel() { if (!Running) Item = null; }

        public void Finish() { Running = false; Item = null; }
    }

    public static class UiPicture
    {
        /// Where a picture goes in a slot without changing its proportions. fill: cover the slot and crop the
        /// overflow (keeps the top of tall ones); otherwise the whole picture is shown.
        public static Rect Place(float texAspect, Rect slot, bool fill, out Rect uv)
        {
            uv = new Rect(0, 0, 1, 1);
            float k = texAspect / (slot.width / slot.height);   // > 1: picture is wider than the slot
            if (fill)
            {
                if (k >= 1f) uv = new Rect((1f - 1f / k) / 2f, 0, 1f / k, 1);
                else uv = new Rect(0, 1f - k, 1, k);
                return slot;
            }
            float w = k >= 1f ? slot.width : slot.height * texAspect, h = k >= 1f ? slot.width / texAspect : slot.height;
            return new Rect(slot.center.x - w / 2f, slot.center.y - h / 2f, w, h);
        }

        public static void Draw(Texture tex, Rect slot, bool fill)
        {
            var r = Place((float)tex.width / tex.height, slot, fill, out var uv);
            GUI.DrawTextureWithTexCoords(r, tex, uv);
        }
    }
}
