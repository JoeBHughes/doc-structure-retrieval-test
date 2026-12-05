---
title: Fix playback problems
content_type: troubleshooting
summary: Live streams that never play usually need clock sync, slow switches to HD come from buffered low-quality video and segment length, and decoder errors usually mean bad content.
product_area: buffering
audience: app-developer
owner: streaming-docs
last_reviewed: 2026-12-05
review_every_days: 90
source_pages: [faq.md, network-and-buffering-config.md]
error_codes: [3016]
config_keys: [manifest.dash.clockSyncUri, streaming.bufferingGoal, abr.defaultBandwidthEstimate, manifest.hls, manifest.hls.liveSegmentsDelay]
symptoms:
  - live stream buffers forever or never starts
  - quality takes a long time to go up to HD
  - decoder error or VIDEO_ERROR
  - HLS chunk demuxer append failed on Chrome
  - HLS live stream buffers after every chunk
  - HLS audio and video out of sync
related: [tune-buffering.md, network-errors.md]
---

# Fix playback problems

Live streams that never play usually need clock sync, slow switches to HD come from buffered low-quality video and segment length, and decoder errors usually mean bad content.

Find your symptom below. Each section starts with the most common cause.

## Live DASH stream buffers forever or doesn't play

Set up clock sync. Add a `<UTCTiming>` element to the manifest, or set `manifest.dash.clockSyncUri`. Version 1 of the player adjusted for bad timing automatically. Version 2 and later don't. See [#386](https://github.com/shaka-project/shaka-player/issues/386#issuecomment-227898001).

If your encoder drifts, fix the drift at the encoder. See [#999](https://github.com/shaka-project/shaka-player/issues/999).

## Quality takes a long time to switch to HD

When `AbrManager` decides to switch, the player keeps what it has already buffered. So the old quality plays until the buffer runs out. Two changes help:

- Lower `streaming.bufferingGoal` so less old video sits in the buffer. See [Tune buffering](tune-buffering.md).
- Adjust `abr.defaultBandwidthEstimate`. The player can need up to 2 segments to estimate bandwidth. With 10-second segments, that's 20 seconds of low quality before the first decision. If you can't shorten segments in your library, this setting controls the first choices.

## Decoder errors, VIDEO_ERROR, or error 3016

The browser couldn't play the content. The player can't fix this, and the cause is usually bad content. In Chrome, check `chrome://media-internals` for details (see [#489](https://github.com/shaka-project/shaka-player/issues/489#issuecomment-240466224)).

## HLS on Chrome fails with "chunk demuxer append failed"

Add codec information to the HLS manifest. Without it, the player guesses `avc1.42E01E` for video and `mp4a.40.2` for audio, which breaks video-only and audio-only streams. To change the guesses, see `manifest.hls` in the player config.

## HLS live stream buffers after each chunk

Keep more than 3 chunks in the chunk list. If you can't, change the presentation delay:

```js
player.configure('manifest.hls.liveSegmentsDelay', 1);
```

## HLS audio and video are out of sync

Check for `#EXTINF` with integer durations in your media playlists. The HLS spec allows them, but the player needs precise durations. If that isn't the cause, [open an issue](https://github.com/shaka-project/shaka-player/issues).
