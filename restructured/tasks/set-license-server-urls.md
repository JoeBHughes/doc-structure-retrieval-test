---
title: Set license server URLs
content_type: task
summary: Set drm.servers in player.configure() to a map of key system IDs to license server URLs, and the player can play protected content.
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [drm-config.md, license-server-auth.md]
config_keys: [drm.servers]
key_systems: [widevine, playready]
related: [how-drm-playback-works.md, authenticate-license-requests.md]
---

# Set license server URLs

Set drm.servers in player.configure() to a map of key system IDs to license server URLs, and the player can play protected content.

Set `drm.servers` to an object that maps each key system ID to its license server URL. Do this before you call `player.load()`.

## Configure Widevine and PlayReady license servers

This example sets license servers for both Widevine (`com.widevine.alpha`) and PlayReady (`com.microsoft.playready`):

```js
player.configure({
  drm: {
    servers: {
      'com.widevine.alpha': 'https://foo.bar/drm/widevine',
      'com.microsoft.playready': 'https://foo.bar/drm/playready'
    }
  }
});
```

If your manifest uses the standard UUIDs for those key systems, you're done.

## Load content after you configure the server

Configure the license server first, then load the manifest:

```js
player.configure({
  drm: {
    servers: { 'com.widevine.alpha': licenseServer }
  }
});

try {
  await player.load(manifestUri);
  // The video should now be playing.
} catch (e) {
  onError(e);
}
```

If the license server requires authentication, see [Authenticate license requests](authenticate-license-requests.md).
