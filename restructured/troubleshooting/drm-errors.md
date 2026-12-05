---
title: Fix DRM and license errors
content_type: troubleshooting
summary: Most DRM errors come from an insecure origin (6001), a rejected or unauthenticated license request (6007), the wrong service certificate (6004), or a wrapped license response (6008).
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 90
source_pages: [faq.md, drm-config.md]
error_codes: [6001, 6004, 6007, 6008]
key_systems: [widevine, playready]
symptoms:
  - protected video won't play
  - DRM works in production but not on my dev server
  - license request fails
  - server certificate is invalid
  - license response rejected
  - Chrome warns that a robustness level should be specified
  - PlayReady HLS stream with embedded license URL doesn't play
related: [authenticate-license-requests.md, require-drm-security-level.md, network-errors.md]
---

# Fix DRM and license errors

Most DRM errors come from an insecure origin (6001), a rejected or unauthenticated license request (6007), the wrong service certificate (6004), or a wrapped license response (6008).

Find your error code or symptom below. Each section starts with the most common cause.

## Error 6001 REQUESTED_KEY_SYSTEM_CONFIG_UNAVAILABLE: protected content won't start

The most common cause is an insecure origin. EME only works on `https` or `localhost`, so a dev server on plain `http` fails. Chrome enforces this. Other browsers may not yet. See the [announcement](https://sites.google.com/a/chromium.org/dev/Home/chromium-security/deprecating-powerful-features-on-insecure-origins).

Other causes:

- The platform doesn't support the key system. A PlayReady-only manifest needs IE/Edge, a Chromecast, or another device with PlayReady.
- You asked for a higher robustness level than the device supports. See [Require a DRM security level](require-drm-security-level.md).
- You used `Storage` to store protected content with `usePersistentLicense` set to true on a platform without persistent licenses. Chromebooks and Chrome 64+ on Mac and Windows support them. On other platforms, store only clear content or set `usePersistentLicense` to false.

## Error 6007 LICENSE_REQUEST_FAILED: the license server rejected the request

Check the HTTP status in the network tab. A bad status means the server rejected the request. The proxy may need the request [wrapped](https://shaka-project.github.io/shaka-player/docs/api/tutorial-license-wrapping.html) or may need [authentication](authenticate-license-requests.md). If the browser blocked the request outright, see `HTTP_ERROR` in [Fix network errors](network-errors.md).

## Error 6004 INVALID_SERVER_CERTIFICATE: the certificate is wrong

Get the license server certificate from your DRM provider. This is not the HTTPS certificate of your proxy or any file on it.

The certificate works only with its own license server, but any proxy in front of that license server can use it. For Widevine, the certificate must be binary, so don't fetch it as a string (for example with `responseText`).

## Error 6008 LICENSE_RESPONSE_REJECTED: the response isn't a valid license

Open the DevTools network tab and inspect the response. For Widevine, it should be binary. If you see JSON, you need to [unwrap the response](https://shaka-project.github.io/shaka-player/docs/api/tutorial-license-wrapping.html).

## Chrome logs "It is recommended that a robustness level be specified"

You can ignore this Chrome warning for most content (see <https://crbug.com/720013>). If your content needs a specific robustness level, set `drm.advanced.<key_system>.videoRobustness` and `audioRobustness`. See [Require a DRM security level](require-drm-security-level.md).

## PlayReady HLS stream with an embedded license URL doesn't play

Put `EXT-X-SESSION-KEY` in the master playlist. The player needs it. If you package with Shaka Packager, use the `--create_session_keys` option.
