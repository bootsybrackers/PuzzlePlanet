using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using webapi.Auth;
using webapi.Services;

namespace webapi.Controllers
{
    /// <summary>
    /// Players have no account: install issues a device token, and every other call is
    /// authenticated by it (Authorization: Bearer). The user id always comes from the token.
    /// </summary>
    [Route("api/[controller]")]
    [ApiController]
    [Authorize]
    public class UsersController : ControllerBase
    {
        private readonly IUserService _userService;
        private readonly IConfiguration _config;
        private readonly ILogger<UsersController> _logger;

        public UsersController(IUserService userService, IConfiguration config, ILogger<UsersController> logger)
        {
            _userService = userService;
            _config = config;
            _logger = logger;
        }

        [HttpPost("install")]
        [AllowAnonymous]
        public async Task<ActionResult> Install([FromBody] InstallRequest request)
        {
            if (string.IsNullOrEmpty(request.DeviceId))
                return BadRequest("DeviceId is required");

            _logger.LogInformation("Install — deviceId={DeviceId}", request.DeviceId);
            var user = await _userService.InstallAsync(request.DeviceId);
            _logger.LogInformation("Install OK — userId={UserId}", user.UserId);
            return Ok(user);
        }

        /// <summary>
        /// With a token: returns the player's progression. Without one: a player from before
        /// tokens sends their user id once and gets their token (while Auth:AllowLegacyClaim is
        /// on, the default). A user id that already has a token is refused.
        /// </summary>
        [HttpPost("login")]
        [AllowAnonymous]
        public async Task<ActionResult> Login([FromBody] LoginRequest? request)
        {
            if (User.Identity?.IsAuthenticated == true)
            {
                var user = await _userService.LoginAsync(User.UserId());
                if (user == null) return Unauthorized();
                _logger.LogInformation("Login OK — userId={UserId}, level={Level}", user.UserId, user.LastBeatenLevel);
                return Ok(user);
            }

            if (Request.Headers.Authorization.Count > 0)
                return Unauthorized(); // a token was sent but did not match

            if (!_config.GetValue("Auth:AllowLegacyClaim", true) || string.IsNullOrEmpty(request?.UserId))
                return Unauthorized();

            var claimed = await _userService.ClaimLegacyAsync(request.UserId);
            if (claimed == null)
            {
                _logger.LogWarning("Legacy login — userId={UserId} not found", request.UserId);
                return NotFound();
            }
            if (claimed.Token == null)
            {
                _logger.LogWarning("Legacy login refused — userId={UserId} already has a token", request.UserId);
                return Unauthorized();
            }
            _logger.LogInformation("Legacy login — issued token for userId={UserId}", claimed.UserId);
            return Ok(claimed);
        }

        [HttpPost("sync")]
        public async Task<ActionResult> Sync([FromBody] SyncRequest request)
        {
            string userId = User.UserId();
            _logger.LogInformation("Sync — userId={UserId}, level={Level}, coins={Coins}, streak={Streak}",
                userId, request.LastBeatenLevel, request.Coins, request.Streak);

            var user = await _userService.SyncProgressionAsync(userId, request.LastBeatenLevel, request.Coins, request.Streak);
            if (user == null) return Unauthorized();
            _logger.LogInformation("Sync OK — userId={UserId}", user.UserId);
            return Ok(user);
        }
    }

    public class InstallRequest
    {
        public string DeviceId { get; set; } = null!;
    }

    public class LoginRequest
    {
        public string? UserId { get; set; }
    }

    /// <summary>The user id is taken from the token; a userId field in the body is ignored.</summary>
    public class SyncRequest
    {
        public int LastBeatenLevel { get; set; }
        public int Coins { get; set; }
        public int Streak { get; set; }
    }
}
