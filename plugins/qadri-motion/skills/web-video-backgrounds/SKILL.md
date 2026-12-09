---
name: web-video-backgrounds
description: "Ship hero and section background video that loads fast and never blocks the page: an ffmpeg encode ladder (AV1 and H.264 in MP4, a portrait phone cut), poster frames, autoplay rules (muted, playsinline), lazy loading, LCP, a pause control, reduced-motion and data-saver fallbacks, and hosting limits on Cloudflare Pages. Use when adding a looping video background, a hero film, a muted product loop, or when a background video stutters, delays LCP, refuses to autoplay on iOS or is too heavy. For video that follows the scroll, use scroll-video-scrub instead."
---

# Web video backgrounds

A background video is decoration that plays by itself. The page must be complete, fast
and readable with only its poster showing.

## Encode (ffmpeg)

Start from the master. Trim to a seamless loop of 6-12 s. Strip audio (`-an`): it is
never played, it adds bytes, and a file with no audio track is never caught by autoplay
blocking.

```bash
# Desktop, 1920 wide: AV1 in MP4 (small) + H.264 MP4 (universal fallback)
ffmpeg -i in.mov -an -vf "scale=1920:-2,fps=30" -c:v libsvtav1 -crf 38 -preset 6 -pix_fmt yuv420p -movflags +faststart hero-1920.av1.mp4
ffmpeg -i in.mov -an -vf "scale=1920:-2,fps=30" -c:v libx264 -crf 26 -preset slow -profile:v high -pix_fmt yuv420p -movflags +faststart hero-1920.h264.mp4
# Phone, portrait crop at 720 wide
ffmpeg -i in.mov -an -vf "crop=ih*9/16:ih,scale=720:-2,fps=30" -c:v libx264 -crf 27 -preset slow -pix_fmt yuv420p -movflags +faststart hero-720p.h264.mp4
# Poster = first frame, so the swap from poster to video is invisible
ffmpeg -i hero-1920.h264.mp4 -frames:v 1 -q:v 3 hero-poster.jpg   # then convert to AVIF/WebP
```

Targets: desktop under ~2.5 MB, phone under ~1 MB. Always use `+faststart` so playback
starts before the download finishes.

These encodes are for playback, not for seeking. Video that follows the scroll needs
every frame to be a keyframe: use `scroll-video-scrub` (its `encode-scrub.sh` does it and
checks the result) or a frame sequence (`scroll-film`, `image-sequence-scrubbing`).

## Markup

```html
<video data-bg class="absolute inset-0 size-full object-cover" muted loop playsinline
       preload="none" poster="/media/hero-poster.avif" width="1920" height="1080"
       aria-hidden="true" disablepictureinpicture>
  <source src="/media/hero-720p.h264.mp4" type="video/mp4" media="(max-width: 767px)">
  <source src="/media/hero-1920.av1.mp4" type='video/mp4; codecs="av01.0.08M.08"'>
  <source src="/media/hero-1920.h264.mp4" type="video/mp4">
</video>
<button type="button" data-bg-toggle hidden>Pause background video</button>
```

- **No `autoplay` attribute.** The script below starts playback. With the attribute the
  browser ignores `preload="none"` and starts downloading before the script can honour
  reduced motion or data saver, and the film flashes before it is paused.
- `muted` + `playsinline` are required for iOS to play without a tap. Unmuted `play()`
  is rejected.
- **The poster is the LCP element**: give the video explicit dimensions and preload the
  poster (`<link rel="preload" as="image" href="…poster.avif" fetchpriority="high">`).
  For LCP, Chrome counts a video by its poster image, or by its first painted frame when
  there is no poster, so a missing poster ties LCP to the video download.
- Video is decoration, so `aria-hidden="true"` and no captions needed. If it carries
  meaning, it is content: give it controls and captions instead.
- Text over video needs a scrim token (gradient overlay) and must pass 4.5:1 (3:1 for
  large text) against the brightest frame, not the average one.
- `<source media>` works in Safari, Chrome 120+ and Firefox 120+. Older Chrome and
  Firefox ignore it and take the first playable source, which is why the phone source
  comes first and is small.
- The `codecs` string lets a browser skip AV1 when it cannot decode it. Safari plays AV1
  only on devices with a hardware decoder (A17 Pro and M3 chips onwards); everything else
  falls through to H.264.

## Behaviour script

Bundle this with the page (an Astro `<script>`), not as an inline or CDN script.

```js
const v = document.querySelector('video[data-bg]');
const btn = document.querySelector('[data-bg-toggle]');
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
const saver = navigator.connection?.saveData; // Chromium only; undefined elsewhere
let wanted = !(reduce || saver);              // the visitor's choice, starting from their settings
const paint = () => { btn.textContent = wanted ? 'Pause background video' : 'Play background video'; };
btn.hidden = false;
btn.addEventListener('click', () => { wanted = !wanted; wanted ? v.play().catch(() => {}) : v.pause(); paint(); });
paint();
new IntersectionObserver(([e]) => (e.isIntersecting && wanted ? v.play().catch(() => {}) : v.pause()),
  { rootMargin: '200px' }).observe(v);
```

- Off-screen videos pause to save battery and CPU.
- With reduced motion or data saver the poster stays and nothing downloads until the
  visitor presses play.
- **The pause button is required, not optional.** WCAG 2.2.2 (Level A) asks for a way to
  pause anything that starts by itself, runs longer than 5 s and sits beside other
  content. A looping background always does. Style the button with the site's tokens and
  keep it reachable by keyboard with a visible focus ring.
- Without JS the visitor gets the poster, which is a complete page.

## Hosting

Put files in `public/media/` so they are served from the site's own origin (the strict
CSP allows `media-src 'self'` only). Cloudflare Pages serves them with range requests but
refuses any single file over 25 MiB. A background loop should be nowhere near that; a
long film that is goes to R2 on a domain the CSP lists, or to Cloudflare Stream when
adaptive streaming is needed (which means adding its hosts to the CSP).

## Release gates

- LCP at or under 2.5 s on a phone profile, with the poster as the LCP element.
- CLS at or under 0.1: `width` and `height` on the video, so nothing moves when it starts.
- Reduced motion and data saver: no playback and no video bytes until the visitor asks.
- The pause control works by keyboard, and its label says what pressing it will do.
- Copy over the video passes contrast on the brightest frame.
- Checked on a real iPhone, including Low Power Mode, where muted video may still wait
  for a tap: the poster must stand on its own.

## Related

`scroll-video-scrub` (video driven by scroll), `scroll-story-site` (chapters around the
film), `hero-loop-background` and `hero-masked-video-type` (hero treatments built on a
loop), `accessible-animation`, `immersive-ux` (qadri-design: when the page adds sound or 3D).
