using System.Collections.Generic;
using BattleLife.Network;
using UnityEngine;

namespace BattleLife.Characters
{
    /// <summary>Team colours in team modes (Battle for Life duos / squads): your team blue, everyone else red,
    /// painted onto md's armour plates and accent lights through the team mask.</summary>
    public static class TeamColors
    {
        /// md's reference colours (linear), README_TeamMask.md.
        public static readonly Color Friendly = new(0.05f, 0.28f, 1f), Enemy = new(1f, 0.06f, 0.04f);
        /// The local player's team (set when the local player is built).
        public static int LocalTeam;

        public static bool TeamMode => IsTeamMode(MatchConfig.Mode, MatchConfig.TeamSize);
        public static bool IsTeamMode(GameMode mode, int teamSize) => mode == GameMode.BattleForLife && teamSize > 1;

        /// The tint for a character on `team`, or null when the mode has no teams (skins show as they are).
        public static Color? For(int team) => For(TeamMode, team, LocalTeam);
        public static Color? For(bool teamMode, int team, int localTeam) => !teamMode ? null : team == localTeam ? Friendly : Enemy;
    }

    /// <summary>Material variants with the team colour baked into the albedo and emission maps
    /// (GPU blit through Hidden/BattleLife/TeamTint, cached per material and colour).</summary>
    public static class TeamTint
    {
        static readonly Dictionary<(Material, Color), Material> Cache = new();
        static Material _blit;

        /// CPU copy of the shader formula (README_TeamMask.md), for tests and tools.
        public static Color TintAlbedo(Color albedo, float maskR, Color team)
        {
            float lum = 0.2126f * albedo.r + 0.7152f * albedo.g + 0.0722f * albedo.b;
            var t = team * Mathf.Max(lum * 2.2f, 0.12f);
            var c = Color.Lerp(albedo, t, maskR);
            c.a = albedo.a;
            return c;
        }

        public static Color TintEmission(Color emission, float maskG, Color team)
        {
            float lum = 0.2126f * emission.r + 0.7152f * emission.g + 0.0722f * emission.b;
            var c = Color.Lerp(emission, team * lum * 1.6f, maskG);
            c.a = emission.a;
            return c;
        }

        /// `source` with the team colour, or `source` itself when there is no mask / colour / blit shader.
        public static Material Variant(Material source, Texture mask, Color? team)
        {
            if (!source || !mask || team == null) return source;
            var key = (source, team.Value);
            if (Cache.TryGetValue(key, out var m) && m) return m;
            if (!_blit)
            {
                var sh = Resources.Load<Shader>("Shaders/TeamTint");
                if (!sh || !sh.isSupported) return source;
                _blit = new Material(sh) { hideFlags = HideFlags.HideAndDontSave };
            }
            m = new Material(source) { name = source.name + "_Team" };
            Bake(m, "_BaseColorMap", mask, team.Value, 0f);
            Bake(m, "_EmissiveColorMap", mask, team.Value, 1f);
            Cache[key] = m;
            return m;
        }

        static void Bake(Material m, string prop, Texture mask, Color team, float mode)
        {
            if (!m.HasProperty(prop) || m.GetTexture(prop) is not Texture src) return;
            var rt = new RenderTexture(src.width, src.height, 0, RenderTextureFormat.ARGB32, RenderTextureReadWrite.sRGB)
            {
                name = src.name + "_Team", useMipMap = true, autoGenerateMips = true, wrapMode = TextureWrapMode.Repeat,
                anisoLevel = 4, hideFlags = HideFlags.HideAndDontSave,
            };
            rt.Create();
            _blit.SetTexture("_MaskTex", mask);
            _blit.SetColor("_TeamColor", team);
            _blit.SetFloat("_Mode", mode);
            Graphics.Blit(src, rt, _blit);
            m.SetTexture(prop, rt);
        }
    }
}
