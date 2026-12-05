---
title: Tune buffering
content_type: task
summary: bufferingGoal sets how far ahead the player buffers, rebufferingGoal sets how much must load before playback starts or resumes, and bufferBehind sets how much stays in memory behind the playhead.
product_area: buffering
audience: app-developer
owner: streaming-docs
last_reviewed: 2026-12-05
review_every_days: 180
source_pages: [network-and-buffering-config.md, faq.md]
config_keys: [streaming.bufferingGoal, streaming.rebufferingGoal, streaming.bufferBehind]
symptoms:
  - slow startup
  - too much memory used on low-memory devices
  - quality change takes a long time to show
related: [playback-problems.md]
---

# Tune buffering

bufferingGoal sets how far ahead the player buffers, rebufferingGoal sets how much must load before playback starts or resumes, and bufferBehind sets how much stays in memory behind the playhead.

Three settings under `streaming` control buffering. All three are in seconds. The defaults are conservative, so tune them for your app.

## Buffering settings

| Setting | What it controls | Example |
|---|---|---|
| `bufferingGoal` | How much content the player tries to keep buffered ahead | At 30, the player fetches segments until at least 30 seconds are buffered |
| `rebufferingGoal` | How much must be buffered before playback starts or resumes | At 15, the player stays in a buffering state until 15 seconds are buffered |
| `bufferBehind` | How much content stays in the buffer behind the playhead | At 30, the player removes content more than 30 seconds behind `currentTime` to save memory |

Keep `rebufferingGoal` lower than `bufferingGoal`.

## Speed up startup

Lower `rebufferingGoal`. It applies at startup and to every rebuffer during playback.

## Use less memory behind the playhead

Lower `bufferBehind`. It is a minimum. If the stream's longest segment is longer than `bufferBehind`, the player keeps that segment length instead.

## Make quality changes show sooner

The player buffers only the current stream and doesn't download other bitrates until `AbrManager` tells it to switch. By default it doesn't clear the buffer when it switches, so up to `bufferingGoal` seconds of the old bitrate can play before the new one shows. A smaller `bufferingGoal` makes switches visible sooner. See [Playback problems](playback-problems.md) for the other causes of a slow switch to HD.

## Try it

Use the code from the basic usage tutorial and change these values in `initPlayer()` to see how they affect playback.
