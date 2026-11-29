// Proves every scroll-scrubbed video on a page really scrubs, in a real browser.
//
//   node check-scrub.mjs http://localhost:4321/            (dev server running)
//   node check-scrub.mjs http://localhost:4321/ "[data-scrub] video"
//
// For each video it scrolls through its section with the mouse wheel (so Lenis
// and other smooth scrollers behave as they do for a person) and checks:
//   1. currentTime rises at 0 / 25 / 50 / 75 / 100 % and falls again on the way back
//   2. the pixels on screen change too (a frame that never paints is the iOS-style failure)
//   3. the end lands near the last frame, without running off it
//   4. no console errors or failed media requests
// Then it repeats at phone size with touch, and once with reduced motion, where
// the film must stay still on its poster. Exit code 1 on any failure.
import { createHash } from 'node:crypto';
import { createRequire } from 'node:module';
import path from 'node:path';

// Resolve Playwright from the project this is run in (or NODE_PATH), not from this file.
const { chromium } = createRequire(path.join(process.cwd(), 'x.js'))('playwright');

const url = process.argv[2] ?? 'http://localhost:4321/';
const selector = process.argv[3] ?? '[data-scrub] video';
let failures = 0;
const fail = (msg) => { failures++; console.log(`  FAIL ${msg}`); };
const pass = (msg) => console.log(`  ok   ${msg}`);

async function scrollToY(page, y) {
  for (let i = 0; i < 30; i++) {
    const d = y - (await page.evaluate(() => scrollY));
    if (Math.abs(d) < 3) break;
    await page.mouse.wheel(0, Math.max(-1500, Math.min(1500, d)));
    await page.waitForTimeout(120);
  }
  // Settle: scroll position and the film's clock both stop moving.
  let last = '';
  for (let i = 0; i < 40; i++) {
    await page.waitForTimeout(150);
    const now = await page.evaluate(
      (s) => `${Math.round(scrollY)}|${[...document.querySelectorAll(s)].map((v) => v.currentTime.toFixed(3)).join()}`,
      selector,
    );
    if (now === last) return;
    last = now;
  }
}

async function run(label, contextOpts, reduced) {
  console.log(`\n${label}`);
  const browser = await chromium.launch();
  const context = await browser.newContext({ ...contextOpts, reducedMotion: reduced ? 'reduce' : 'no-preference' });
  const page = await context.newPage();
  const errors = [];
  page.on('console', (m) => m.type() === 'error' && errors.push(m.text()));
  page.on('pageerror', (e) => errors.push(e.message));
  page.on('requestfailed', (r) => /\.(mp4|webm|mov)/.test(r.url()) && !/ERR_ABORTED/.test(r.failure()?.errorText ?? '') && errors.push(`${r.url()} ${r.failure()?.errorText}`));
  await page.goto(url, { waitUntil: 'load' });
  if (contextOpts.hasTouch) await page.touchscreen.tap(5, 5).catch(() => {}); // the first-touch unlock path

  const count = await page.locator(selector).count();
  if (!count) fail(`no element matches ${selector}`);

  for (let i = 0; i < count; i++) {
    const video = page.locator(selector).nth(i);
    const range = await video.evaluate((v) => {
      const s = v.closest('[data-scrub]') ?? v.parentElement;
      const top = s.getBoundingClientRect().top + scrollY;
      return { top, end: top + s.offsetHeight - innerHeight };
    });
    const at = async (p) => {
      await scrollToY(page, range.top + (range.end - range.top) * p);
      const t0 = await video.evaluate((v) => v.currentTime);
      if (reduced) return { p, t: t0, shot: '' }; // nothing loads or moves; the poster stands in
      // Wait for metadata and data on lazy sources.
      await video.evaluate((v) => v.readyState >= 2 || new Promise((r) => v.addEventListener('loadeddata', r, { once: true }) || setTimeout(r, 8000)));
      await scrollToY(page, range.top + (range.end - range.top) * p);
      const t = await video.evaluate((v) => v.currentTime);
      // A video that is still hidden or unpainted counts as a frame that did not change.
      const shot = (await video.isVisible()) ? createHash('sha1').update(await video.screenshot()).digest('hex') : `hidden-${p}`;
      if (shot.startsWith('hidden')) fail(`the video is not visible at ${Math.round(p * 100)}%`);
      return { p, t, shot };
    };

    const steps = [];
    for (const p of [0, 0.25, 0.5, 0.75, 1, 0.5, 0]) steps.push(await at(p));
    const { duration, src, seekable, full } = await video.evaluate(async (v) => ({
      duration: v.duration,
      src: v.currentSrc.startsWith("data:") ? "inline data: URI" : v.currentSrc.split("/").pop(),
      seekable: v.seekable.length ? v.seekable.end(0) : 0,
      // A server that ignores Range requests makes the film unseekable.
      // (data: and blob: films are in memory, always seekable).
      full: /^https?:/.test(v.currentSrc) ? (await fetch(v.currentSrc, { headers: { Range: 'bytes=0-1' } })).status === 200 : false,
    }));
    console.log(`  video ${i + 1} (${src}, ${duration?.toFixed(2)} s): ${steps.map((s) => `${Math.round(s.p * 100)}%=${s.t.toFixed(2)}`).join('  ')}`);
    if (full || (src && !seekable)) fail('the server ignores Range requests (answers 200, not 206), so the browser cannot seek. Use a server with byte-range support.');

    if (reduced) {
      steps.every((s) => s.t === 0) ? pass('stays on its first frame with reduced motion') : fail('moves although reduced motion is on');
      continue;
    }
    const fwd = steps.slice(0, 5), back = steps.slice(4);
    fwd.every((s, k) => k === 0 || s.t > fwd[k - 1].t) ? pass('time rises with scroll') : fail('time does not rise at every step');
    back.every((s, k) => k === 0 || s.t < back[k - 1].t) ? pass('time falls when scrolling back') : fail('time does not fall on the way back');
    new Set(fwd.map((s) => s.shot)).size === fwd.length ? pass('a different frame is painted at each step') : fail('the picture did not change at every step (frames not painting)');
    const last = fwd[4].t;
    last > duration - 0.25 && last < duration ? pass(`ends on the last frames (${last.toFixed(2)} of ${duration.toFixed(2)} s)`) : fail(`ends at ${last.toFixed(2)} of ${duration.toFixed(2)} s`);
    Math.abs(steps[2].t - steps[5].t) < 0.1 ? pass('same frame at 50% going down and coming back') : fail('50% shows a different frame on the way back');
  }
  errors.length ? errors.forEach((e) => fail(`console: ${e}`)) : pass('no console errors or failed video requests');
  await browser.close();
}

await run('Desktop 1440x900', { viewport: { width: 1440, height: 900 } });
await run('Phone 390x844, touch', { viewport: { width: 390, height: 844 }, isMobile: true, hasTouch: true, deviceScaleFactor: 1 });
await run('Reduced motion', { viewport: { width: 1440, height: 900 } }, true);
console.log(failures ? `\n${failures} check(s) failed` : '\nAll checks passed');
process.exit(failures ? 1 : 0);
