---
name: immersive-ux
description: "Entry point for immersive web experiences: pages and apps that feel like a place, not a document. Covers scroll stories, 3D and WebGL scenes, ambient sound, haptics, cursor and gesture play, and WebXR. Sets the immersion level, writes the sensory brief, sends each layer to the right specialist skill, and supplies what those skills leave out: UX sound design, web haptics, comfort for vestibular-sensitive visitors, device tiers and the release checklist. Use for immersive, experiential, cinematic, spatial, interactive-story or award-style sites, brand worlds, product showcases and virtual tours, and to review an immersive page that feels gimmicky, nauseating, slow or inaccessible."
---

# Immersive UX

An immersive page makes the visitor feel *somewhere*. It does this by giving them one
consistent world that reacts to what they do. Effects that don't serve that world are noise.
This skill decides how far to go, routes each layer to a specialist skill, and holds the
rules that keep the result comfortable, fast and accessible.

## 1. Pick the immersion level first

Choose the lowest level that delivers the brief. Each level up costs performance, build
time and accessibility risk.

| Level | What it is | Typical stack | Route to |
|---|---|---|---|
| 0 Crafted | Static page with depth: grain, layered type, hover states that feel physical | CSS only | `micro-interaction`, `noise-grain-texture`, `design-motion-principles` |
| 1 Responsive | The page answers the visitor: reveals, magnetic cursor, page transitions | CSS + small JS, View Transitions | `custom-cursor-systems`, `magnetic-cursor-interactions`, `astro-view-transitions`, `page-transition-choreography` |
| 2 Story | Scroll drives a narrative: pinned chapters, scrubbed video, parallax | Lenis + GSAP ScrollTrigger | `scroll-story-site` (router), `scroll-video-scrub`, `web-video-backgrounds` |
| 3 World | A real-time 3D scene the visitor moves through or handles | Three.js / R3F, glTF | `scroll-world`, `cinematic-3d-story`, `threejs-skill-router`, `hero-gltf-product-showcase`, `spline-interactive` |
| 4 Spatial | Works in a headset or AR on a phone | WebXR, model-viewer | `threejs-impl-xr`, `aframe-webxr`, `model-viewer-ar`, `immersive-xr-comfort` (required) |

Sound and haptics are not levels. They can be added to any level, and they are always off
by default (section 4).

Every layer ships from the site's own origin: libraries from npm and bundled, fonts,
models, video and audio self-hosted. The sites run a strict CSP, so a CDN script tag or a
hotlinked asset is simply blocked.

## 2. Write the sensory brief before code

Before building anything, write this and show it in one block:

- **World**: one sentence on the place the visitor is in ("a dark workshop lit by one lamp").
- **Visitor's role**: watcher, explorer or operator. This decides how much control they get.
- **Arc**: arrival, three to five beats, then the payoff. Put the strongest moment at the
  end and keep the exit clean (`peak-end-rule`).
- **Layers**: for each one (visual, motion, sound, touch, cursor), say what it does and
  which skill builds it.
- **Fallback**: what a visitor with reduced motion, no WebGL, a slow phone or no JS sees.
  This must be a complete page, not an apology.
- **Action**: the one thing the page exists to get done (enquire, buy, book). Immersion
  that hides it has failed (`website-type-playbooks`).

## 3. Rules that hold at every level

**Presence comes from consistency, not from effect count.** Use one light direction, one
motion personality (easing, speed) and one palette across every scene. Three effects that
agree beat ten that don't (`motion-art-direction`).

**The visitor is in control.**
- Don't take over scrolling. Smooth scroll is fine; snapping, speed changes and blocked
  native scroll are not. Keyboard, scrollbar and find-in-page must still work.
- Never move the camera when the visitor didn't ask. Scroll-driven camera paths count as
  asked, but autoplay fly-throughs don't.
- Anything that moves for more than 5 seconds needs a pause control (WCAG 2.2.2).
- Every drag or gesture (orbit a model, swipe a gallery, drag to explore) also works with
  a single click or tap and with keys (WCAG 2.5.7, 2.5.1). Controls are at least 24 by
  24 CSS px (2.5.8), and a sticky bar or canvas never covers the focused element (2.4.11).

**Comfort.** These trigger vestibular discomfort on the web, so cap them:
- Large-scale zoom or dolly tied to scroll, which most often makes people feel sick. Keep
  scale change per screen of scroll under about 1.5x.
- Background and foreground layers moving in opposite directions, and parallax depth
  ratios beyond about 0.3.
- Spinning or rolling the horizon. Keep it level.
- Full-viewport flashes: no more than 3 a second (WCAG 2.3.1).
- With `prefers-reduced-motion: reduce`, replace movement with cuts and crossfades. Keep
  the content and the story. Hiding the effect without a replacement leaves holes
  (`accessible-animation`).

**Readable at every frame.** Text over moving imagery needs a scrim or a solid plate that
meets 4.5:1 against the *brightest* frame, not the average.

**Content is real HTML.** Headings, copy and calls to action live in the DOM, not inside a
canvas or a video. That way search, screen readers, AI answer engines and no-JS visitors
all get the story.

## 4. Sound (the layer the other skills skip)

Sound gives immersion more than any visual effect can, and it annoys visitors faster than
anything else. Rules:

- **Always opt-in.** Start muted, and show a clear sound toggle in the header with a
  visible on/off state and an accessible name ("Sound: off"). Store the choice in
  `localStorage`. Browsers block audio before a user gesture anyway.
- **Use the Web Audio API**, not `<audio>` tags, for anything interactive. Create one
  `AudioContext` on the first toggle and `resume()` it there.
- **Two beds at most.** One ambient loop about 24 dB below the UI cues, and short UI
  cues of 30 to 150 ms for hover, press and chapter change. Crossfade beds over about 1.5 s
  between scenes, and never hard-cut them.
- **Make cues fit the world.** A wooden tick suits a workshop, a soft glass ping suits a
  spa. No stock "whoosh" on every scroll.
- **Spatial audio** (a PannerNode in 3D scenes) for sources the visitor can see. Every
  sound that carries information also needs a visual equivalent (`threejs-impl-audio`).
- **Respect the page.** Duck or pause on `visibilitychange`, pause when a video with sound
  plays, and never play anything when the visitor hasn't opted in.
- **Budget.** Under about 300 KB of audio on first load. Use Opus or AAC, short loops that
  loop seamlessly, and lazy-load per chapter.
- Generated or licensed audio only, self-hosted. Record the source of each file in the
  repository (`ai-music-and-sound`, in the social-media-skills plugin when installed, can
  generate beds).

## 5. Haptics

- `navigator.vibrate()` works in Chrome and other Chromium browsers on Android. Safari has
  never implemented it, so it does nothing on any iPhone. Feature-detect
  (`'vibrate' in navigator`), and treat it as a bonus.
- Use 8 to 20 ms taps for confirmations and nothing longer than 50 ms. Never vibrate on
  scroll or on a timer.
- Haptics are never the only signal. Tie them to the same setting as sound, or to their
  own toggle, and keep them off when sound is off unless the visitor turned them on.
- In WebXR, use `gamepad.hapticActuators` for controller pulses of 0.1 to 0.3 s at medium
  intensity (`immersive-xr-comfort`).

## 6. Device tiers and budgets

Decide the tier at runtime and build each scene for all three:

| Tier | Detect | Gets |
|---|---|---|
| High | WebGL2, fine pointer, no `saveData`, and `deviceMemory` of 8 where the browser reports it | Full scene, post-processing, sound available |
| Mid | WebGL2, phone or tablet | Fewer particles and lower DPR (cap at 1.5), no post-fx, baked lighting |
| Low | No WebGL, `saveData`, reduced motion, or a slow first frame | Level 0 or 1 version: posters instead of scenes, CSS reveals |

- `navigator.deviceMemory` and `navigator.connection.saveData` exist only in Chromium
  (and `deviceMemory` tops out at 8). Safari and Firefox report neither, so the first guess
  is only a guess: measure, then correct.
- Hold 60 fps on a mid-range Android phone, not just on the dev laptop. If the median
  frame time over the first 2 s is above 20 ms, drop a tier automatically.
- Core Web Vitals at "good": LCP at or under 2.5 s on 4G, INP at or under 200 ms, CLS at
  or under 0.1. Show a poster frame straight away and load the scene after it. Shader
  compiles and asset parsing on the main thread are what break INP: do them in idle time
  or a worker, never inside a click or key handler.
  Don't block the page on a loading screen, and if one is unavoidable, cap it at 2 s with a
  real progress indicator (`loading-states`).
- Pause rendering when the canvas is off-screen (IntersectionObserver) and when the tab is
  hidden.
- Phone specifics: `scroll-mobile-performance-strategy`, `threejs-performance`,
  `fixing-motion-performance`.

## 7. Spatial and XR

For level 4, load `immersive-xr-comfort` (Meta's official design guidance) and treat its
checklist as a release gate. Points that matter for the web:
- Offer "Enter VR/AR" as an option on a page that works fully in 2D. Never make the headset
  the only way in.
- Put UI 1 to 2 m away, and make text at least 1 degree of visual arc. Never lock UI to the
  head.
- Use teleport and snap turn by default, and make smooth locomotion opt-in with a vignette.
- For AR product views on phones, `<model-viewer>` with `ar` beats a custom WebXR session
  (`model-viewer-ar`). Install `@google/model-viewer` from npm; do not load it from a CDN.
- iPhone Safari has no WebXR. There, AR means Quick Look through `<model-viewer>` with a
  USDZ file, which is one more reason the 2D page has to be complete.

## 8. Release checklist

Run this before calling an immersive page done:

- [ ] The sensory brief exists, and the page matches it.
- [ ] The main action is visible and usable within the first screen and at the end.
- [ ] Reduced motion shows the full story with no movement. Check it with the OS setting on.
- [ ] Without JS and without WebGL, every heading, all the copy and the call to action are present.
- [ ] Keyboard only: every control can be reached, focus is visible and not covered, there
      are no traps inside a canvas, and every drag has a click or key alternative.
- [ ] Sound starts off, the toggle is labelled, the choice is remembered, and it pauses
      when the tab is hidden.
- [ ] Holds 60 fps on a mid-range phone, the tier drop works, and LCP is at or under 2.5 s,
      INP at or under 200 ms and CLS at or under 0.1.
- [ ] Nothing flashes more than 3 times a second, nothing moves for over 5 s without a
      pause, and the horizon stays level.
- [ ] Text contrast is at least 4.5:1 against the brightest frame behind it.
- [ ] `scroll-audit` passes for scroll pages, `scroll-video-scrub`'s `check-scrub.mjs` passes
      for scrubbed films, and `immersive-xr-comfort` passes for XR.
- [ ] No request leaves the site's own origin for a script, font, model, video or sound.
- [ ] Checked visually in a real browser at 360 px and on desktop, not just compiled.
