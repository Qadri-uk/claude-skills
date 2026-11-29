# Oriel: the AI films

The published page uses AI-generated films; `scene.ts` is the procedural three.js
fallback, which needs no account or spend. This file records exactly how the AI
films were made so the next site can repeat it.

Tools: Gemini via Composio. `GEMINI_GENERATE_IMAGE` with `gemini-3-pro-image-preview`
for the anchor still, then `GEMINI_GENERATE_VIDEOS` (Omni Flash, 8 s, 1080p, 16:9),
polled with `GEMINI_WAIT_FOR_VIDEO`. The Gemini key needs billing on: the free tier
allows zero image or video generations on these models (error 429, "limit: 0").
Cost for this page: one anchor image and two clips, under $5, no retakes.

## 1. Anchor image (poster and closing image)

> Photorealistic architectural photograph, blue hour, high desert. A small circular house
> sits alone on the crest of a long sand dune ridge: a low ring-shaped building about 60
> metres across, a dark basalt stone plinth, a continuous band of floor-to-ceiling glass
> all the way round glowing warm amber from inside, a thin pale concrete roof edge, and in
> the centre a pale white observatory dome on a short drum. A line of tiny low path lights
> leads up the dune to it. Wind-rippled sand dunes roll away to distant ridges, the sky
> fading from deep indigo overhead to a soft rose and violet glow on the horizon, first
> stars appearing. Shot on a full-frame camera, 35mm lens, from slightly above and about
> 150 metres away, natural light, fine sand texture detail, subtle haze, calm and quiet,
> luxurious, editorial architecture photography. No people, no text, no logos, no watermark.

The video tool takes text only, so the films repeat the same physical description
(basalt base, glass ring, pale roof edge, white dome on a drum) word for word. That
kept the house recognisably the same across both films.

## 2. Arrival (8 s)

> Photorealistic aerial drone film, one continuous shot, no cuts. Golden hour turning to
> blue hour in a vast sand desert. The camera starts high above rolling wind-rippled dunes,
> looking toward the low sun on the horizon, then descends slowly and steadily toward a
> small circular house on the crest of a long dune ridge. The house: [same description].
> As the sun sinks below the horizon during the shot, the glass ring and a line of small
> path lights leading up the dune glow warm amber. Sky fades from orange to rose and
> violet. Smooth, slow, cinematic, architectural film, natural light, fine sand texture.
>
> Avoid: cuts, text, logos, watermark, people, vehicles, camera shake, morphing buildings, flicker

## 3. Night (8 s)

> Photorealistic night film, one continuous shot, no cuts. [Same house], at night. The
> camera starts low on the sand near the glowing glass and rises slowly, tilting up past
> the dome. During the shot the dome's shutter slides open, revealing a soft warm light
> inside, and the camera ends looking up at a brilliant Milky Way arching across a black,
> star-filled sky above the dome. Dark moonless desert, very clear sky, thousands of
> stars, calm, cinematic astrophotography look.
>
> Avoid: cuts, text, logos, watermark, people, moon, clouds, camera shake, morphing buildings, flicker

## 4. Check, grade, encode

```bash
# A cut ruins a scrub. Any line printed here is a cut: regenerate the clip.
ffmpeg -i clip.mp4 -vf "select='gt(scene,0.12)',metadata=print" -an -f null - 2>&1 | grep pts_time

# Contact sheet to judge a clip at a glance (6 frames).
ffmpeg -i clip.mp4 -vf "fps=6/8,scale=640:-2,tile=3x2" -frames:v 1 sheet.jpg

# The night clip lit the sand like daytime. Free fix instead of a paid retake:
# darken and cool only the lower part of the frame, through a gradient mask.
ffmpeg -i night_raw.mp4 -filter_complex "[0:v]split[a][b];\
[b]eq=brightness=-0.10:gamma=0.8:saturation=0.55,colorbalance=rs=-0.06:bs=0.10:rm=-0.04:bm=0.06[d];\
gradients=s=1920x1080:c0=black:c1=white:x0=0:y0=380:x1=0:y1=900:d=8:r=24,format=gray[m];\
[a][d][m]maskedmerge,format=yuv420p[v]" -map "[v]" -an -c:v libx264 -crf 12 night_graded.mp4

# Real footage compresses far worse than CG when every frame is a keyframe.
# 1280 wide at CRF 30 kept four films (two landscape, two portrait) at 9.6 MB.
WIDTH=1280 CRF=30 FPS=24 bash ../../scripts/encode-scrub.sh arrival_raw.mp4 media/arrival 0.5
WIDTH=1280 CRF=30 FPS=24 bash ../../scripts/encode-scrub.sh night_graded.mp4 media/night 0.5
```

## 5. Then write the copy to the footage

Scrub each film, note the progress where things happen (the sun touches the horizon,
the lights come on, the dome opens), and time each line and the sky clock to those
moments. "Sunset, 19:12" appears at 50% because that is where the sun sets in the film
and where the clock reads 19:12.
