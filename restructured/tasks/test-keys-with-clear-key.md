---
title: Test your content keys with Clear Key
content_type: task
summary: Set drm.clearKeys to a map of hex key IDs to hex keys to force Clear Key decryption and confirm your keys are correct, or point drm.servers at a Clear Key license server.
product_area: drm
audience: app-developer
owner: drm-integration-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [drm-config.md]
config_keys: [drm.clearKeys, drm.servers]
key_systems: [clearkey]
related: [how-drm-playback-works.md]
---

# Test your content keys with Clear Key

Set drm.clearKeys to a map of hex key IDs to hex keys to force Clear Key decryption and confirm your keys are correct, or point drm.servers at a Clear Key license server.

Clear Key is a key system every EME browser must support. It decrypts CENC content with unencrypted keys, which makes it useful for debugging and integration tests. When the source page was written (April 2016), only Chrome and Firefox had it.

## Force Clear Key with known keys

Set `drm.clearKeys` to a map of key IDs to content keys, both in hex. This forces Clear Key no matter what the manifest says. Use it to confirm your keys are correct.

```js
player.configure({
  drm: {
    clearKeys: {
      // 'key-id-in-hex': 'key-in-hex',
      'deadbeefdeadbeefdeadbeefdeadbeef': '18675309186753091867530918675309',
      '02030507011013017019023029031037': '03050701302303204201080425098033'
    }
  }
});
```

## Use a Clear Key license server

If the manifest specifies Clear Key and your server understands the EME Clear Key [request format](https://w3c.github.io/encrypted-media/#clear-key-request-format) and [license format](https://w3c.github.io/encrypted-media/#clear-key-license-format), configure it like any license server:

```js
player.configure({
  drm: {
    servers: {
      'org.w3.clearkey': 'http://foo.bar/drm/clearkey'
    }
  }
});
```
