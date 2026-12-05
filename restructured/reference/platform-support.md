---
title: Platform and build support
content_type: reference
summary: Shaka Player dropped IE11 after v3.1, plays HLS on iOS through Apple's native player, can't be a Vue reactive object, and reaches ajax.googleapis.com a day or two after each GitHub release.
product_area: platform
audience: app-developer
owner: streaming-docs
last_reviewed: 2026-12-05
review_every_days: 90
source_pages: [faq.md]
symptoms:
  - does it work on IE11
  - does it work on iOS
  - fails to load in Vue
  - nightly demo won't load
  - new version missing from ajax.googleapis.com
related: [playback-problems.md]
---

# Platform and build support

Shaka Player dropped IE11 after v3.1, plays HLS on iOS through Apple's native player, can't be a Vue reactive object, and reaches ajax.googleapis.com a day or two after each GitHub release.

## Support by platform

| Platform | Support |
|---|---|
| IE11 | Dropped after v3.1. Use v3.0.x or earlier if you need IE. |
| iOS | Since v2.5, through Apple's native HLS player. No DASH, because the browser doesn't support it. Support for `ManagedMediaSource` on iOS is planned ([#5271](https://github.com/shaka-project/shaka-player/issues/5271)). |
| Vue | Works if the player isn't a reactive object. Don't declare it with `ref()`. In a `data()` object, prefix the property name with `$` or `_` so Vue doesn't proxy it. |

## Nightly demo doesn't load

Some ad blockers block uncompiled source files with `ad` in the name. Add `build=compiled` to the URL or turn off the ad blocker. To test ad logic, you may need the ad blocker off in compiled mode too.

## New release missing from ajax.googleapis.com

Each GitHub release goes through a short manual review before upload, and upload takes several hours. Expect a day or two.
