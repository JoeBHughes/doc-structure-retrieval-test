---
title: DRM robustness values
content_type: reference
summary: Widevine accepts five SW_SECURE and HW_SECURE strings, PlayReady accepts 3000, 2000, and 150, and FairPlay takes an empty string.
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [drm-config.md]
config_keys: [drm.advanced.videoRobustness, drm.advanced.audioRobustness]
key_systems: [widevine, playready, fairplay]
related: [require-drm-security-level.md]
---

# DRM robustness values

Widevine accepts five SW_SECURE and HW_SECURE strings, PlayReady accepts 3000, 2000, and 150, and FairPlay takes an empty string.

Each key system uses its own robustness strings. Pass them in `videoRobustness` and `audioRobustness` under `drm.advanced`.

## Robustness values by key system

| Key system | Key system ID | Valid robustness values | Source |
|---|---|---|---|
| Widevine | `com.widevine.alpha` | `SW_SECURE_CRYPTO`, `SW_SECURE_DECODE`, `HW_SECURE_CRYPTO`, `HW_SECURE_DECODE`, `HW_SECURE_ALL` | [Chromium source](https://cs.chromium.org/chromium/src/components/cdm/renderer/widevine_key_system_properties.h?q=SW_SECURE_CRYPTO&l=22) |
| PlayReady | `com.microsoft.playready` | `3000`, `2000`, `150` | [Microsoft security levels](https://docs.microsoft.com/en-us/playready/overview/security-level) |
| FairPlay | n/a | Empty string | [Apple FairPlay Streaming](https://developer.apple.com/streaming/fps/) |
| Other key systems | Varies | Not documented | |

## PlayReady limits

The `com.microsoft.playready` key system ignores the robustness you give it and stays at decryption level `2000`. PlayReady does not support hardware DRM for audio.
