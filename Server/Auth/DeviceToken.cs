using System.Security.Cryptography;
using System.Text;

namespace webapi.Auth
{
    /// <summary>
    /// The per-install secret that authenticates a player without an account: issued once by the
    /// server, kept on the device, sent as "Authorization: Bearer &lt;token&gt;". Only its SHA-256
    /// hash is stored, so a database leak does not hand out working tokens.
    /// </summary>
    public static class DeviceToken
    {
        public static string Create()
        {
            var bytes = RandomNumberGenerator.GetBytes(32);
            return Convert.ToBase64String(bytes).TrimEnd('=').Replace('+', '-').Replace('/', '_');
        }

        public static string Hash(string token)
        {
            var hash = SHA256.HashData(Encoding.UTF8.GetBytes(token));
            return Convert.ToHexString(hash);
        }
    }
}
