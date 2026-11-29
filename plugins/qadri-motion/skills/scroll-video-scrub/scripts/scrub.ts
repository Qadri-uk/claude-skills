/**
 * Scroll-scrubbed video: the film plays forward and back with the scroll.
 *
 *   <section data-scrub class="relative h-[300svh]">
 *     <div class="sticky top-0 h-svh overflow-hidden">
 *       <img src="/film/pour.jpg" alt="" width="1600" height="900" class="absolute inset-0 size-full object-cover">
 *       <video src="/film/pour.mp4" poster="/film/pour.jpg" muted playsinline preload="auto"
 *              class="absolute inset-0 size-full object-cover"></video>
 *     </div>
 *   </section>
 *
 *   const stop = videoScrub(section.querySelector('video')!);
 *
 * Below the fold, use data-src (and optionally data-src-portrait) instead of src:
 * the film starts downloading one viewport before it is needed.
 *
 * Returns a cleanup function. Call it inside startMotion / gsap.matchMedia so it
 * is reverted with everything else. With reduced motion it does nothing, and the
 * poster stays as a still.
 */
import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';

gsap.registerPlugin(ScrollTrigger);

export interface ScrubOptions {
  /** Element whose scroll progress drives the film. Default: closest [data-scrub], else parent. */
  trigger?: Element;
  start?: string;
  end?: string;
  /**
   * Share of the gap to the scroll position closed per 60 Hz frame. Lower feels
   * heavier. 1 locks the film to the scroll. Corrected for 120 Hz screens.
   */
  ease?: number;
  /** Portrait source is used at or below this aspect ratio (width / height). */
  portraitBelow?: number;
}

/** Last seek stops this far before the end: seeking to the very end shows a black frame in some browsers. */
const END_PAD = 0.05;
/** Don't seek for less than about a third of a frame at 30 fps. */
const MIN_SEEK = 0.01;

export function videoScrub(video: HTMLVideoElement, opts: ScrubOptions = {}): () => void {
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return () => {};

  const { start = 'top top', end = 'bottom bottom', ease = 0.14, portraitBelow = 0.75 } = opts;
  const trigger = opts.trigger ?? video.closest('[data-scrub]') ?? video.parentElement!;

  video.muted = true; // required for the iOS play()/pause() unlock
  video.playsInline = true;
  video.preload = 'auto';

  let duration = 0;
  let current = 0;
  let primed = false;
  const onMeta = () => {
    duration = Number.isFinite(video.duration) ? video.duration : 0;
  };
  video.addEventListener('loadedmetadata', onMeta);
  video.addEventListener('durationchange', onMeta);

  // Lazy source: set it one viewport before the section arrives.
  let io: IntersectionObserver | undefined;
  const lazy = video.dataset.src;
  if (lazy && !video.getAttribute('src')) {
    const portrait = video.dataset.srcPortrait;
    io = new IntersectionObserver(
      ([entry]) => {
        if (!entry.isIntersecting) return;
        io!.disconnect();
        video.src = portrait && innerWidth / innerHeight <= portraitBelow ? portrait : lazy;
        unlock(); // the new source resets the decoder
      },
      { rootMargin: '100% 0px' },
    );
    io.observe(trigger);
  } else if (video.readyState >= 1) {
    onMeta();
  }

  // iOS Safari will not paint a seeked frame until the video has played once.
  // A muted inline video may play without a gesture, except in Low Power Mode,
  // so retry on the first touch.
  const gestures = ['touchstart', 'pointerdown', 'keydown'] as const;
  let unlocked = false;
  function unlock() {
    unlocked = true;
    const p = video.play();
    const settle = () => {
      video.pause();
      if (duration) video.currentTime = current;
    };
    if (p) p.then(settle).catch(() => { unlocked = false; });
    else settle();
  }
  const onGesture = () => {
    if (!unlocked) unlock();
  };
  if (!lazy || video.getAttribute('src')) unlock();
  gestures.forEach((g) => addEventListener(g, onGesture, { passive: true }));

  const st = ScrollTrigger.create({ trigger, start, end });

  // gsap.ticker passes (time, deltaTime ms). Frame-rate independent damping.
  const tick = (_t: number, dt: number) => {
    // readyState < 2: seeking while the file downloads aborts the download.
    // seeking: wait for the last seek to land instead of queueing more.
    if (!duration || video.readyState < 2 || video.seeking) return;
    const target = st.progress * Math.max(0, duration - END_PAD);
    if (!primed) {
      // Reloaded halfway down the page: start on the right frame, don't sweep to it.
      primed = true;
      current = target;
    }
    const k = 1 - Math.pow(1 - ease, Math.min(dt, 100) / (1000 / 60));
    current += (target - current) * k;
    if (Math.abs(target - current) < 0.002) current = target;
    if (Math.abs(video.currentTime - current) > MIN_SEEK) video.currentTime = current;
  };
  gsap.ticker.add(tick);

  return () => {
    gsap.ticker.remove(tick);
    st.kill();
    io?.disconnect();
    gestures.forEach((g) => removeEventListener(g, onGesture));
    video.removeEventListener('loadedmetadata', onMeta);
    video.removeEventListener('durationchange', onMeta);
  };
}
