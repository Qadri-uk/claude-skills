import { gsap } from 'gsap';
import { ScrollTrigger } from 'gsap/ScrollTrigger';
import { videoScrub } from '../../../scripts/scrub';

declare const Lenis: any;

// Each film's sky: the time and sun angle the footage shows at each point of the scroll.
const CLOCKS = {
  arrival: { from: 18 * 60 + 58, to: 19 * 60 + 26, sunFrom: 3, sunTo: -3.5 },
  night: { from: 21 * 60 + 58, to: 22 * 60 + 34, sunFrom: -14, sunTo: -21 },
} as const;
const phase = (e: number) =>
  e > 0 ? 'Golden hour' : e > -6 ? 'Civil twilight · blue hour' : e > -12 ? 'Nautical twilight' : e > -18 ? 'Astronomical twilight' : 'Astronomical night';
const hhmm = (m: number) => `${String(Math.floor(m / 60) % 24).padStart(2, '0')}:${String(Math.floor(m % 60)).padStart(2, '0')}`;

const $time = document.getElementById('clock-time')!;
const $sun = document.getElementById('clock-sun')!;
const $phase = document.getElementById('clock-phase')!;
function setClock(name: keyof typeof CLOCKS, p: number) {
  const c = CLOCKS[name];
  const e = c.sunFrom + (c.sunTo - c.sunFrom) * p;
  $time.textContent = hhmm(c.from + (c.to - c.from) * p);
  $sun.textContent = `${e >= 0 ? '+' : '−'}${Math.abs(e).toFixed(1)}°`;
  $phase.textContent = phase(e);
}

// Waiting list: nothing leaves the page.
document.getElementById('wait')!.addEventListener('submit', (ev) => {
  ev.preventDefault();
  const input = document.getElementById('email') as HTMLInputElement;
  const note = document.getElementById('wait-note')!;
  note.textContent = input.checkValidity()
    ? 'Thanks. This is a demo page, so nothing was sent.'
    : 'Enter an email address like name@example.com.';
});

const mm = gsap.matchMedia();
mm.add('(prefers-reduced-motion: no-preference)', () => {
  const lenis = new Lenis({ lerp: 0.09 });
  lenis.on('scroll', ScrollTrigger.update);
  const raf = (t: number) => lenis.raf(t * 1000);
  gsap.ticker.add(raf);
  gsap.ticker.lagSmoothing(0);

  const stops: (() => void)[] = [];
  document.querySelectorAll<HTMLElement>('[data-scrub]').forEach((section) => {
    stops.push(videoScrub(section.querySelector('video')!, { ease: section.dataset.clock === 'arrival' ? 0.1 : 0.12 }));

    // Copy: the headline is there from the first frame and leaves as the stage lets go;
    // the late line arrives with the moment in the film it describes.
    const copy = section.querySelector('[data-copy]');
    const late = section.querySelector<HTMLElement>('[data-late]');
    const at = Number(late?.dataset.late ?? 0.5);
    const first = section === document.querySelector('[data-scrub]');
    const tl = gsap.timeline({ defaults: { ease: 'none' }, scrollTrigger: { trigger: section, start: 'top top', end: 'bottom bottom', scrub: true } });
    if (!first) tl.fromTo(copy, { autoAlpha: 0, y: 36 }, { autoAlpha: 1, y: 0, duration: 0.12 }, 0.02);
    tl.to(copy, { autoAlpha: 0, y: -36, duration: 0.12 }, at - 0.1)
      .fromTo(late, { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, duration: 0.1 }, at)
      .to(late, { autoAlpha: 0, duration: 0.08 }, 0.9)
      .to(section.querySelector('.cue'), { autoAlpha: 0, duration: 0.05 }, 0)
      .set({}, {}, 1);

    ScrollTrigger.create({
      trigger: section, start: 'top top', end: 'bottom bottom',
      onUpdate: (s) => setClock(section.dataset.clock as keyof typeof CLOCKS, s.progress),
      onToggle: (s) => s.isActive && setClock(section.dataset.clock as keyof typeof CLOCKS, s.progress),
    });
  });

  // The sentence lights up word by word as it crosses the screen.
  const read = document.querySelector<HTMLElement>('[data-read]')!;
  const text = read.textContent!;
  read.setAttribute('aria-label', text);
  read.innerHTML = text.split(' ').map((w) => `<span class="w" aria-hidden="true">${w}</span>`).join(' ');
  gsap.fromTo(read.querySelectorAll('.w'), { opacity: 0.16 }, {
    opacity: 1, stagger: 0.1, ease: 'none',
    scrollTrigger: { trigger: read, start: 'top 80%', end: 'bottom 45%', scrub: true },
  });

  // Hours: each line settles in as it arrives.
  gsap.utils.toArray<HTMLElement>('.hours li').forEach((li) => {
    gsap.fromTo(li, { opacity: 0.25, x: 24 }, { opacity: 1, x: 0, ease: 'none', scrollTrigger: { trigger: li, start: 'top 92%', end: 'top 62%', scrub: true } });
  });

  addEventListener('load', () => ScrollTrigger.refresh(), { once: true });
  return () => {
    stops.forEach((s) => s());
    gsap.ticker.remove(raf);
    lenis.destroy();
    read.textContent = text;
  };
});
