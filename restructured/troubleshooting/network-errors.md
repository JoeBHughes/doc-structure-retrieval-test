---
title: Fix network and request errors
content_type: troubleshooting
summary: Request failures usually come from missing CORS headers on a different origin, mixed http and https content, file:// URLs in a browser, or timestamps too large for JavaScript numbers.
product_area: networking
audience: app-developer
owner: streaming-docs
last_reviewed: 2026-12-05
review_every_days: 90
source_pages: [faq.md, network-and-buffering-config.md]
error_codes: [1000, 1002]
symptoms:
  - segment or manifest requests fail
  - video hosted on a CDN or different domain won't load
  - browser blocks requests
  - loading from file:// fails
  - 404 errors with very large timescales
related: [tune-network-retries.md, drm-errors.md]
---

# Fix network and request errors

Request failures usually come from missing CORS headers on a different origin, mixed http and https content, file:// URLs in a browser, or timestamps too large for JavaScript numbers.

Browsers limit what a web page can fetch. Most request failures come from those limits.

## Error 1002 HTTP_ERROR: the browser rejected the request

Check the browser logs. The usual cause is [CORS](https://developer.mozilla.org/en-US/docs/Web/HTTP/Access_control_CORS).

## Requests to a CDN or another domain fail (CORS)

If your manifest and segments live on a different origin than your web app, the asset server must send CORS headers that allow your app. An origin is the scheme (`https:`), the domain (`api.example.com`), and the port (`80`) together.

For some content the player sends a `Range` header. The server must allow it explicitly with the CORS header `Access-Control-Allow-Headers`.

## Requests fail on an https site (mixed content)

If your page loads over `https:`, the manifest and every media segment must load over `https:` too. Either use `https:` in every manifest URL or leave the scheme out (for example `//example.com/file.mp4`).

## Error 1000 UNSUPPORTED_SCHEME when loading from file://

Browsers shouldn't load `file://` URLs, so the player has no network plugin for them. In environments where it makes sense, such as Electron, register the HTTP plugin for `file://` before you load a manifest:

```js
shaka.net.NetworkingEngine.registerScheme('file', shaka.net.HttpXHRPlugin.parse);
```

## 404 errors with very large timescales

Some content creates timestamps larger than JavaScript Numbers can hold (2^53). Then the player can't substitute the right value for `$Time$` in a `<SegmentTemplate>`.

The player works around this on platforms with [`BigInt`](https://caniuse.com/bigint), and where a rounding error is acceptable (anywhere other than `$Time$` in `<SegmentTemplate>`). If you need `$Time$` in `<SegmentTemplate>` and must play on devices without `BigInt`, reduce your timescale. See [#1667](https://github.com/shaka-project/shaka-player/issues/1667).
