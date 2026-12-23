using System;
using System.Collections.Generic;
using System.Linq;
using BattleLife.Backend;
using BattleLife.Network;
using BattleLife.UI;
using BattleLife.Weapons;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    public class ShopPreviewTests
    {
        const float Fov = 28f;

        /// Every corner of the model at every yaw projects inside the picture at the fitted distance.
        static void AssertFramed(Vector3 ext, float aspect, float pitch)
        {
            float d = PreviewFraming.Distance(ext, Fov, aspect, pitch);
            var back = Quaternion.Euler(-pitch, 0, 0) * Vector3.forward;
            var view = Quaternion.Inverse(Quaternion.LookRotation(-back));
            float tan = Mathf.Tan(Fov * 0.5f * Mathf.Deg2Rad), fill = 0f;
            for (int yaw = 0; yaw < 360; yaw += 5)
                for (int i = 0; i < 8; i++)
                {
                    var c = Vector3.Scale(ext, new Vector3((i & 1) * 2 - 1, (i & 2) - 1, (i & 4) / 2 - 1));
                    var p = view * (Quaternion.Euler(0, yaw, 0) * c - back * d);
                    Assert.Greater(p.z, PreviewFraming.Near, "behind the near plane");
                    float x = Mathf.Abs(p.x / (p.z * tan * aspect)), y = Mathf.Abs(p.y / (p.z * tan));
                    Assert.LessOrEqual(Mathf.Max(x, y), 1f, $"{ext} aspect {aspect} pitch {pitch} yaw {yaw} leaves the picture");
                    fill = Mathf.Max(fill, Mathf.Max(x, y));
                }
            Assert.Greater(fill, 0.55f, $"{ext} is too small in the picture");
        }

        [Test] public void Framing_FitsAnyShape_AtEveryYaw([Values(1f, 1.6f, 2.1f)] float aspect, [Values(-12f, 0f, 9f, 32f, 60f)] float pitch)
        {
            AssertFramed(new Vector3(0.02f, 0.09f, 0.12f), aspect, pitch);   // pistol
            AssertFramed(new Vector3(0.05f, 0.15f, 0.64f), aspect, pitch);   // sniper
            AssertFramed(new Vector3(0.45f, 1f, 0.4f), aspect, pitch);       // soldier
            AssertFramed(new Vector3(0.8f, 0.01f, 0.8f), aspect, pitch);     // ring
        }

        [Test] public void Framing_ScalesWithTheModel_SoAnFbxSwapNeedsNoNumbers()
        {
            var e = new Vector3(0.05f, 0.15f, 0.6f);
            Assert.AreEqual(PreviewFraming.Distance(e, Fov, 1.6f, 9f) * 3f, PreviewFraming.Distance(e * 3f, Fov, 1.6f, 9f), 1e-3f);
        }

        [Test] public void Zoom_StaysInsideItsLimits_AndOutOfTheModel()
        {
            var t = new Turntable();
            t.Reset(0, 0);
            for (int i = 0; i < 200; i++) t.Scroll(-3);
            Assert.AreEqual(PreviewFraming.MinZoom, t.Zoom, 1e-4f);
            foreach (var e in new[] { new Vector3(0.05f, 0.15f, 0.64f), new Vector3(0.45f, 1f, 0.4f) })
                Assert.Greater(PreviewFraming.Zoomed(PreviewFraming.Distance(e, Fov, 1.6f, 0), t.Zoom, e), PreviewFraming.Sweep(e) + PreviewFraming.Near);
            for (int i = 0; i < 200; i++) t.Scroll(3);
            Assert.AreEqual(PreviewFraming.MaxZoom, t.Zoom, 1e-4f);
        }

        [Test] public void Turntable_TurnsAlone_StopsForADrag_AndResets()
        {
            var t = new Turntable();
            t.Reset(10, 5);
            t.Tick(1f);
            Assert.AreEqual(10 + Turntable.TurnSpeed, t.Yaw, 1e-3f);
            t.Drag(new Vector2(100, 1000));
            Assert.AreEqual(Turntable.MaxPitch, t.Pitch, 1e-3f);
            float yaw = t.Yaw;
            t.Tick(0.5f);
            Assert.AreEqual(yaw, t.Yaw, 1e-3f, "holds still right after a drag");
            t.Scroll(-3); t.Reset(10, 5);
            Assert.AreEqual((10f, 5f, 1f), (t.Yaw, t.Pitch, t.Zoom));
        }

        [Test] public void EveryCatalogueItem_HasTheRightSubject()
        {
            foreach (var i in PreviewStore.Catalog)
            {
                var s = PreviewSubject.For(i.Kind, i.Id);
                var want = i.Kind switch
                {
                    "weapon" or "weapon_skin" => PreviewKind.Weapon, "character_skin" => PreviewKind.Character,
                    "teleport_effect" => PreviewKind.Teleport, _ => PreviewKind.Picture,
                };
                Assert.AreEqual(want, s.Kind, i.Id);
                if (i.Kind == "weapon") Assert.AreEqual((i.Id, (string)null), (s.WeaponId, s.SkinItem), i.Id);
                if (i.Kind == "weapon_skin") Assert.AreEqual((i.WeaponId, i.Id), (s.WeaponId, s.SkinItem), i.Id + " on its own gun");
            }
            Assert.AreEqual(PreviewKind.Picture, PreviewSubject.For("weapon", "wpn_unknown").Kind, "no model: fall back to a picture");
        }

        [Test] public void GunStats_ComeFromTheWeaponCatalogue()
        {
            foreach (var w in WeaponCatalog.All)
            {
                var s = GunStat.For(w.id);
                Assert.AreEqual(3, s.Length);
                StringAssert.StartsWith(w.damage.ToString("0.#", System.Globalization.CultureInfo.InvariantCulture), s[0].Value);
                Assert.AreEqual(w.pellets > 1, s[0].Value.Contains("x " + w.pellets), w.id);
                Assert.AreEqual(w.roundsPerMinute + " RPM", s[1].Value);
                Assert.AreEqual(w.magazine.ToString(), s[2].Value);
                foreach (var g in s) Assert.That(g.Fill, Is.GreaterThan(0f).And.LessThanOrEqualTo(1f));
            }
            Assert.IsEmpty(GunStat.For("skin_char_recruit"));
        }

        [Test] public void MeasureBounds_FollowsTheRealMesh()
        {
            var root = new GameObject("m");
            try
            {
                var c = GameObject.CreatePrimitive(PrimitiveType.Cube);
                c.transform.SetParent(root.transform, false);
                c.transform.localScale = new Vector3(2, 1, 4);
                c.transform.localPosition = new Vector3(0, 3, 0);
                var b = ItemPreviewStage.MeasureBounds(root);
                Assert.Less((b.size - new Vector3(2, 1, 4)).magnitude, 1e-4f);
                Assert.Less((b.center - new Vector3(0, 3, 0)).magnitude, 1e-4f);
            }
            finally { UnityEngine.Object.DestroyImmediate(root); }
        }

        // ---------------------------------------------------------------- buying

        static ShopItem Item(long price = 2500) => new() { Id = "wpn_ar_vanguard", Kind = "weapon", Name = "Vanguard AR", Rarity = "rare", Price = price };
        static Profile Player(long money, params string[] owned) => new() { Money = money, OwnedItemIds = owned.ToList(), ClaimedTiers = new List<int>(), EquippedSkin = "skin_char_recruit" };

        [Test] public void Confirm_ShowsPriceAndBalanceAfter()
        {
            var c = new BuyConfirm();
            Assert.IsTrue(c.Ask(Item(), Player(4000), 0));
            Assert.AreEqual($"Buy Vanguard AR for ${2500:N0}?", c.Question);
            Assert.AreEqual(1500, c.After);
            StringAssert.Contains(1500.ToString("N0"), c.AfterText);
        }

        [Test] public void Confirm_BuysOnce_HoweverOftenItIsClicked()
        {
            var c = new BuyConfirm();
            c.Ask(Item(), Player(9000), 10f);
            Assert.IsFalse(c.Confirm(10.1f, out _), "second half of a double click on the price");
            int sent = 0;
            for (int i = 0; i < 5; i++) if (c.Confirm(11f + i * 0.01f, out var id)) { sent++; Assert.AreEqual("wpn_ar_vanguard", id); }
            Assert.AreEqual(1, sent);
            c.Cancel();
            Assert.IsTrue(c.Open, "a purchase already sent stays on screen");
            Assert.IsFalse(c.Ask(Item(), Player(9000), 12f), "no new question while one runs");
            c.Finish();
            Assert.IsFalse(c.Open || c.Running);
            Assert.IsFalse(c.Confirm(20f, out _), "nothing to confirm once finished");
        }

        [Test] public void Confirm_CancelBuysNothing_AndRefusesOwnedOrTooExpensive()
        {
            var c = new BuyConfirm();
            c.Ask(Item(), Player(4000), 0);
            c.Cancel();
            Assert.IsFalse(c.Confirm(5f, out _));
            Assert.IsFalse(c.Ask(Item(), Player(2499), 0), "too expensive");
            Assert.IsFalse(c.Ask(Item(), Player(4000, "wpn_ar_vanguard"), 0), "already owned");
        }

        [Test] public void Actions_ShopAndPass()
        {
            var i = Item();
            Assert.AreEqual(ItemAction.Buy, ItemActions.Resolve(i.Id, i.Kind, Player(2500), i, null, out _));
            Assert.AreEqual(ItemAction.CannotAfford, ItemActions.Resolve(i.Id, i.Kind, Player(2000), i, null, out var s));
            StringAssert.Contains("500", s);
            var t = new FightPassTier { Tier = 5, ItemId = "skin_char_neoncyan", Unlocked = false };
            Assert.AreEqual(ItemAction.None, ItemActions.Resolve(t.ItemId, "character_skin", Player(0), null, t, out s));
            StringAssert.Contains("LOCKED", s);
            t.Unlocked = true;
            Assert.AreEqual(ItemAction.Claim, ItemActions.Resolve(t.ItemId, "character_skin", Player(0), null, t, out _));
            Assert.AreEqual(ItemAction.EquipSkin, ItemActions.Resolve(t.ItemId, "character_skin", Player(0, t.ItemId), null, t, out _));
            Assert.AreEqual(ItemAction.None, ItemActions.Resolve("wpn_pistol_m9", "weapon", Player(0, "wpn_pistol_m9"), null, null, out s));
            Assert.AreEqual("ALWAYS CARRIED", s);
        }

        // ---------------------------------------------------------------- QA minors

        [Test] public void Pictures_KeepTheirProportions([Values(0.5f, 1f, 2f)] float tex)
        {
            foreach (var slot in new[] { new Rect(10, 20, 204, 250), new Rect(0, 0, 214, 80) })
            {
                var whole = UiPicture.Place(tex, slot, false, out var uv);
                Assert.AreEqual(tex, whole.width / whole.height, 1e-3f);
                Assert.AreEqual(new Rect(0, 0, 1, 1), uv);
                Assert.LessOrEqual(whole.width, slot.width + 1e-3f); Assert.LessOrEqual(whole.height, slot.height + 1e-3f);
                Assert.AreEqual(slot, UiPicture.Place(tex, slot, true, out uv));
                Assert.AreEqual(tex, slot.width / uv.width / (slot.height / uv.height), 1e-3f, "cropped, not stretched");
            }
        }

        [Test] public void ArmoryHeading_NeverOffersOneOfZero()
        {
            StringAssert.DoesNotContain("0", GameHud.UpgradeTitle(0));
            StringAssert.DoesNotContain("1 OF 1", GameHud.UpgradeTitle(1));
            Assert.AreEqual("CHOOSE 1 OF 3 UPGRADED WEAPONS", GameHud.UpgradeTitle(3));
        }

        [Test] public void PartyErrors_AreFriendly()
        {
            Assert.IsNull(PartyErrors.BadCode("7GHK2M"));
            Assert.IsNotNull(PartyErrors.BadCode(""));
            Assert.AreEqual(PartyErrors.WrongCode, PartyErrors.BadCode("AB 12"));
            var raw = new Exception("session code 'AB12CD' contains an invalid character at position 3");
            Assert.AreEqual(PartyErrors.WrongCode, PartyErrors.Friendly(raw, true));
            Assert.AreEqual(PartyErrors.NoParty, PartyErrors.Friendly(new Exception("lobby not found"), true));
            foreach (var joining in new[] { true, false })
                StringAssert.DoesNotContain("Relay", PartyErrors.Friendly(new Exception("Relay allocation 0x80 blew up"), joining));
        }
    }
}
