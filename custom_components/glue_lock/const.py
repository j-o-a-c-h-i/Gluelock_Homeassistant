DOMAIN = "glue_lock"
API_BASE = "https://user-api.gluehome.com/v1"
SCAN_INTERVAL = 30  # seconds

LOCK_EVENTS_LOCKED = {
    "pressAndGo",
    "localLock",
    "manualLock",
    "remoteLock",
}
LOCK_EVENTS_UNLOCKED = {
    "localUnlock",
    "manualUnlock",
    "remoteUnlock",
}
