using webapi.Models;

namespace webapi.Services
{
    public interface IUserService
    {
        /// <summary>Creates a user and its device token; the token is returned once, here.</summary>
        Task<UserResponse> InstallAsync(string deviceId);
        /// <summary>The authenticated user's progression (records app_start).</summary>
        Task<UserResponse?> LoginAsync(string userId);
        /// <summary>
        /// A player from before tokens logging in with only their user id: issues their token if
        /// they have none yet. Null if unknown; Token null if a token was already claimed.
        /// </summary>
        Task<UserResponse?> ClaimLegacyAsync(string userId);
        /// <summary>Keeps whichever progression has come farthest; returns the one that won.</summary>
        Task<UserResponse?> SyncProgressionAsync(string userId, int lastBeatenLevel, int coins, int streak);
    }
}
