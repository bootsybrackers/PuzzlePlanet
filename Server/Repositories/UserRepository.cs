using Microsoft.Extensions.Options;
using MongoDB.Driver;
using webapi.Configurations;
using webapi.Models;

namespace webapi.Repositories
{
    public class UserRepository : IUserRepository
    {
        private readonly IMongoCollection<User> _collection;
        private readonly ILogger<UserRepository> _logger;

        public UserRepository(IMongoClient mongoClient, IOptions<MongoDbSettings> settings, ILogger<UserRepository> logger)
        {
            var db = mongoClient.GetDatabase(settings.Value.DatabaseName);
            _collection = db.GetCollection<User>(settings.Value.UsersCollection);
            _logger = logger;
            EnsureTokenIndex();
        }

        private static bool _indexEnsured;

        // Token lookups happen on every request; a sparse unique index keeps them fast and makes
        // a duplicate hash impossible. Created once per process (a no-op if it already exists).
        private void EnsureTokenIndex()
        {
            if (_indexEnsured) return;
            var keys = Builders<User>.IndexKeys.Ascending(u => u.TokenHash);
            _collection.Indexes.CreateOne(new CreateIndexModel<User>(keys,
                new CreateIndexOptions { Unique = true, Sparse = true, Name = "TokenHash" }));
            _indexEnsured = true;
        }

        public async Task<User?> GetByTokenHashAsync(string tokenHash)
        {
            return await _collection.Find(u => u.TokenHash == tokenHash).FirstOrDefaultAsync();
        }

        public async Task<bool> ClaimTokenAsync(string userId, string tokenHash)
        {
            var filter = Builders<User>.Filter.Eq(u => u.UserId, userId) &
                         Builders<User>.Filter.Eq(u => u.TokenHash, null);
            var result = await _collection.UpdateOneAsync(filter, Builders<User>.Update.Set(u => u.TokenHash, tokenHash));
            return result.ModifiedCount == 1;
        }

        public async Task<User?> GetByUserIdAsync(string userId)
        {
            return await _collection.Find(u => u.UserId == userId).FirstOrDefaultAsync();
        }

        public async Task<User> CreateAsync(User user)
        {
            await _collection.InsertOneAsync(user);
            _logger.LogDebug("Created user {UserId} for device {DeviceId}", user.UserId, user.DeviceId);
            return user;
        }

        public async Task<User?> UpdateProgressionIfFartherAsync(string userId, int lastBeatenLevel, int coins, int streak)
        {
            // One atomic update: the level condition is part of the filter, so two syncs racing
            // each other can never let the lower progression overwrite the higher.
            var filter = Builders<User>.Filter.Eq(u => u.UserId, userId) &
                         Builders<User>.Filter.Lte(u => u.LastBeatenLevel, lastBeatenLevel);
            var update = Builders<User>.Update
                .Set(u => u.LastBeatenLevel, lastBeatenLevel)
                .Set(u => u.Coins, coins)
                .Set(u => u.Streak, streak)
                .Set(u => u.LastSyncedAt, DateTime.UtcNow);
            var updated = await _collection.FindOneAndUpdateAsync(filter, update,
                new FindOneAndUpdateOptions<User> { ReturnDocument = ReturnDocument.After });
            if (updated != null)
            {
                _logger.LogInformation("Progression stored for user {UserId} — level={Level}, coins={Coins}, streak={Streak}",
                    userId, lastBeatenLevel, coins, streak);
                return updated;
            }

            var stored = await GetByUserIdAsync(userId);
            if (stored != null)
                _logger.LogInformation("Progression kept for user {UserId} — stored level {Stored} is farther than {Incoming}",
                    userId, stored.LastBeatenLevel, lastBeatenLevel);
            return stored;
        }
    }
}
