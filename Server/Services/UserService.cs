using webapi.Auth;
using webapi.Models;
using webapi.Repositories;

namespace webapi.Services
{
    public class UserService : IUserService
    {
        private readonly IUserRepository _userRepository;
        private readonly IEventService _eventService;

        public UserService(IUserRepository userRepository, IEventService eventService)
        {
            _userRepository = userRepository;
            _eventService = eventService;
        }

        public async Task<UserResponse> InstallAsync(string deviceId)
        {
            string token = DeviceToken.Create();
            var user = new User
            {
                UserId = Guid.NewGuid().ToString(),
                DeviceId = deviceId,
                TokenHash = DeviceToken.Hash(token),
                CreatedAt = DateTime.UtcNow,
                LastSyncedAt = DateTime.UtcNow
            };
            await _userRepository.CreateAsync(user);
            await _eventService.RecordEventAsync(deviceId, user.UserId, "app_install");
            return UserResponse.From(user, token);
        }

        public async Task<UserResponse?> LoginAsync(string userId)
        {
            var user = await _userRepository.GetByUserIdAsync(userId);
            if (user == null) return null;
            await _eventService.RecordEventAsync(user.DeviceId, userId, "app_start");
            return UserResponse.From(user);
        }

        public async Task<UserResponse?> ClaimLegacyAsync(string userId)
        {
            var user = await _userRepository.GetByUserIdAsync(userId);
            if (user == null) return null;
            if (user.TokenHash != null) return UserResponse.From(user);

            string token = DeviceToken.Create();
            if (!await _userRepository.ClaimTokenAsync(userId, DeviceToken.Hash(token)))
                return UserResponse.From(user); // claimed by a concurrent request
            await _eventService.RecordEventAsync(user.DeviceId, userId, "app_start");
            return UserResponse.From(user, token);
        }

        public async Task<UserResponse?> SyncProgressionAsync(string userId, int lastBeatenLevel, int coins, int streak)
        {
            var user = await _userRepository.UpdateProgressionIfFartherAsync(userId, lastBeatenLevel, coins, streak);
            return user == null ? null : UserResponse.From(user);
        }
    }
}
