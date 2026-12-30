using MongoDB.Bson;
using MongoDB.Bson.Serialization.Attributes;

namespace webapi.Models
{
    public class User
    {
        [BsonId]
        [BsonRepresentation(BsonType.String)]
        public string UserId { get; set; } = null!;

        public string DeviceId { get; set; } = null!;

        // SHA-256 of the device token (Auth/DeviceToken). Null for players from before tokens,
        // until their first login claims one.
        [BsonIgnoreIfNull]
        public string? TokenHash { get; set; }

        public int LastBeatenLevel { get; set; }
        public int Coins { get; set; }
        public int Streak { get; set; }

        public DateTime LastSyncedAt { get; set; }
        public DateTime CreatedAt { get; set; }
    }
}
