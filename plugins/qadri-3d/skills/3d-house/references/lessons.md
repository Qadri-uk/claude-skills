# Lessons

Each line cost a round of corrections. "Checked" means a script now catches it; the rest need your eyes.

## What owners noticed

| Complaint | Rule | |
|---|---|---|
| "The scale looks very small" | sizes come from the sheet; people-height camera at 1.6 m; one unit for everything | checked |
| Gates, glazing and roads not as drawn | drawings set positions; photos guide colour and material only | look |
| "Random plants everywhere" | no plants unless asked | checked |
| Wardrobes in bedrooms that have a dressing room | wardrobe only when no closet opens off the room | checked |
| Closets "not designed realistically" | fitted bays with hanging, shelves and drawers; room to stand | look |
| Cloakroom under the stairs was empty | every WC has a toilet and a basin | checked |
| Prayer room looked like any room | mihrab, mats towards qibla, Quran shelf | checked |
| "Landing doesn't flow" | walk it yourself: stairs, landing, each door, without cuts or going through things | checked |
| Doors blocking the view | tour doors stand open, cameras clear of leaves | look |
| Neighbours were blocks | real house shapes with windows, parapets, gates | look |
| A bath became a shower | fixtures follow the plan symbols | look |
| "More realistic" | light, texture scale and joinery detail before more objects | look |
| Old version still showing | versioned file names; open the live page after publishing | look |

## Technical traps

- A check that says "ok" proves only what it measures. A cloakroom sealed behind its own wall tiles
  passed every check (`1 === true` is false in a filter). Only looking found it.
- A requested item that does not fit must be reported, never dropped in silence.
- Clearances around a stair or door stop at the wall; do not let them reach the next room.
- Inner walls stop short of the outer face, and neighbouring wall pieces overlap by a hair.
  Otherwise stripes and dashed seams show, worst in photoreal.

- A `//` comment in front of code on the same line silently removes that code. It emptied every
  room, twice. `house.cjs check` ("rooms fitted for their use") catches it: run it after any engine edit.
- Node scripts end in `.cjs`, so they run inside projects that use ES modules.
- Look up and behind in the 360° views: an orange ceiling, a slot under a stair and a window behind the prayer niche passed every
  check and every eye-level picture. Draft the 360° rooms and view them before the full-size run.
- An L-shaped room is several rectangles with one name; door tests must use the whole room.
- Rugs may sit under furniture; everything else may not overlap.
- Freeze the tour before taking a picture, or the picture shows the next room.
- On phones held upright, widen the lens and keep captions off the house.
- Text in gold or other accents fails contrast at small sizes.
- Save early: a container was replaced mid-job and hours of renders were lost.
- Look at the phone version of the build story separately: a camera that suits a wide frame can
  sit behind the house opposite in a tall one.
- Drafts prove the scene, not the page. Build the website once with the full set and look at it whole.
- Rooms with the right furniture still looked fake until they had soft things, small things and lamps, all
  from one palette. Bare walls, missing skirting and sofas pushed to every wall are what people notice.
- Any new piece must not stand before a window, and one with a picture over it counts as tall.
- A tiled texture on a worktop shows joints. Slabs are made without a photo texture.
- Bright hex colours look like plastic in a render: fabrics are toned down in `scene.py`.
