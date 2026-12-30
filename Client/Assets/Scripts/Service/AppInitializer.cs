using UnityEngine;

namespace PuzzleParty.Service
{
    public class AppInitializer : MonoBehaviour
    {
        private static bool isInitialized = false;

        void Awake()
        {
            if (!isInitialized)
            {
                // Create the services once at app startup (the ServiceLocator constructor runs
                // Configure). Calling Configure again here built every service twice, including
                // two BackendSyncServices racing each other's login.
                ServiceLocator.GetInstance();

                isInitialized = true;

                // Make sure we're on a root GameObject before calling DontDestroyOnLoad
                if (transform.parent == null)
                {
                    DontDestroyOnLoad(gameObject);
                }
                else
                {
                    Debug.LogWarning("AppInitializer should be on a root GameObject for DontDestroyOnLoad to work properly");
                }

                Debug.Log("App initialized - Services configured");
            }
            else
            {
                // If another AppInitializer exists, destroy this one
                Destroy(gameObject);
            }
        }
    }
}
