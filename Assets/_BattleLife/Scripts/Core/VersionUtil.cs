using System;

namespace BattleLife.Core
{
    public static class VersionUtil
    {
        /// Parses "v1.2.3", "1.2", "1.2.3-beta" into comparable numbers.
        public static int[] Parse(string v)
        {
            if (string.IsNullOrWhiteSpace(v)) return new[] { 0, 0, 0 };
            v = v.Trim().TrimStart('v', 'V');
            int dash = v.IndexOfAny(new[] { '-', '+', ' ' });
            if (dash >= 0) v = v.Substring(0, dash);
            var parts = v.Split('.');
            var result = new int[Math.Max(3, parts.Length)];
            for (int i = 0; i < parts.Length; i++) int.TryParse(parts[i], out result[i]);
            return result;
        }

        /// True when <paramref name="remote"/> is a higher version than <paramref name="local"/>.
        public static bool IsNewer(string remote, string local)
        {
            var r = Parse(remote); var l = Parse(local);
            int n = Math.Max(r.Length, l.Length);
            for (int i = 0; i < n; i++)
            {
                int a = i < r.Length ? r[i] : 0, b = i < l.Length ? l[i] : 0;
                if (a != b) return a > b;
            }
            return false;
        }
    }
}
