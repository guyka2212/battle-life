namespace BattleLife.Network
{
    public enum GameMode { Zombies, BattleForLife }

    /// <summary>What the next match is. Set in the main menu, read by the arenas.</summary>
    public static class MatchConfig
    {
        public static GameMode Mode = GameMode.Zombies;
        public static int TeamSize = 1;          // Battle for Life: 1 solo, 2 duos, 4 squads
        public static int TotalPlayers = 16;     // Battle for Life: humans + bots
        public static int Seed = 42;

        public static string SceneFor(GameMode m) => m == GameMode.Zombies ? "Zombies_Graybox" : "BattleForLife_Graybox";
    }
}
