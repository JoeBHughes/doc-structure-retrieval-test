---
title: Handle player errors
content_type: task
summary: Listen for the player's error event and catch errors from player.load(), then check error.severity against Severity.CRITICAL to tell fatal errors from recoverable ones.
product_area: error-handling
audience: app-developer
owner: streaming-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [errors.md]
config_keys: [streaming.failureCallback]
symptoms:
  - need to know if an error stops playback
  - player keeps retrying a request that will never succeed
related: [tune-network-retries.md, drm-errors.md, network-errors.md]
---

# Handle player errors

Listen for the player's error event and catch errors from player.load(), then check error.severity against Severity.CRITICAL to tell fatal errors from recoverable ones.

Shaka Player throws two kinds of errors: native JavaScript `Error` objects, which mean an unhandled crash, and `shaka.util.Error` objects. Each `shaka.util.Error` has a severity.

## Tell fatal errors from recoverable ones

Check `error.severity`. `shaka.util.Error.Severity.CRITICAL` means playback can't continue. Anything else means playback can continue.

```javascript
const handleError = (error) => {
  if (error instanceof Error) {
    // Shaka crashed with an unhandled native error
  }

  if (error.severity === shaka.util.Error.Severity.CRITICAL) {
    // Fatal: playback can't continue
  } else {
    // Recoverable: playback can continue
  }
};
```

## Catch errors during and after load

Errors after load arrive as `error` events. Errors during load reject the `player.load()` promise.

```javascript
const player = new shaka.Player();
await player.attach(video);

// Errors after load:
player.addEventListener('error', (event) => handleError(event.detail));

// Errors during load, option 1:
player.load(url).catch(handleError);

// Errors during load, option 2:
try {
  await player.load(url);
} catch (e) {
  handleError(e);
}
```

## Customize handling of streaming errors

Set `streaming.failureCallback` to handle or convert errors that happen during streaming:

```javascript
player.configure('streaming.failureCallback', (error) => {
  if (error.severity === shaka.util.Error.Severity.CRITICAL) {
    // Custom handling of a critical error, for example:
    // player.retryStreaming();
  } else {
    // Custom handling of a recoverable error
  }
});
```

## Stop retries for errors that won't fix themselves

Retries aren't reported as `RECOVERABLE` errors. Listen for the networking engine's `retry` event and call `event.preventDefault()` to stop retrying. A missing VOD manifest is a good case: a 404 won't go away, while a missing live manifest might.

```javascript
const nwEngine = player.getNetworkingEngine();

const vodManifestNotFoundHandler = (event) => {
  const code = event.error.code;
  const data = event.error.data;

  if (code === shaka.util.Error.Code.BAD_HTTP_STATUS) {
    if (
      // Each error type has its own data structure, or none at all
      Array.isArray(data) &&
      data[1] === 404 &&
      data[4] === shaka.net.NetworkingEngine.RequestType.MANIFEST
    ) {
      // preventDefault in a retry callback stops retries immediately
      event.preventDefault();
    }
  }
};

nwEngine.addEventListener('retry', vodManifestNotFoundHandler);

player.addEventListener('load', () => {
  nwEngine.removeEventListener('retry', vodManifestNotFoundHandler);
});
```

You can also use this to break out of an endless retry loop in a live stream.
