using System;
using System.Collections.Generic;
using System.Net;
using System.Net.Http;
using System.Text;
using System.Threading.Tasks;
using Newtonsoft.Json;
using PuzzleParty.Progressions;
using UnityEngine;

namespace PuzzleParty.Service
{
    public class BackendSyncService : IBackendSyncService
    {
        private static readonly string BaseUrl = EnvironmentConfig.ServerBaseUrl;
        private const float SyncIntervalMinutes = 10f;
        private const int MaxPendingEvents = 500;

        private static readonly HttpClient Http = new();

        private readonly string _deviceId;
        private readonly IProgressionService _progressionService;
        private readonly List<PendingEvent> _pendingEvents = new();
        private string _userId = "";
        // The device token the server issued at install: the player's only credential (no
        // account). Sent as "Authorization: Bearer" on every request after install.
        private string _token = "";
        private const string TokenKey = "AuthToken";
        // The progression the server last confirmed; a sync is skipped while the local one
        // still matches it. Null until the first successful login or sync this session.
        private (int level, int coins, int streak)? _lastSynced;
        private bool _syncing;

        public bool IsReady { get; private set; } = false;
        public event Action OnReady;

        /// <summary>
        /// Progression lives on the device: it is saved locally after every game, so the game
        /// plays fine offline or with the server down. This service uploads it once at launch and
        /// then every 10 minutes (skipping the call when nothing changed). The server keeps
        /// whichever copy has come farthest (highest lastBeatenLevel), and the device takes the
        /// server's copy only when that one is farther, e.g. after a reinstall.
        /// </summary>
        public BackendSyncService(IProgressionService progressionService)
        {
            _progressionService = progressionService;
            _deviceId = GetOrCreateDeviceId();
            _ = InitializeAsync();
        }

        private async Task InitializeAsync()
        {
            _userId = PlayerPrefs.GetString("UserId", "");
            _token = PlayerPrefs.GetString(TokenKey, "");
            Debug.Log($"[BackendSync] Environment={EnvironmentConfig.Current}, BaseUrl={BaseUrl}");
            Debug.Log($"[BackendSync] Initializing — deviceId={_deviceId}, savedUserId={(string.IsNullOrEmpty(_userId) ? "<none>" : _userId)}");

            // The launch sync: sign in (install, or login to record app_start and fetch the
            // server's copy), then upload. If the server can't be reached, the game carries on
            // with the local progression and the 10-minute loop keeps trying.
            await SyncAsync(launch: true);

            IsReady = true;
            Debug.Log($"[BackendSync] Init complete — userId={(string.IsNullOrEmpty(_userId) ? "<not set>" : _userId)}, starting the {SyncIntervalMinutes}-minute sync loop");
            OnReady?.Invoke();
            _ = RunSyncLoopAsync();
        }

        private async Task RunSyncLoopAsync()
        {
            while (true)
            {
                await Task.Delay(TimeSpan.FromMinutes(SyncIntervalMinutes));
                await SyncAsync(launch: false);
            }
        }

        public Task SyncAsync() => SyncAsync(launch: false);

        private async Task SyncAsync(bool launch)
        {
            if (_syncing) return;
            _syncing = true;
            try
            {
                if (string.IsNullOrEmpty(_userId))
                    await InstallAsync();
                else if (launch || string.IsNullOrEmpty(_token))
                    await LoginAsync();

                if (string.IsNullOrEmpty(_token))
                {
                    Debug.Log("[BackendSync] Not signed in yet (server unreachable?) — will retry next cycle");
                    return;
                }
                await SyncProgressionAsync();
                await SyncEventsAsync();
            }
            catch (Exception ex)
            {
                Debug.LogWarning($"[BackendSync] Sync failed, playing on with local progression; will retry next cycle: {ex.Message}");
            }
            finally
            {
                _syncing = false;
            }
        }

        // Every request goes through here. Outside the Editor (whose local dev server is plain
        // http://localhost) the server must be HTTPS: an http:// URL is refused rather than sent,
        // so a misconfigured build can never send progression or the user id in the clear.
        private Task<HttpResponseMessage> PostAsync(string path, HttpContent content, bool withToken = true)
        {
            if (!EnvironmentConfig.IsSecure)
                throw new InvalidOperationException($"Refusing to send over insecure URL {BaseUrl}; the server must use https://");
            var request = new HttpRequestMessage(HttpMethod.Post, $"{BaseUrl}{path}") { Content = content };
            if (withToken && !string.IsNullOrEmpty(_token))
                request.Headers.Authorization = new System.Net.Http.Headers.AuthenticationHeaderValue("Bearer", _token);
            return Http.SendAsync(request);
        }

        private static StringContent Json(object payload) =>
            new(JsonConvert.SerializeObject(payload), Encoding.UTF8, "application/json");

        private void SaveCredentials(string userId, string token)
        {
            _userId = userId;
            PlayerPrefs.SetString("UserId", userId);
            if (!string.IsNullOrEmpty(token))
            {
                _token = token;
                PlayerPrefs.SetString(TokenKey, token);
            }
            PlayerPrefs.Save();
        }

        // The server no longer accepts our credentials (an unknown user, or a token it doesn't
        // know): start a new server user. The local progression stays and is uploaded to it.
        private async Task RecoverAsync(string reason)
        {
            Debug.LogWarning($"[BackendSync] {reason} — re-installing, keeping local progression");
            PlayerPrefs.DeleteKey("UserId");
            PlayerPrefs.DeleteKey(TokenKey);
            PlayerPrefs.Save();
            _userId = "";
            _token = "";
            _lastSynced = null;
            await InstallAsync();
        }

        private async Task InstallAsync()
        {
            Debug.Log($"[BackendSync] Installing new user for deviceId={_deviceId}");
            var response = await PostAsync("/api/users/install", Json(new { deviceId = _deviceId }), withToken: false);
            if (!response.IsSuccessStatusCode)
            {
                Debug.LogWarning($"[BackendSync] Install failed: {response.StatusCode} — {await response.Content.ReadAsStringAsync()}");
                return;
            }

            var user = JsonConvert.DeserializeObject<UserResponse>(await response.Content.ReadAsStringAsync());
            SaveCredentials(user.userId, user.token);
            MergeServerProgression(user);
            TrackEvent("app_install");
            Debug.Log($"[BackendSync] Install OK — userId={_userId}");
        }

        // With a token: an authenticated login (the server records app_start). Without one (a
        // player from before tokens): a one-time claim, sending the user id, which returns this
        // player's token.
        private async Task LoginAsync()
        {
            bool legacy = string.IsNullOrEmpty(_token);
            Debug.Log($"[BackendSync] Logging in userId={_userId}{(legacy ? " (claiming a token)" : "")}");
            var response = await PostAsync("/api/users/login", Json(legacy ? new { userId = _userId } : (object)new { }));

            if (response.StatusCode == HttpStatusCode.NotFound || response.StatusCode == HttpStatusCode.Unauthorized)
            {
                await RecoverAsync($"Login {(int)response.StatusCode} — credentials not accepted");
                return;
            }
            if (!response.IsSuccessStatusCode)
            {
                Debug.LogWarning($"[BackendSync] Login failed: {response.StatusCode} — {await response.Content.ReadAsStringAsync()}");
                return;
            }

            var user = JsonConvert.DeserializeObject<UserResponse>(await response.Content.ReadAsStringAsync());
            if (!string.IsNullOrEmpty(user.token))
                SaveCredentials(user.userId, user.token);
            MergeServerProgression(user);
            Debug.Log($"[BackendSync] Login OK — userId={_userId}, server progression=({user.lastBeatenLevel}/{user.coins}/{user.streak})");
        }

        private async Task SyncProgressionAsync()
        {
            var local = _progressionService.GetProgression();
            if (_lastSynced == (local.lastBeatenLevel, local.coins, local.streak))
            {
                Debug.Log("[BackendSync] Progression unchanged since last sync — skipping");
                return;
            }

            Debug.Log($"[BackendSync] Syncing progression — level={local.lastBeatenLevel}, coins={local.coins}, streak={local.streak}");
            var response = await PostAsync("/api/users/sync", Json(new
            {
                lastBeatenLevel = local.lastBeatenLevel,
                coins = local.coins,
                streak = local.streak
            }));
            if (response.StatusCode == HttpStatusCode.Unauthorized)
            {
                await RecoverAsync("Sync 401 — token not accepted");
                return;
            }
            if (!response.IsSuccessStatusCode)
            {
                Debug.LogWarning($"[BackendSync] Progression sync failed: {response.StatusCode} — {await response.Content.ReadAsStringAsync()}");
                return;
            }

            // The server answers with the copy it kept: ours, or its own if that was farther.
            MergeServerProgression(JsonConvert.DeserializeObject<UserResponse>(await response.Content.ReadAsStringAsync()));
            Debug.Log("[BackendSync] Progression sync OK");
        }

        // Takes the server's progression only if it has come farther than the local one; either
        // way, remembers it as the last server-confirmed copy.
        private void MergeServerProgression(UserResponse server)
        {
            var local = _progressionService.GetProgression();
            if (server.lastBeatenLevel > local.lastBeatenLevel)
            {
                Debug.Log($"[BackendSync] Server progression is farther (level {server.lastBeatenLevel} > {local.lastBeatenLevel}) — taking it");
                local.lastBeatenLevel = server.lastBeatenLevel;
                local.coins = server.coins;
                local.streak = server.streak;
                _progressionService.SaveProgression(local);
            }
            _lastSynced = (server.lastBeatenLevel, server.coins, server.streak);
        }

        public void TrackEvent(string eventType, Dictionary<string, string> data = null)
        {
            // Offline for a long time: keep the newest events, drop the oldest beyond the cap.
            if (_pendingEvents.Count >= MaxPendingEvents)
                _pendingEvents.RemoveAt(0);
            _pendingEvents.Add(new PendingEvent
            {
                eventType = eventType,
                data = data ?? new Dictionary<string, string>(),
                clientTimestamp = DateTime.UtcNow.ToString("o")
            });
        }

        private async Task SyncEventsAsync()
        {
            if (_pendingEvents.Count == 0) return;

            var snapshot = new List<PendingEvent>(_pendingEvents);
            var response = await PostAsync("/api/tracking/batch", Json(new { deviceId = _deviceId, events = snapshot }));
            if (response.IsSuccessStatusCode)
            {
                _pendingEvents.RemoveAll(e => snapshot.Contains(e));
                Debug.Log($"[BackendSync] Events sync OK — sent {snapshot.Count}, {_pendingEvents.Count} remaining");
            }
            else
                Debug.LogWarning($"[BackendSync] Events sync failed: {response.StatusCode} — {await response.Content.ReadAsStringAsync()}");
        }

        private static string GetOrCreateDeviceId()
        {
            string id = PlayerPrefs.GetString("DeviceId", "");
            if (string.IsNullOrEmpty(id))
            {
                id = Guid.NewGuid().ToString();
                PlayerPrefs.SetString("DeviceId", id);
                PlayerPrefs.Save();
            }
            return id;
        }

        [Serializable]
        private class PendingEvent
        {
            public string eventType;
            public Dictionary<string, string> data;
            public string clientTimestamp;
        }

        [Serializable]
        private class UserResponse
        {
            public string userId;
            public int lastBeatenLevel;
            public int coins;
            public int streak;
            public string token; // only when the server has just issued one
        }
    }
}
