# Oriel: reference build

A complete one-page site built with this skill: a fictional dark-sky house told through
two scroll-scrubbed films. There are two ways to make the films, both recorded here:

- **AI-generated** (what the published page uses): an anchor still and two 8-second clips
  from Gemini, checked for cuts, graded and encoded. Prompts, commands and lessons are in
  `film/ai-films.md`. Photoreal; needs a paid Gemini key, under $5 for this page.
- **Procedural three.js** (`film/scene.ts`): rendered offline, free, fully reproducible,
  but visibly CG. Use it when there is no budget or the subject must be exact.

| Chapter | What it shows |
|---|---|
| Arrival (film) | Dunes from golden hour to blue hour; the ring of lights comes on as the sun sets |
| Why here | A sentence that lights up word by word, four facts |
| Night (film) | The dome splits open, the Milky Way rises, an astronomer's laser points |
| How a night runs | A schedule that settles in line by line |
| Close | Waiting-list form (submits nowhere) |

A fixed sky clock reads each film's progress back as time, sun elevation and twilight
phase, using the same values the films were rendered with. It's a small, subject-specific
detail that ties the copy to the picture.

## Rebuild

Needs Node 20+, ffmpeg and Playwright's Chromium (headless WebGL via SwiftShader works).

```bash
npm i three@0.170.0 gsap@3 esbuild@0.25
npx esbuild film/entry.ts --bundle --minify --outfile=film/bundle.js
node film/shoot.cjs 1 frames/arrival 1600 900 240     # ~0.8 s a frame in software GL
node film/shoot.cjs 2 frames/night 1600 900 240
for f in arrival night; do
  ffmpeg -framerate 30 -i frames/$f/f%04d.jpg -c:v libx264 -crf 12 -pix_fmt yuv420p mez_$f.mp4
done
WIDTH=1440 CRF=29 bash ../../scripts/encode-scrub.sh mez_arrival.mp4 media/arrival 0.5
WIDTH=1440 CRF=30 bash ../../scripts/encode-scrub.sh mez_night.mp4 media/night 0.5
# posters: arrival.jpg / night.jpg from frame 0, close.jpg from frames/night/f0200.jpg
python3 -I site/build.py media out/index.html            # one file, films inlined (~10 MB)
node ../../scripts/check-scrub.mjs http://localhost:8080/  # served by any static server
```

`build.py` inlines the films as `data:` URIs because a claude.ai Artifact cannot load
relative files. For a normal site, keep the films as files and drop the inlining.

## Lessons from building it

- Real footage beats CG for anything a client will compare with reality. The first
  version (procedural films) looked like a render; the AI films read as photography.
- Run `check-scrub.mjs` after every layout change. Its contrast check caught eight lines
  of copy that were unreadable over real footage, mostly on phones, where the portrait
  crop puts the brightest part of the frame behind the text.
- Small labels over film need their own dark chip; a soft halo is not enough over a sunset.

- Judge stills before rendering the whole film. Render 4-6 frames, tile them with ffmpeg
  `xstack`, look, fix, repeat. The first pass here had a blown-out sun, a hard horizon
  where fog met sky, a dome that "opened" by spinning, and a Milky Way that read as smoke.
- Blend the sky into the fog colour at the horizon, or ground and sky meet in a hard line.
- Never bake grain into a scrub film. Every frame is a keyframe, so noise multiplies file
  size; add grain as a CSS overlay instead.
- Place copy where the film is dark at that moment. Check every overlay against the
  brightest frame it sits on, not the poster.
- Star fields compress worst. Budget the night film at about 1.5x the day film.
