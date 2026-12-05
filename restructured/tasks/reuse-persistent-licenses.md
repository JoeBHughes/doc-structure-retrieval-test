---
title: Reuse persistent licenses for online playback
content_type: task
summary: Start DRM sessions as persistent-license, save the session metadata, and pass it back in drm.persistentSessionsMetadata so the player only requests a license when keys are missing.
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [drm-config.md]
config_keys: [drm.advanced.sessionType, drm.persistentSessionOnlinePlayback, drm.persistentSessionsMetadata]
key_systems: [widevine]
related: [how-drm-playback-works.md]
---

# Reuse persistent licenses for online playback

Start DRM sessions as persistent-license, save the session metadata, and pass it back in drm.persistentSessionsMetadata so the player only requests a license when keys are missing.

If your DRM provider delivers persistent licenses, you can reuse a stored license session the next time a user plays the same video. The player then requests a license only if keys are missing.

Persistent licenses don't work on every device. Test on your target devices first.

## Start sessions as persistent-license

Set `sessionType` to `persistent-license` in place of the default `temporary`:

```js
player.configure({
  drm: {
    advanced: {
      'com.widevine.alpha': {
        'sessionType': 'persistent-license'
      }
    }
  }
});
```

## Save the session metadata

After playback starts, read the active sessions and keep the persistent ones. Shaka Player has no built-in storage for this, so store it yourself under an ID for the video.

```js
const activeDrmSessions = this.player.getActiveSessionsMetadata();
const persistentDrmSessions = activeDrmSessions.filter(
  ({ sessionType }) => sessionType === 'persistent-license');
// Store persistentDrmSessions with your own storage, keyed by video ID.
```

## Load the saved sessions on the next play

When the same video starts again, read the metadata from storage and pass it to the player:

```js
player.configure({
  drm: {
    persistentSessionOnlinePlayback: true,
    persistentSessionsMetadata: [{
      sessionId: 'deadbeefdeadbeefdeadbeefdeadbeef',
      initData: new InitData(0),
      initDataType: 'cenc'
    }]
  }
});
```
