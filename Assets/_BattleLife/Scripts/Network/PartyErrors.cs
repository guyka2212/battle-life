using System;
using Unity.Services.Multiplayer;

namespace BattleLife.Network
{
    /// <summary>Party problems in words a player can act on. The technical text only goes to the log.</summary>
    public static class PartyErrors
    {
        public const string WrongCode = "That code doesn't look right. Check it with the host and try again.";
        public const string NoParty = "No party has that code. The host may have closed it, or a letter is wrong.";

        /// Message for a code that can't be a party code, or null when it is worth asking the server.
        public static string BadCode(string code)
        {
            if (string.IsNullOrEmpty(code)) return "Type the party code your friend sent you.";
            foreach (char c in code)
                if (!(c is >= 'A' and <= 'Z' or >= '0' and <= '9')) return WrongCode;
            return null;
        }

        public static string Friendly(Exception e, bool joining)
        {
            var error = e is SessionException s ? s.Error : SessionError.Unknown;
            string m = e?.Message ?? "";
            bool Says(string text) => m.IndexOf(text, StringComparison.OrdinalIgnoreCase) >= 0;
            if (joining)
            {
                if (error is SessionError.InvalidParameter or SessionError.InvalidSessionIdentifier || Says("invalid character") || Says("session code")) return WrongCode;
                if (error is SessionError.SessionNotFound or SessionError.SessionDeleted || Says("not found")) return NoParty;
                if (error == SessionError.Forbidden || Says("full")) return "That party is full or not open to you.";
            }
            if (error == SessionError.RateLimitExceeded || Says("rate limit") || Says("too many requests")) return "Too many tries. Wait a few seconds and try again.";
            return joining ? "Couldn't join the party. Check your internet connection and try again."
                           : "Couldn't create a party. Check your internet connection and try again.";
        }
    }
}
