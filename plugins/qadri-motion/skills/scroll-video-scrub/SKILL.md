---
name: scroll-video-scrub
description: "Tested engine for scroll-scrubbed video: a film that plays forward and back with the scroll, as if the visitor holds the camera. Ships a framework-free TypeScript scrub (GSAP ScrollTrigger, works with Lenis, Astro, Next.js or plain HTML), an ffmpeg encode script that makes every frame a keyframe and a portrait cut for phones, and a Playwright check that proves the film really scrubs on desktop, on a touch phone and with reduced motion. Covers clip direction, the readyState and seeking gates, the iOS play/pause unlock, frame-rate-independent easing, lazy sources, Range-request servers and text on film. Use for any scroll-scrubbed hero or chapter, Apple-style product films, or when a scrubbed video judders, freezes on its poster on iPhone, stalls while loading or will not seek."
---

# Scroll-scrubbed video

The visitor scrolls and the film moves with them, forwards and back. Done well it is
the most expensive-feeling effect on the web; done badly it judders, freezes on the
poster on iPhone, or stalls halfway. Everything in `scripts/` has been run and passes
`check-scrub.mjs` on desktop, a touch phone and reduced motion.

## 1. The clip decides everything

The film carries the chapter, so direct it like a shot, not a stock loop:

- **One continuous camera move, no cuts.** Push in, pull back, descend, orbit, reveal.
  Scroll turns it into the visitor's own move, so the move *is* the story beat.
- **5-10 seconds.** Scroll stretches it. Longer clips mean bigger files, not better pages.
- **Something changes.** A space fills, a product assembles, light shifts from dawn to
  dusk, a pour fills a glass. A static scene with a drifting camera is wallpaper.
- **Land on a composed final frame.** The chapter rests there while its copy reads.
- **Leave quiet space where the copy goes** (usually lower left or one third).

Generating it (Veo, Kling, Runway, Luma: `generative-media-skills`) works
when the prompt names one subject, one camera move and what must not happen:

```
[Shot size], 16:9, 8 seconds. [One subject and the change it goes through].
The camera [one move: drifts down / pushes in slowly / orbits left] as [the change].
[Light and mood]. One continuous shot, no cuts, no text, no logos, no people entering
the frame, no camera shake, no morphing objects.
```

Reject any take with a cut, a watermark, morphing geometry, flicker or less than 1080p.
Check for cuts with ffmpeg, not by eye: `ffmpeg -i clip.mp4 -vf "select='gt(scene,0.12)',metadata=print" -an -f null - 2>&1 | grep pts_time`
prints nothing for a continuous shot.

The workflow that produced the reference build's photoreal films (`examples/oriel/film/ai-films.md`):
1. Generate one **anchor still** of the finished subject in its best light. It becomes the
   poster and closing image, and its description is reused word for word in every video
   prompt so the subject stays the same across films (the Gemini video tool takes text only).
2. Generate each 8 s clip, then check it for cuts and make a 6-frame contact sheet.
3. Fix lighting with a grade before paying for a retake (a masked ffmpeg grade turned
   day-lit sand into night in the reference build).
4. Budget size: real footage all-intra is roughly 2x CG. 1280 wide, CRF 30 is a good start.
Through Composio the Gemini key must have billing on; the free tier allows zero image or
video generations on these models.
For a real product, a 3D render (`blender-web-pipeline`, `cinematic-3d-story`) beats a
generated clip: it is exact and on-brand.

**Video or image sequence?** Use video (this skill) for photographic footage up to
about 10 s. Use a frame sequence (`scroll-film`, `image-sequence-scrubbing`) when you
need transparency, frame-perfect sync with other elements, or more than about 10 s.

## 2. Encode: every frame a keyframe

A normal encode stores a full picture every few seconds and only the changes between.
A seek then has to rebuild from the last full picture, and the scrub judders. Encode
all-intra instead:

```bash
bash scripts/encode-scrub.sh raw.mov public/film/descent        # descent.mp4 + descent.jpg
bash scripts/encode-scrub.sh raw.mov public/film/descent 0.45   # + descent-portrait.mp4/.jpg,
                                                                #   9:16 crop centred at 45% across
```

It drops audio (sound is noise when scrubbed), writes H.264 high profile, `-g 1 -bf 0`,
`+faststart`, a poster from the first frame, and fails if any frame is not a keyframe.
Budget: 2-6 MB per 8 s landscape film, about 30 MB of film for the whole page. Lower
`WIDTH`, raise `CRF` or shorten the clip if the script warns.

## 3. Markup

```html
<section data-scrub class="relative h-[300svh]">
  <div class="sticky top-0 h-svh overflow-hidden">
    <img src="/film/descent.jpg" alt="" width="1600" height="900"
         class="absolute inset-0 size-full object-cover" fetchpriority="high">
    <video src="/film/descent.mp4" poster="/film/descent.jpg" muted playsinline preload="auto"
           aria-hidden="true" class="absolute inset-0 size-full object-cover"></video>
    <div data-copy class="absolute bottom-[10svh] left-[6vw] max-w-[32ch]">…</div>
  </div>
</section>
```

- The poster `<img>` is the LCP element and the reduced-motion and no-JS fallback. Only the
  first chapter's poster gets `fetchpriority="high"`; later ones get `loading="lazy"`.
- Films and posters are self-hosted under `public/` (strict CSP: `media-src 'self'`), and
  `gsap` comes from npm, never a CDN tag.
- Chapters below the fold use `data-src` (and `data-src-portrait`) instead of `src`, with
  `preload="none"`: the engine sets the source one viewport early and picks the portrait
  cut at or below 3:4. Give the poster a matching `<picture>` with a portrait `<source>`.
- **`overflow-x: clip` on `html` and `body`, never `overflow: hidden`.** Hidden turns the
  body into a scroll container and silently breaks `position: sticky`, mostly on phones.
- Height sets the pace: 250-400svh on desktop, 200svh on phones. More height, slower film.

## 4. The engine

Copy `scripts/scrub.ts` into the project (`src/scripts/scrub.ts`). It needs `gsap`.

```ts
import { startMotion } from './motion';          // scroll-story-site helper (Lenis + matchMedia)
import { videoScrub } from './scrub';

startMotion(() => {
  const stops = [...document.querySelectorAll<HTMLVideoElement>('[data-scrub] video')]
    .map((v) => videoScrub(v));                  // options: { ease, start, end, trigger }
  return () => stops.forEach((stop) => stop());
});
```

In React or Next.js call it in `useEffect` (or `useGSAP`) and return the cleanup.

What it does, and why each part is there:

| Behaviour | Why |
|---|---|
| Reads `ScrollTrigger.progress` every tick, converts it to a time | Never stale: metadata arriving late or a resize can't leave the film on the wrong frame |
| Eases toward the target (`ease: 0.14` of the gap per 60 Hz frame, corrected for 120 Hz) | Gives the film weight instead of stepping. 0.08 feels heavy and cinematic, 0.25 snappy, 1 locks it to the scroll |
| Skips while `readyState < 2` or `video.seeking` | Seeking while the file downloads aborts the download; queuing seeks makes Safari and Firefox fall behind |
| Stops 0.05 s before the end | Seeking to the exact end shows a black frame in some browsers |
| Snaps to the right frame on first data | A reload halfway down the page starts on the correct frame instead of sweeping from 0 |
| `play()` then `pause()` on load, retried on first touch or key | iOS Safari paints no seeked frame until the video has played once; Low Power Mode refuses until a gesture |
| Re-unlocks after setting a lazy source | A new source resets the decoder |
| Does nothing under reduced motion | The poster stays as a still. Content must read that way |

## 5. Words on the film

Tie copy to the same section progress with a scrubbed timeline, so it is choreographed
with the film rather than with time. Positions are fractions of the chapter:

```ts
gsap.timeline({ scrollTrigger: { trigger: section, start: 'top top', end: 'bottom bottom', scrub: true } })
  .fromTo(copy, { autoAlpha: 0, y: 40 }, { autoAlpha: 1, y: 0, duration: 0.15 }, 0.05)
  .to(copy, { autoAlpha: 0, y: -40, duration: 0.15 }, 0.8);
```

- Time each line to a moment in the film (the glass fills, the door opens), not to
  round numbers. Scrub to that frame, note the progress, put the line there.
- Keep a soft gradient scrim behind copy so it reads on every frame, and check contrast
  on the brightest frame, not the poster.
- One idea per film. Headline plus one line; move longer copy to the next chapter.
- For kinetic type on film use `gsap-splittext-kinetic-type` or `scroll-scrubbed-word-reveal`.

## 6. Verify: prove it, don't eyeball it

Hidden or background preview tabs pause animation frames, so watching proves nothing.
With the dev or preview server running:

```bash
node scripts/check-scrub.mjs http://localhost:4321/
```

It wheel-scrolls through every `[data-scrub] video` (so Lenis behaves as it does for a
person) and fails unless, on desktop and on a 390px touch phone, the time rises at 0, 25,
50, 75 and 100%, falls on the way back, a different frame is *painted* at each step, the
end lands on the last frames, and nothing errors. It also measures:

- **Smoothness:** one continuous scroll, sampled every frame; it fails if the film freezes for
  more than 250 ms while the page moves (measured twice before failing).
- **Contrast:** every line of text in the section, against the real pixels behind it at each
  step, with the text hidden for the measurement; WCAG 4.5:1, or 3:1 for large text (24 px,
  or 18.66 px bold). Over real footage this is what catches copy that reads on the poster
  but not on frame 140. Text colours in any CSS format (oklch tokens included) are resolved.
- **First frame:** how long the first film takes to show a frame.
- **Reduced motion:** the film must stay still and the copy must still pass contrast.

A pass on all three runs is the release gate for a scrubbed chapter. The checker also names
the most confusing failure: **a server that ignores Range requests (200 instead of 206)
makes video unseekable**. Python's `http.server` does this. For a static folder,
`npx http-server dist -s` works. It needs `playwright` installed in the project it is run
from (`npm i -D playwright && npx playwright install chromium`).

Then open it on a real iPhone over the network (`npm run dev -- --host`) and scroll. That
is the one test headless Chromium cannot replace: every iOS browser decodes with WebKit.

## 7. Making it unforgettable

The engine is the floor. What makes people stop is direction:

- **Scroll is the camera.** Pick a move the visitor could not make themselves: through
  the window, down from the clouds, inside the watch.
- **Contrast the chapters.** A scrubbed film hits hardest between quiet, typographic
  chapters. Two films back to back cancel each other out.
- **Hand-offs.** End the film on a frame whose colour or shape the next chapter picks up
  (a mask, a matching colour field, `scroll-shader-transition-sections`).
- **Weight.** Tune `ease` per film: heavy for luxury and architecture, lighter for product.
- **Honest preloader**, if there is one: show `video.buffered` progress, not a fake bar.

## Reference build

`examples/oriel/` is a complete one-page site made with this skill: two films rendered
from a procedural three.js scene (no stock footage), the page, a single-file build for
claude.ai Artifacts (films inlined as `data:` URIs, which are in memory and always
seekable) and the lessons from building it. Start a new template site by copying its
structure, not its content: write a new shot-list brief (`scroll-story-site`), new films,
new copy.

## Related

`scroll-story-site` (chapter planning, Lenis + Astro glue), `web-video-backgrounds`
(looping background video that plays by itself), `scroll-film` and `image-sequence-scrubbing`
(frame sequences), `cinematic-3d-story` (qadri-3d: a live three.js world with films as
plates), `immersive-ux` (comfort limits for scroll-tied camera moves), `hero-video-scrub-apple`
and `scroll-video-website` (vendored alternatives; check their code against section 4
before using it), `accessible-animation`, `scroll-mobile-performance-strategy`.

Written for this library. The general techniques are long-standing web practice; the
public SmartDuke Studio scroll-video tutorial was one reference. No third-party code is
included.
