---
title: How DRM playback works in Shaka Player
content_type: concept
summary: Shaka Player plays clear content by default and plays protected content once you give it a license server URL, using whichever key system the browser supports first.
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [drm-config.md]
key_systems: [widevine, playready, fairplay, clearkey]
related: [set-license-server-urls.md, map-key-systems.md]
---

# How DRM playback works in Shaka Player

Shaka Player plays clear content by default and plays protected content once you give it a license server URL, using whichever key system the browser supports first.

Shaka Player plays only clear content until you configure DRM. To play protected content, the app tells the player one thing: the URL of each license server.

## DRM needs a secure origin

Encrypted Media Extensions (EME), the browser API behind DRM playback, only works on a secure origin. That means `https` or `localhost`. Chrome enforces this. Other browsers plan to.

Mixed-content rules also apply. If your site uses `https`, the manifest and every segment must use `https` too.

See Chrome's [announcement][announcement], Firefox's [intent to remove][firefox_bug], and how to [disable the check for testing][allow_http].

## How the player picks a key system

Shaka Player does not prefer any key system. It asks the browser through EME what the browser supports and makes no assumptions. If the browser supports more than one key system, the player uses the first supported key system listed in the manifest.

## Common Encryption (CENC)

Common Encryption (CENC) is the interoperable encryption standard DRM vendors implement. Some DASH manifests name no key system and declare that any CENC system will work:

```xml
<ContentProtection schemeIdUri="urn:mpeg:dash:mp4protection:2011" value="cenc"/>
```

If this is the only `<ContentProtection>` element in the manifest, the player tries every key system it knows, based on `keySystemsByURI` in the DASH manifest configuration. If the browser supports one and you configured a license server URL for it, the player uses it.

[allow_http]: https://www.chromium.org/Home/chromium-security/deprecating-powerful-features-on-insecure-origins
[announcement]: https://groups.google.com/a/chromium.org/forum/#!msg/blink-dev/tXmKPlXsnCQ/ptOETCUvBwAJ
[firefox_bug]: https://bugzilla.mozilla.org/show_bug.cgi?id=1322517
