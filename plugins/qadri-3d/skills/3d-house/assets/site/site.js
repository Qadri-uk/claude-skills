// The build: pre-rendered frames tied to the scroll, one caption per stage. Reduced motion gets one still per stage.
(() => {
  const el = document.querySelector('.build'); if (!el || !window.createImageBitmap) return;
  const D = JSON.parse(el.dataset.story), reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, tall = D.m && matchMedia('(max-aspect-ratio: 3/4)').matches, set = tall ? 'm' : 'd', N = D[set]; let ext = D.ext;
  const cv = el.querySelector('canvas'), ctx = cv.getContext('2d'), st = [...el.querySelectorAll('.b-step')], pr = el.querySelector('.b-prog'), stage = el.querySelector('.b-stage'), url = i => `img/build/${set}-${String(i).padStart(3, '0')}.${ext}${D.v}`;
  const blobs = [], maps = new Map(), MAX = matchMedia('(pointer: coarse)').matches ? 16 : 36; let shown = -1, cur = 0, raf = 0, last = null, now = -1;
  el.style.setProperty('--len', D.at.length * (tall ? 62 : 78) + 'svh'); el.classList.add('live'); el.style.setProperty('--intro', stage.offsetTop + 'px');
  const near = i => { for (let d = 0; d < N; d++) { if (blobs[i - d]) return i - d; if (blobs[i + d]) return i + d; } return -1; };
  const paint = b => { const s = Math.max(cv.width / b.width, cv.height / b.height), w = b.width * s, h = b.height * s; ctx.drawImage(b, (cv.width - w) / 2, (cv.height - h) / 2, w, h); last = b; };
  const show = i => { const k = near(i); if (k < 0 || k === shown) return; const m = maps.get(k); if (m) { paint(m); shown = k; cv.dataset.frame = k; return; }
    createImageBitmap(blobs[k]).then(b => { maps.set(k, b); if (maps.size > MAX) { const o = maps.keys().next().value, q = maps.get(o); maps.delete(o); if (q !== last) q.close(); } kick(); }).catch(() => {}); };
  const tick = () => { raf = 0; const p = Math.max(0, Math.min(1, (scrollY - (el.offsetTop + stage0)) / (el.offsetHeight - stage0 - innerHeight))); let s = 0; while (s < D.at.length - 1 && p >= D.at[s + 1]) s++;
    if (s !== now) { now = s; st.forEach((e, i) => e.classList.toggle('on', i === s)); } pr.style.setProperty('--p', p.toFixed(4));
    const want = reduce ? Math.round((s + 1 < D.at.length ? (D.at[s] + D.at[s + 1]) / 2 : 1) * (N - 1)) : p * (N - 1); cur = reduce || Math.abs(want - cur) < .5 ? want : cur + (want - cur) * .22; show(Math.round(cur)); if (Math.round(cur) !== shown || cur !== want) raf = raf || (near(0) >= 0 ? requestAnimationFrame(tick) : 0); };
  const kick = () => { raf = raf || requestAnimationFrame(tick); }, stage0 = stage.offsetTop;
  const size = () => { const d = Math.min(devicePixelRatio || 1, 2); cv.width = cv.clientWidth * d; cv.height = cv.clientHeight * d; shown = -1; kick(); };
  const order = [], seen = new Set(); [N - 1, 16, 8, 4, 2, 1].forEach(s => { for (let i = 0; i < N; i += s) if (!seen.has(i)) { seen.add(i); order.push(i); } }); let n = 0;
  const pump = () => { if (n >= order.length) return; const i = order[n++]; fetch(url(i)).then(r => r.ok ? r.blob() : Promise.reject()).then(b => { blobs[i] = b; kick(); }).catch(() => {}).then(pump); };
  let on = false; const start = () => { if (on) return; on = true; fetch(url(0)).then(r => r.blob()).then(b => createImageBitmap(b)).catch(() => { ext = 'webp'; }).then(() => { for (let k = 0; k < 4; k++) pump(); }); };
  new IntersectionObserver((e, o) => { if (e[0].isIntersecting) { start(); o.disconnect(); } }, { rootMargin: '150% 0px' }).observe(el);
  addEventListener('scroll', kick, { passive: true }); addEventListener('resize', size); size();
})();
// Look around: a 360 degree picture on the inside of a ball. three.js is only fetched when a room is opened.
(() => {
  const bs = [...document.querySelectorAll('.look')], dlg = document.querySelector('dialog.v'); if (!bs.length || !dlg) return;
  const cv = dlg.querySelector('canvas'), ti = dlg.querySelector('b'); let T, R, S, C, M, yaw = 0, pit = 0, fov = 75, i = 0, raf = 0;
  const lib = () => window.THREE ? Promise.resolve() : new Promise((ok, no) => { const s = document.createElement('script'); s.src = dlg.dataset.three; s.onload = ok; s.onerror = no; document.head.append(s); });
  const draw = () => { raf = 0; if (!dlg.open || !R) return; const w = dlg.clientWidth, h = dlg.clientHeight; R.setSize(w, h, false); C.aspect = w / h; C.fov = Math.min(100, w < h ? fov * 1.15 : fov); C.updateProjectionMatrix(); C.rotation.set(pit, yaw, 0, 'YXZ'); R.render(S, C); }, kick = () => { raf = raf || requestAnimationFrame(draw); };
  const turn = (x, y) => { yaw += x; pit = Math.max(-1.3, Math.min(1.3, pit + y)); kick(); };
  const go = k => { i = (k + bs.length) % bs.length; ti.textContent = bs[i].dataset.name + ' (loading)'; const n = i; lib().then(() => { T = window.THREE; if (!R) { R = new T.WebGLRenderer({ canvas: cv, antialias: true }); R.setPixelRatio(Math.min(devicePixelRatio, 2)); R.outputEncoding = T.sRGBEncoding; S = new T.Scene(); C = new T.PerspectiveCamera(75, 1, .1, 50); const g = new T.SphereGeometry(10, 64, 40); g.scale(-1, 1, 1); M = new T.Mesh(g, new T.MeshBasicMaterial({ color: 0 })); M.rotation.y = -Math.PI / 2; S.add(M); }
      new T.TextureLoader().load(bs[n].dataset.src, t => { if (n !== i) return; t.encoding = T.sRGBEncoding; t.minFilter = T.LinearFilter; t.generateMipmaps = false; M.material.map && M.material.map.dispose(); M.material.map = t; M.material.color.set(0xffffff); M.material.needsUpdate = true; yaw = pit = 0; ti.textContent = bs[i].dataset.name; dlg.dataset.ready = i; kick(); }, undefined, () => { ti.textContent = 'This picture did not load. Try another room.'; }); }).catch(() => { ti.textContent = 'The viewer needs WebGL, which is switched off here.'; }); };
  bs.forEach((b, k) => b.addEventListener('click', () => { dlg.showModal(); go(k); }));
  let d = null; cv.addEventListener('pointerdown', e => { d = [e.clientX, e.clientY]; cv.setPointerCapture(e.pointerId); }); cv.addEventListener('pointermove', e => { if (!d) return; const q = fov / 57.3 / dlg.clientHeight; turn((e.clientX - d[0]) * q, (e.clientY - d[1]) * q); d = [e.clientX, e.clientY]; }); ['pointerup', 'pointercancel'].forEach(t => cv.addEventListener(t, () => { d = null; }));
  cv.addEventListener('wheel', e => { e.preventDefault(); fov = Math.max(35, Math.min(90, fov + e.deltaY * .03)); kick(); }, { passive: false }); addEventListener('resize', kick);
  const act = { left: () => turn(.35, 0), right: () => turn(-.35, 0), prev: () => go(i - 1), next: () => go(i + 1), close: () => dlg.close() }; dlg.querySelectorAll('button').forEach(b => b.addEventListener('click', () => act[b.dataset.a]()));
  dlg.addEventListener('keydown', e => { const k = { ArrowLeft: [.12, 0], ArrowRight: [-.12, 0], ArrowUp: [0, .1], ArrowDown: [0, -.1] }[e.key]; if (k) { e.preventDefault(); turn(...k); } });
  dlg.addEventListener('close', () => bs[i].focus());
})();
