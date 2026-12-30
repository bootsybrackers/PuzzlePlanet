using Microsoft.AspNetCore.Authorization;
using Microsoft.AspNetCore.Mvc;
using webapi.Auth;
using webapi.Models;
using webapi.Services;

namespace webapi.Controllers
{
    [Route("api/[controller]")]
    [ApiController]
    [Authorize]
    public class TrackingController : ControllerBase
    {
        private readonly IEventService _eventService;
        private readonly ILogger<TrackingController> _logger;

        public TrackingController(IEventService eventService, ILogger<TrackingController> logger)
        {
            _eventService = eventService;
            _logger = logger;
        }

        [HttpPost("batch")]
        public async Task<ActionResult> PostBatch(BatchEventsRequest request)
        {
            if (string.IsNullOrEmpty(request.DeviceId))
                return BadRequest("DeviceId is required");
            // The user id comes from the token, not the body.
            string userId = User.UserId();
            _logger.LogInformation("Tracking batch — userId={UserId}, count={Count}",
                userId, request.Events.Count);

            await _eventService.RecordEventsAsync(request.DeviceId, userId, request.Events);

            _logger.LogInformation("Tracking batch OK — inserted {Count} events", request.Events.Count);
            return Ok(new { inserted = request.Events.Count });
        }
    }
}
