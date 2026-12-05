---
title: Preload a Widevine service certificate
content_type: task
summary: Set serverCertificate or serverCertificateUri under drm.advanced for Widevine to remove one round trip to the license server per session.
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [widevine-service-certs.md]
config_keys: [drm.advanced.serverCertificate, drm.advanced.serverCertificateUri]
key_systems: [widevine]
related: [drm-errors.md]
---

# Preload a Widevine service certificate

Set serverCertificate or serverCertificateUri under drm.advanced for Widevine to remove one round trip to the license server per session.

Preloading the Widevine service certificate removes one round trip to your license server or proxy per session. Set it before you call `player.load()`. The setting persists across later `load()` calls on the same `shaka.Player` instance.

## Provide the certificate directly

Fetch the certificate at runtime, or bundle it in your JavaScript as a `Uint8Array`:

```js
const req = await fetch('https://example.com/service.cert');
const cert = new Uint8Array(await req.arrayBuffer());

// Short form:
player.configure('drm.advanced.com\\.widevine\\.alpha.serverCertificate', cert);

// Long form:
player.configure({
  drm: {
    advanced: {
      'com.widevine.alpha': {
        'serverCertificate': cert,
      },
    },
  },
});
```

## Let the player fetch the certificate

Give the player a URI and it fetches the certificate for you:

```js
// Short form:
player.configure('drm.advanced.com\\.widevine\\.alpha.serverCertificateUri',
                 'https://example.com/service.cert');

// Long form:
player.configure({
  drm: {
    advanced: {
      'com.widevine.alpha': {
        'serverCertificateUri': 'https://example.com/service.cert',
      },
    },
  },
});
```
