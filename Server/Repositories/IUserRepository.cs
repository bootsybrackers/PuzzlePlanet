using webapi.Models;

namespace webapi.Repositories
{
    public interface IUserRepository
    {
        Task<User?> GetByUserIdAsync(string userId);
        Task<User?> GetByTokenHashAsync(string tokenHash);
        /// <summary>Sets the token hash only if the user has none yet; false if one was already set.</summary>
        Task<bool> ClaimTokenAsync(string userId, string tokenHash);
        Task<User> CreateAsync(User user);
        /// <summary>
        /// Stores the progression only if it has come at least as far as the stored one
        /// (lastBeatenLevel &gt;= stored; a tie takes the incoming, the device's latest). Returns
        /// the user as stored afterwards, so the caller sees which copy won. Null if unknown.
        /// </summary>
        Task<User?> UpdateProgressionIfFartherAsync(string userId, int lastBeatenLevel, int coins, int streak);
    }
}
