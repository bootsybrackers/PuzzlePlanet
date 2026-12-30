using System.Security.Claims;
using System.Text.Encodings.Web;
using Microsoft.AspNetCore.Authentication;
using Microsoft.Extensions.Options;
using webapi.Repositories;

namespace webapi.Auth
{
    /// <summary>
    /// Authenticates "Authorization: Bearer &lt;device token&gt;" by looking up the user whose
    /// stored token hash matches. The user id comes from that lookup (claim NameIdentifier),
    /// never from the request body.
    /// </summary>
    public class DeviceTokenAuthenticationHandler : AuthenticationHandler<AuthenticationSchemeOptions>
    {
        public const string SchemeName = "DeviceToken";
        private readonly IUserRepository _users;

        public DeviceTokenAuthenticationHandler(
            IOptionsMonitor<AuthenticationSchemeOptions> options,
            ILoggerFactory logger,
            UrlEncoder encoder,
            IUserRepository users)
            : base(options, logger, encoder)
        {
            _users = users;
        }

        protected override async Task<AuthenticateResult> HandleAuthenticateAsync()
        {
            string? header = Request.Headers.Authorization;
            if (string.IsNullOrEmpty(header) || !header.StartsWith("Bearer ", StringComparison.OrdinalIgnoreCase))
                return AuthenticateResult.NoResult();

            string token = header["Bearer ".Length..].Trim();
            if (token.Length == 0)
                return AuthenticateResult.Fail("Empty token");

            var user = await _users.GetByTokenHashAsync(DeviceToken.Hash(token));
            if (user == null)
                return AuthenticateResult.Fail("Unknown token");

            var identity = new ClaimsIdentity(new[] { new Claim(ClaimTypes.NameIdentifier, user.UserId) }, SchemeName);
            return AuthenticateResult.Success(new AuthenticationTicket(new ClaimsPrincipal(identity), SchemeName));
        }
    }

    public static class ClaimsPrincipalExtensions
    {
        public static string UserId(this ClaimsPrincipal principal) =>
            principal.FindFirstValue(ClaimTypes.NameIdentifier)!;
    }
}
