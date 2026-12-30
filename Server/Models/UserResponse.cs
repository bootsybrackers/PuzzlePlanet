namespace webapi.Models
{
    /// <summary>
    /// What the API returns for a user: progression only (no device id or token hash). Token is
    /// set only when the server has just issued one (install, or a legacy player's first login).
    /// </summary>
    public class UserResponse
    {
        public string UserId { get; set; } = null!;
        public int LastBeatenLevel { get; set; }
        public int Coins { get; set; }
        public int Streak { get; set; }
        public string? Token { get; set; }

        public static UserResponse From(User user, string? token = null) => new()
        {
            UserId = user.UserId,
            LastBeatenLevel = user.LastBeatenLevel,
            Coins = user.Coins,
            Streak = user.Streak,
            Token = token
        };
    }
}
