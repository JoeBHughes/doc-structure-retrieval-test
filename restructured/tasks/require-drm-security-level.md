---
title: Require a DRM security level or HDCP version
content_type: task
summary: Set videoRobustness and audioRobustness under drm.advanced to require hardware or software security, and set drm.minHdcpVersion to require a minimum HDCP version.
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [drm-config.md, faq.md]
config_keys: [drm.advanced, drm.advanced.videoRobustness, drm.advanced.audioRobustness, drm.minHdcpVersion]
error_codes: [6001]
key_systems: [widevine, playready, fairplay]
related: [drm-robustness-values.md]
---

# Require a DRM security level or HDCP version

Set videoRobustness and audioRobustness under drm.advanced to require hardware or software security, and set drm.minHdcpVersion to require a minimum HDCP version.

Robustness sets how securely the key system must handle content. Set it per key system under `drm.advanced`. Leave it at the default unless your content requires a specific level.

## Require hardware security for Widevine

This config requires hardware security for both video and audio:

```js
player.configure({
  drm: {
    servers: {
      'com.widevine.alpha': 'https://foo.bar/drm/widevine'
    },
    advanced: {
      'com.widevine.alpha': {
        'videoRobustness': ['HW_SECURE_ALL'],
        'audioRobustness': ['HW_SECURE_ALL']
      }
    }
  }
});
```

The default is an empty array, which means the lowest security level the key system supports. If you ask for a higher level than the device supports, `player.load()` fails with `REQUESTED_KEY_SYSTEM_CONFIG_UNAVAILABLE` (error 6001).

For valid values per key system, see [DRM robustness values](drm-robustness-values.md).

## Fall back from hardware to software security

The robustness options are arrays, so you can list several values. The player uses the first one available. This config tries hardware security first, then software:

```js
player.configure({
  drm: {
    servers: {
      'com.widevine.alpha': 'https://foo.bar/drm/widevine'
    },
    advanced: {
      'com.widevine.alpha': {
        'videoRobustness': ['HW_SECURE_ALL', 'SW_SECURE_CRYPTO'],
        'audioRobustness': ['HW_SECURE_ALL', 'SW_SECURE_CRYPTO']
      }
    }
  }
});
```

## Require a minimum HDCP version

Set `drm.minHdcpVersion`. The player honors it only if the CDM supports querying HDCP versions.

```js
player.configure({
  drm: {
    minHdcpVersion: '2.3'
  }
});
```

Supported values: `1.0`, `1.1`, `1.2`, `1.3`, `1.4`, `2.0`, `2.1`, `2.2`, `2.3`.
