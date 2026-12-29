using BattleLife.Core;
using BattleLife.Network;
using NUnit.Framework;
using UnityEngine;

namespace BattleLife.Tests
{
    /// qa #9: the winning kill of Battle for Life ends the match inside TakeDamage (Died). The kill and the damage
    /// must already be on the attacker's Combatant then, so the end screen and EndBattleMatch get the full count.
    public class KillCreditTests
    {
        GameObject _a, _t;
        [TearDown] public void Down() { Object.DestroyImmediate(_a); Object.DestroyImmediate(_t); }

        [Test]
        public void KillIsCounted_BeforeDiedHandlersRun()
        {
            _a = new GameObject("attacker"); var c = _a.AddComponent<Combatant>(); c.team = 1;
            _t = new GameObject("target"); _t.AddComponent<Combatant>().team = 2;
            var h = _t.AddComponent<Health>(); h.ResetHealth(50f);
            int killsSeenAtDeath = -1; float dmgSeenAtDeath = -1f;
            h.Died += _ => { killsSeenAtDeath = c.kills; dmgSeenAtDeath = c.damageDealt; };

            DamageRouter.ApplyLocal(h, 30f, _a);
            Assert.AreEqual(0, c.kills); Assert.AreEqual(30f, c.damageDealt, 1e-4f);
            DamageRouter.ApplyLocal(h, 80f, _a);   // overkill: only the 20 left counts
            Assert.AreEqual(1, killsSeenAtDeath, "the kill is there when the match-ending Died runs");
            Assert.AreEqual(50f, dmgSeenAtDeath, 1e-4f);
            Assert.AreEqual(1, c.kills, "counted once");
            DamageRouter.ApplyLocal(h, 10f, _a);   // dead: nothing more
            Assert.AreEqual(1, c.kills); Assert.AreEqual(50f, c.damageDealt, 1e-4f);
        }

        [Test]
        public void TeamMates_AreNotCredited()
        {
            _a = new GameObject("attacker"); var c = _a.AddComponent<Combatant>(); c.team = 1;
            _t = new GameObject("mate"); _t.AddComponent<Combatant>().team = 1;
            var h = _t.AddComponent<Health>(); h.ResetHealth(50f);
            DamageRouter.ApplyLocal(h, 80f, _a);
            Assert.AreEqual(0, c.kills); Assert.AreEqual(0f, c.damageDealt);
        }
    }
}
