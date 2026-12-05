---
title: Tune network retries
content_type: task
summary: Each request type has its own retryParameters, and the wait between retries starts at baseDelay and multiplies by backoffFactor each time, with fuzzFactor adding randomness.
product_area: networking
audience: app-developer
owner: streaming-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [network-and-buffering-config.md]
config_keys: [drm.retryParameters, manifest.retryParameters, streaming.retryParameters]
symptoms:
  - segment downloads fail and retry
  - license requests time out
related: [handle-player-errors.md]
---

# Tune network retries

Each request type has its own retryParameters, and the wait between retries starts at baseDelay and multiplies by backoffFactor each time, with fuzzFactor adding randomness.

Shaka Player retries failed requests. Manifest, license, and segment requests each have their own retry settings, so you can retry a failed license request differently from a failed segment request.

## Where retry settings live

| Request type | Config key |
|---|---|
| License | `drm.retryParameters` |
| Manifest | `manifest.retryParameters` |
| Segment | `streaming.retryParameters` |

All three take the same fields:

| Field | Example value | Meaning |
|---|---|---|
| `timeout` | 30000 ms | Abort the request after this long |
| `stallTimeout` | 5000 ms | Abort if the download stalls this long |
| `connectionTimeout` | 10000 ms | Abort if the connection takes this long |
| `maxAttempts` | 2 | Maximum number of requests before failing |
| `baseDelay` | 1000 ms | Delay before the first retry |
| `backoffFactor` | 2 | Multiplier applied to the delay on each retry |
| `fuzzFactor` | 0.5 | Random variation applied to each delay |

## How long the player waits between retries

The delay starts at `baseDelay` and multiplies by `backoffFactor` each retry. With a 1-second base delay and a backoff factor of 2:

| Attempt | Delay before it | Sent at |
|---|---|---|
| Initial request | none | 0 s |
| Retry 1 | 1 s | 1 s |
| Retry 2 | 2 s | 3 s |
| Retry 3 | 4 s | 7 s |
| Retry 4 | 8 s | 15 s |

The fuzz factor spreads clients out so they don't all hit the server at once. A fuzz factor of 0.5 moves each delay up to half its length in either direction. An 8-second delay becomes a random value between 4 and 12 seconds.

## Which values to change

Keep the default backoff and fuzz factors. They reflect best practice. Set the base delay, timeout, and maximum attempts to fit your app.
