---
name: scroll-story-site
description: "Plan and build a storybook-style scroll homepage that tells an animated story as the visitor scrolls: smooth scrolling, pinned chapters, scrubbed video or image sequences, parallax depth layers, kinetic type and page transitions. Written for Astro + Tailwind 4 static sites (QADRI template) but the engine works anywhere. Routes to the specialist skills for each technique and supplies the integration glue none of them cover: Lenis + GSAP ScrollTrigger inside Astro's ClientRouter, cleanup between navigations, reduced-motion and no-JS fallbacks, phone budgets. Use for scrollytelling, cinematic or Apple-style scroll pages, awwwards-style landing pages, an animated story homepage, or when such a page jitters, leaks animations after navigation or is slow on phones."
---

# Scroll story site

A scroll story is a page split into **chapters**. Each chapter pins, plays one idea
driven by scroll progress, then releases. The craft is mostly editorial: the
technique serves the beat, not the other way round.

## 1. Write the brief as a shot list before any code

Vague briefs ("a cool animated landing page") give generic fade-ups. A brief that reads
like a director's shot list gives a page people remember. Write this down first, show
it to the user, and build from it. It is also the prompt for any sub-agent.

```markdown
# <Site>: build brief

## The idea (one sentence the whole page serves)
"Scroll IS the descent: from above the clouds to a table set at sea."

## Stack and rules
<stack> + GSAP ScrollTrigger + Lenis. All copy, brand and media paths in one config
file. Content readable with JS off; reduced motion shows each chapter's end state.

## Signature moment
The one beat a visitor screenshots or sends to a friend, and the chapter it lives in.

## Chapters
| # | Job (why it exists) | What the visitor sees | The line they read | Motion (exact) | Technique / skill | Asset |
|---|---|---|---|---|---|---|
| 1 | Hook | Clouds part, ship far below | "Leave the shore behind." | Scrubbed film, 300svh, heavy ease 0.08; line in at 5%, out at 80% | `scroll-video-scrub` | descent.mp4 (or labelled placeholder) |
| 2 | ... | ... | ... | ... | ... | ... |

## Gotchas this build must avoid
The technical traps for the techniques chosen (each technique skill lists its own).
Copy them here so the first build is the good build.

## Done means
The verification each chapter must pass (section 5), at 1440px and 360px.
```

Rules for the chapter list:

- **4-7 chapters, one primary technique each** (table below). Two heavy techniques in one
  chapter is the most common way these pages get slow and noisy.
- **Vary the motion.** No two neighbouring chapters use the same technique, and nothing
  defaults to fade-up-on-enter. Quiet typographic chapters between heavy ones make the
  heavy ones land.
- **Describe hard motion exactly**: what is pinned, for how many svh, what is scrubbed,
  what triggers it, what it eases toward. Leave styling latitude, never motion latitude.
- **Real assets or labelled placeholders.** A brief with the actual footage and photos
  beats any description. When one is missing, render a placeholder that names what goes
  there, so layout and motion still read.
- **Build and verify one chapter at a time**, in order. Don't scaffold all of them first.

| Beat needs | Technique | Load this skill |
|---|---|---|
| Camera moves through filmed or rendered footage | Scrubbed video | `scroll-video-scrub` (tested engine, encode and check scripts) |
| Footage that plays by itself behind a chapter | Looping background video | `web-video-backgrounds` |
| Same, but needs transparency, frame-exact sync or more than ~10 s | Scrubbed frame sequence | `scroll-film`, `image-sequence-scrubbing` |
| A whole world built from nothing to finished, as a film (vision to completion) | One procedural three.js world on a story clock, dissolving into photoreal plates | `cinematic-3d-story` (qadri-3d) |
| Real-time 3D object turning or exploding | Three.js / R3F on a pinned canvas | `threejs-fundamentals`, `react-three-fiber`, `build-threejs-scroll-worlds` (qadri-3d: `threejs-product-viewer`, `threejs-splats`) |
| Layers sliding at different depths | Parallax depth layers | `parallax-depth-systems`, `scroll-parallax-layers-depth`, `threejs-parallax` |
| A sentence that builds word by word | Scrubbed word reveal / SplitText | `scroll-scrubbed-word-reveal`, `gsap-splittext-kinetic-type`, `gsap-text`, `scroll-text-highlight-reading` |
| Several panels in a row | Horizontal pinned scroll | `horizontal-scroll-scenes` |
| A line or route being drawn | SVG path draw | `gsap-svg-draw-morph`, `gsap-svg`, `svg-animation` |
| Image opens up / wipes in | Masked or clip-path reveal | `masked-reveal`, `reveal-hover-effect` |
| Section-to-section hand-off | Shader or curtain transition | `scroll-shader-transition-sections`, `paper-cinder-transition` |
| Numbers, a timeline, a process | Pinned chapter with steps | `scroll-chapter-pinned-story`, `sticky-pinning-sequences`, `scroll-progress-timeline` |
| Data story | Scroll-stepped charts | `chart-animation`, `d3js-skill` (qadri-build) |

Whole-page references to read once per project: `cinematic-scroll-storytelling`,
`cinematic-gsap-lenis-motion-system`, `motion-agent-scrollytelling`,
`narrative-scrollytelling` (accessibility-first), `build-awwwards-quality-sites`.
Art direction and pacing: `motion-art-direction`, `shot-composition`, `design-motion-principles`.
If the brief also wants sound, a 3D world or XR, start from `immersive-ux` (qadri-design): it
sets the immersion level and the comfort limits, then routes back here for the scroll layer.
Not sure the site should be a scroll story at all? `website-type-playbooks` says which
kinds of site earn one.

## 2. Pick the engine by weight

1. **CSS only** (`css-scroll-driven-animations`, `scroll-native-css-timeline-page`): reveals,
   progress bars, simple parallax. `animation-timeline: view()` runs off the main thread.
   Chrome 115+, Safari 26+ and Firefox 159+ (October 2026) support it, so it is Baseline
   newly available, not yet widely available: keep the `@supports (animation-timeline: view())`
   wrap so older browsers show the end state. Give the animation a non-zero duration
   (`animation-duration: 1ms`); Firefox does not apply a scroll timeline to a zero-duration
   animation. Use this first.
2. **GSAP ScrollTrigger + Lenis**: pinning, scrubbed timelines, SplitText, anything chained.
   GSAP and all its plugins (SplitText, ScrollSmoother, MorphSVG, DrawSVG) are free for
   commercial use under GSAP's own licence (not MIT). Lenis is MIT.
3. **Canvas / WebGL** on top of 2 only for beats that need it, lazy-loaded.

Don't mix Lenis with ScrollSmoother or Locomotive. Pick one smooth scroller.

## 3. Astro integration (the part other skills miss)

Animation is plain `<script>` in an `.astro` component. Astro bundles it, and the page
ships no React. Use a React island only when the beat is itself an R3F scene, and give
it `client:visible`.

`src/scripts/motion.ts` (tested on a live Astro 7 site):

```ts
/**
 * Smooth scroll + GSAP for pages that tell a story as you scroll.
 *
 *   startMotion(() => { ...create ScrollTriggers... });
 *
 * Everything `setup` creates runs inside gsap.matchMedia, so it is reverted in
 * one go: when the reader turns on reduced motion, and before an Astro
 * ClientRouter swap. With reduced motion nothing runs at all, and the page is
 * the plain document it was rendered as. Pages must read correctly that way.
 */
import Lenis from 'lenis';
import 'lenis/dist/lenis.css';
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { SplitText } from 'gsap/SplitText';

gsap.registerPlugin(ScrollTrigger, SplitText);

export { gsap, ScrollTrigger, SplitText };

export function startMotion(setup: () => void | (() => void)) {
  const run = () => {
    let lenis: Lenis | null = null;
    const tick = (t: number) => lenis?.raf(t * 1000);
    const mm = gsap.matchMedia();

    mm.add('(prefers-reduced-motion: no-preference)', () => {
      lenis = new Lenis({ autoRaf: false, lerp: 0.09 });
      lenis.on('scroll', ScrollTrigger.update);
      gsap.ticker.add(tick);
      gsap.ticker.lagSmoothing(0);
      document.documentElement.classList.add('motion-on');
      const cleanup = setup();
      return () => {
        if (typeof cleanup === 'function') cleanup();
        document.documentElement.classList.remove('motion-on');
        gsap.ticker.remove(tick);
        lenis?.destroy();
        lenis = null;
      };
    });

    // Webfonts and images change heights after first layout.
    window.addEventListener('load', () => ScrollTrigger.refresh(), { once: true });
    document.addEventListener('astro:before-swap', () => mm.revert(), { once: true });
  };
  // astro:page-load is dispatched only by the ClientRouter (on first load and
  // after each navigation). Without it, module scripts run once the DOM is
  // parsed, so start straight away.
  if (document.querySelector('[name="astro-view-transitions-enabled"]')) {
    document.addEventListener('astro:page-load', run);
  } else {
    run();
  }
}
```

In the page:

```astro
<section data-chapter class="relative h-[300svh]">
  <div class="sticky top-0 h-svh grid place-items-center">…</div>
</section>
<script>
  import { startMotion } from '../scripts/motion';
  import { gsap } from 'gsap';
  startMotion(() => {
    gsap.utils.toArray<HTMLElement>('[data-chapter]').forEach((el) => {
      gsap.timeline({ scrollTrigger: { trigger: el, start: 'top top', end: 'bottom bottom', scrub: true } })
        .from(el.querySelector('h2'), { yPercent: 40, opacity: 0 });
    });
  });
</script>
```

- Prefer CSS `position: sticky` in a tall section over `pin: true`. It needs no
  pin-spacer, survives Lenis, and degrades to a normal section without JS.
- `lenis/dist/lenis.css` is imported by the helper. Add the `motion-on` class checks in CSS
  for anything that should only look different while animating (dimmed steps, a caret).
- **Typing effects:** do not clip an inline span with `clip-path` because the text wraps and
  the last line is hidden. Split it with `SplitText.create(el, { type: 'chars' })` and scrub
  `autoAlpha` 0 to 1 with a stagger (`display: 'none'` with a zero duration does not render).
- **Horizontal pinned track:** keep the grid as the default markup, and have the script add
  an `is-horizontal` class that switches it to `display: flex; width: max-content`. Make a
  wrapper as tall as panel height + track travel, with the panel `position: sticky` inside it.
  Sticky fails under any ancestor with `overflow: hidden`, so put the overflow on the panel.
- `astro:page-load` is dispatched **only by the ClientRouter**. Without it the event never
  fires, so the helper above runs immediately instead. Do not just listen for the event.
- `gsap-astro` and `astro-view-transitions` cover persisted islands and `transition:name`.
  Page-to-page morphs belong to View Transitions (`view-transitions-api`,
  `web-animation-view-transitions`), not GSAP.

## 4. Non-negotiables

- **Content first.** Every headline and paragraph is in the HTML and readable with JS off.
  Motion only transforms what is already there. One `h1`, heading order intact (the
  template's `check-pages.mjs` enforces it).
- **Reduced motion.** With `prefers-reduced-motion: reduce`, no Lenis and no scrub:
  show each chapter's end state, swap scrubbed video for its poster frame. See `accessible-animation`.
- **Phones.** Set `overflow-x: clip` on `html` and `body`, never `overflow: hidden`, which
  breaks `position: sticky`. Test at 360px. Shorten chapters (`h-[200svh]` instead of 300), use
  portrait frame sets, cap canvas DPR at 2, and drop parallax layers to 2-3. See
  `scroll-mobile-performance-strategy`.
- **Budget.** Initial JS under ~120 KB gzip with GSAP + Lenis. Lazy-load frame sequences
  per chapter (`IntersectionObserver` with ~1 viewport rootMargin). Hero LCP stays a
  real `<img>` or poster with explicit `width`/`height`.
- **Strict CSP.** `gsap` and `lenis` come from npm and are bundled by Astro; no CDN script
  tags, no Google Fonts links (self-host fonts), all media under `public/`.
- **Keyboard.** Native scroll stays native: Space, Page Down, arrow keys, the scrollbar and
  find-in-page all work, and every link or button inside a pinned chapter is reachable by
  Tab with a visible focus ring that is not hidden behind a sticky layer (WCAG 2.4.11).
- **Animate only transform, opacity, filter, clip-path.** Never layout properties on scroll
  (`fixing-motion-performance`, `60fps-animation`).
- Colours come from `theme.css` tokens even inside canvases. Read them with `getComputedStyle`.

## 5. Verify

Run the build. Then scroll the page in Playwright or chrome-devtools: capture a
screenshot at 0%, 25%, 50%, 75% and 100% of each chapter (`frame-capture`), at 1440px
and at 360px, plus one pass with `reducedMotion: 'reduce'`. For every scrubbed film, run
`scroll-video-scrub`'s `check-scrub.mjs`: it proves each film scrubs and paints, instead of
trusting a preview tab, which pauses animation when hidden. Run the motion review
skills (`scroll-audit`, `emil-review-animations`) before calling it done.

Release gates, measured on the built site with a mid-range phone profile:

- LCP at or under 2.5 s, INP at or under 200 ms, CLS at or under 0.1 (the Core Web Vitals
  "good" thresholds). Pinned chapters cause CLS when a pin-spacer or a late font changes
  section height, and INP suffers when scroll handlers do layout work.
- Reduced motion: every chapter shows its end state, with all copy present.
- JS off: every heading, paragraph and call to action is in the page.
- Text over media passes 4.5:1 (3:1 for large text) on the brightest frame behind it.
- No console errors, and no horizontal scroll at 360px.
