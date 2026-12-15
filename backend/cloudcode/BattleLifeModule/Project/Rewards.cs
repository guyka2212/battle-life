namespace BattleLife.CloudCode;

/// <summary>All reward maths lives on the server so clients cannot inflate payouts.</summary>
public static class Rewards
{
    public const int MaxZombieStage = 200;
    public const int MaxKillsPerMatch = 500;

    /// Money paid when the player presses STOP (or dies) in Zombies.
    public static long ZombiesMoney(int stage, int kills)
    {
        stage = Math.Clamp(stage, 0, MaxZombieStage);
        kills = Math.Clamp(kills, 0, MaxKillsPerMatch);
        return 50L * stage + 10L * stage * stage + 5L * kills;
    }

    /// Fight Pass XP for a Battle for Life match.
    /// placement 1 = winner. playersLeft = players alive when this player died/left.
    public static long BattleXp(int placement, int totalPlayers, int kills, int playersLeft)
    {
        totalPlayers = Math.Clamp(totalPlayers, 1, 200);
        placement = Math.Clamp(placement, 1, totalPlayers);
        kills = Math.Clamp(kills, 0, MaxKillsPerMatch);
        playersLeft = Math.Clamp(playersLeft, 0, totalPlayers);

        double survived = totalPlayers <= 1 ? 1 : (double)(totalPlayers - placement) / (totalPlayers - 1);
        long xp = 100;                              // participation
        xp += (long)(survived * 1000);              // how high you placed
        xp += 75L * kills;                          // kills
        xp += (long)(300 * (1.0 - (double)playersLeft / totalPlayers)); // how few were left when you went out
        if (placement == 1) xp += 1000;             // victory
        else if (placement <= 3) xp += 400;
        else if (placement <= 10) xp += 150;
        return xp;
    }
}
