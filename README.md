# Glue Lock — Home Assistant Integration

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)

Native Home Assistant integration for [Glue Home](https://www.gluehome.com/) smart locks — no Homebridge, no middleman.

## Features

- Lock and unlock from Home Assistant
- Real-time lock state (based on last event)
- Battery level sensor
- Works with all Glue locks that have a WiFi hub
- Polling every 30 seconds

## Requirements

- Glue lock with WiFi hub (connected status required)
- Glue Home API key (see below)

---

## Getting your API key

You need to create an API key using your Glue Home account credentials. There are two ways:

### Option 1 — Terminal / curl

```bash
curl --request POST 'https://user-api.gluehome.com/v1/api-keys' \
  --header 'Content-Type: application/json' \
  -u your@email.com:yourpassword \
  --data-raw '{
    "name": "Home Assistant",
    "scopes": ["events.read", "locks.read", "locks.write"]
  }'
```

The response will look like this:

```json
{
  "id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "apiKey": "THIS_IS_YOUR_KEY",
  "name": "Home Assistant",
  "scopes": ["events.read", "locks.read", "locks.write"]
}
```

Copy the value of `apiKey`.

### Option 2 — Windows (PowerShell)

```powershell
$cred = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("your@email.com:yourpassword"))
Invoke-RestMethod -Method POST `
  -Uri "https://user-api.gluehome.com/v1/api-keys" `
  -Headers @{ Authorization = "Basic $cred"; "Content-Type" = "application/json" } `
  -Body '{"name":"Home Assistant","scopes":["events.read","locks.read","locks.write"]}'
```

### Option 3 — Already using Homebridge?

If you have the official Glue Homebridge plugin installed, you already have an API key. Find it in your Homebridge config:

```
~/.homebridge/config.json
```

Look for the `apiKey` value under the GlueHomebridge platform. You can reuse it directly.

---

## Installation via HACS

1. In HACS, go to **Integrations → ⋮ (top right) → Custom repositories**
2. Paste `https://github.com/j-o-a-c-h-i/Gluelock_Homeassistant` and select category **Integration**
3. Click **Add**, then find **Glue Lock** and install it
4. Restart Home Assistant

## Manual Installation

Copy the `custom_components/glue_lock/` folder to your `/config/custom_components/` directory and restart Home Assistant.

## Configuration

1. Go to **Settings → Devices & Services → Add Integration**
2. Search for **Glue Lock**
3. Enter your API key

## Notes

- Lock state is derived from the last recorded event (e.g. `remoteLock`, `localUnlock`). The Glue API does not provide a dedicated "is currently locked" endpoint.
- The integration will show as unavailable if the lock loses WiFi hub connectivity.

## License

MIT
