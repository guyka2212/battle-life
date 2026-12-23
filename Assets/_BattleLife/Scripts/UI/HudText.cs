using System;
using System.Collections.Generic;
using UnityEngine;

namespace BattleLife.UI
{
    /// HUD text that is rebuilt only when its value changes, so a frame with nothing new allocates nothing
    /// (QA 2026-12-22: the HUD made most of the 6-16 KB of garbage per frame). The maker must not capture
    /// anything (a static lambda), or it allocates on each call.
    public sealed class TextCache
    {
        int _key;
        string _text;

        public string Get(int key, Func<int, string> make)
        {
            if (_text == null || key != _key) { _key = key; _text = make(key); }
            return _text;
        }

        /// For text derived from another string (a weapon name): rebuilt when that string changes.
        object _src;
        public string Get(string src, Func<string, string> make)
        {
            if (_text == null || !ReferenceEquals(src, _src)) { _src = src; _text = make(src); }
            return _text;
        }
    }

    /// Variants of UiStyle's styles (another alignment or size), made once instead of on every draw.
    public static class HudStyles
    {
        static readonly Dictionary<(GUIStyle, TextAnchor, int), GUIStyle> _cache = new();

        public static GUIStyle Derive(GUIStyle src, TextAnchor alignment, int fontSize = 0)
        {
            var key = (src, alignment, fontSize);
            if (_cache.TryGetValue(key, out var s) && s != null) return s;
            s = new GUIStyle(src) { alignment = alignment };
            if (fontSize > 0) s.fontSize = fontSize;
            _cache[key] = s;
            return s;
        }

        public static int CacheCount => _cache.Count;
    }

    /// The characters the HUD puts into the font atlas before play. A glyph first seen mid-match makes TextCore
    /// rebuild the font's kerning records: the kill feed's ">" cost ~3.5 MB of garbage on the first kill.
    public static class HudGlyphs
    {
        /// Every printable ASCII character (space to '~').
        public static readonly string Warm = Build();

        static string Build()
        {
            var c = new char[126 - 32 + 1];
            for (int i = 0; i < c.Length; i++) c[i] = (char)(32 + i);
            return new string(c);
        }
    }
}
