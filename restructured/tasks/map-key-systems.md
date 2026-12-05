---
title: Map manifests to a different key system
content_type: task
summary: Use manifest.dash.keySystemsByURI to map DASH scheme URIs to key systems, or drm.keySystemsMapping to swap one key system for another, such as PlayReady for PlayReady recommendation.
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [drm-config.md]
config_keys: [manifest.dash.keySystemsByURI, drm.keySystemsMapping]
key_systems: [playready]
related: [how-drm-playback-works.md]
---

# Map manifests to a different key system

Use manifest.dash.keySystemsByURI to map DASH scheme URIs to key systems, or drm.keySystemsMapping to swap one key system for another, such as PlayReady for PlayReady recommendation.

You can change which key system the player uses for a manifest in two ways.

## Map DASH scheme URIs to key systems

Set `manifest.dash.keySystemsByURI` to map a scheme URI in a DASH manifest to a key system:

```js
player.configure({
  manifest: {
    dash: {
      keySystemsByURI: {
        'urn:uuid:9a04f079-9840-4286-ab92-e65be0885f95': 'com.microsoft.playready.recommendation',
        'urn:uuid:79f0049a-4098-8642-ab92-e65be0885f95': 'com.microsoft.playready.recommendation',
      }
    }
  }
});
```

## Swap one key system for another

Set `drm.keySystemsMapping` when you know a replacement key system has broad support. With this config, the player uses `com.microsoft.playready.recommendation` whenever an HLS or DASH manifest uses PlayReady:

```js
player.configure({
  drm: {
    keySystemsMapping: {
      'com.microsoft.playready': 'com.microsoft.playready.recommendation',
    }
  }
});
```
