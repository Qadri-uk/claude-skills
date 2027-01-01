# What the tour engine guarantees

Describe these accurately and never remove them.

These follow the immersive-ux and XR-comfort guidance. They are built into the
template, so you only need to leave them alone and describe them accurately.

**Comfort**
- The camera never moves unless the visitor asks: there is no auto-spin, and the
  tour only starts from its button.
- The horizon always stays level: no camera roll, no shake.
- Walk mode moves at walking pace (1.4 m/s; hold Shift for 2.4 m/s), with
  instant start and stop. Keyboard turning runs at 75°/s.
- Tour transitions are 1 s dips to black, never flashes.
- **Reduced motion** (`prefers-reduced-motion`), or the tour's
  **Gentle motion** switch, replaces every camera glide with a still frame of
  each scene and a crossfade between them. The story and captions stay the same.

**Control**
- The tour has Pause/Play, ‹ Previous and Next › buttons, plus Space and ←/→,
  so nothing moves for more than 5 seconds without a way to stop it.
- Every view works from the keyboard:
  - **Overview:** arrows orbit, +/− zoom.
  - **Plan:** arrows pan.
  - **Elevation:** ←/→ change side.
  - **Walk:** WASD or arrows.
- Focus rings stay visible. Touch targets are at least 44 px on phones.

**Readable at every frame**
- Tour captions sit on a solid dark plate (86% opaque), so white text keeps
  at least 5:1 contrast even over a pure-white frame.
- Room tags and panels are dark-on-light or light-on-dark solids.

**Real HTML**
- A Rooms & areas button opens the full room schedule as a real HTML table.
- The canvas has an accessible name.
- With no WebGL (or three.js blocked), the page shows that schedule as a
  complete page instead of the 3D view.
- With no JavaScript, the `<noscript>` block shows it.

**Sound**
- Sound starts off.
- A "Sound: off/on" button turns on a quiet generated room-tone bed (about
  −26 dB) and a soft 140 ms chime at each new tour scene.
- The choice is remembered, and sound pauses whenever the tab is hidden.
- No audio files are loaded, and no sound ever carries information on its own.
- There are no haptics, by design.

**Device tiers**
- **High:** WebGL 2, desktop pointer and 8 GB+ memory. Full scene, 4k shadows, DPR up to 2.
- **Mid:** phones and tablets, or less memory. DPR capped at 1.5, 2k shadows.
- **Low:** Save-Data. DPR 1, no shadows, built-in furniture instead of the models.
- If the median frame over the first 2 seconds is slower than 20 ms, the page
  drops a step by itself (lower DPR, 1k shadows), at most twice.
- Rendering stops while the tab is hidden.
- A loading screen shows only until the first frame is drawn.

