# Changes

## 2.2.1 (2027-01-02)

- Build story: footings and foundation walls run in unbroken strips along the rooms, warmer brick, soil heaps clear of the pit, no black
  patches where parts cross, no black lines round the pit or along a pour, on phones the house stands above the caption,
  and on wide screens the finished roof clears the menu bar.

## 2.2.0 (2027-01-01)

- Baked 3D walk: the photoreal scene's own evening light is stored in the walk (`photo/bake.py`, `bake_pack.cjs`), about 22 MB for a
  three-storey house, smooth on phones, no day setting. Hidden faces are dropped and dark lines at joints cleaned (`lift.py`).
- `photo/shots.py`: pictures from cameras you choose (`shots.json`), with parts of the house or the trees hidden.
- Stairs rebuilt after the owner found floating rails and floor over the steps: rails only where there is a real drop and no wall,
  guards upstairs only where a floor ends, never across the way out or the foot of the next flight, steps that fan round a turn,
  smooth sloped underside, nosings with a lit strip. Rugs, skirting, soft shadows and curtains keep out of stair openings.
- `house.cjs check` now fails when anything lies over a stair or a level rail stands on nothing.
- The planned walk and visitors go round open doors. One invalid pixel in the reflection capture can no longer turn a baked walk black.
- Door leaves standing open (`"leaf": "a+"` on a door) and large pictures placed by hand (`art`).
- Prayer room: recessed lit mihrab with star panel, calligraphy and woven carpet; across the corner when the qibla lies between two walls.
- Herringbone timber floors. Chandeliers keep inside their opening. No runner under a stair. Kitchen units keep clear of the table.
- The tour names a room when the walk enters it, not when it sets off.
- Pictures, mirrors and towels are never hung behind a curtain, and `check` reports it if they are.
- Baked ceilings no longer show patches of grain, and baking one floor keeps every part that shares its light map in step.

## 2.1.0 (2026-12-31)

- Interior design engine: six house styles, a look for each room, timber slat walls, raised panels, tray ceilings, cornices,
  skirting, full-length pleated curtains, ring and globe lights.
- Seating in conversation groups, rugs under them, lamps at several heights, pictures made from the room's colours.
- New or rebuilt pieces: bed with layered bedding, sofa, armchair, media wall, sideboard, shelves, wardrobe, desk, dining
  table laid for a meal, kitchen fronts and stone worktops, wall-hung vanity with lit mirror, clothes on hangers.
- Photoreal fabrics with a soft sheen, veined stone without joints, calmer timber.
- `house.cjs check` measures the design (windows blocked, screen distance, rugs, crowding, bare walls).
- One mesh per material in each piece, so the walk needs about as many draw calls as before.
- Explore page: turn the house, open a floor, look around rooms (`explore.cjs`, `photo/explore.py`).
- Family pieces: bunk and twin beds, toy shelf, coat hooks, utility room with worktop, fabric dining chairs.
- Tested by a fresh helper on a family brief. Fixed from its report: chairs against kitchen units, overlapping pieces, lamps before
  the screen, positions ignored in `extra`, wall colour hidden by tiles, one tile colour for every bathroom.
- Found in the full-size Explore pictures and fixed: top-floor ceilings took the outside trim colour, a stair over the edge of a
  room left a slot in its ceiling (now boxed in), a mihrab stood before a window (now on a solid panel),
  a chandelier wider than its opening passed through a wall (now sized to the opening). Each room can set its opening view (`turn`).
- Picture cameras look down a hall, keep off shelves beside the lens and step aside from a post outdoors.
- `scripts/photo/add_model.py` adds a CC0 model. The new interior-decorator skill makes the design decisions.

## 2.0.1 (2026-12-31)

From the first full demo set (29 pictures, six 360° rooms, 80 build frames, website):

- Phone build story: closer and higher, so the house fills the frame and no opposite roof blocks it.
- Room pictures no longer lose a side of the frame to a nearby wardrobe or wall.
- Dusk light is blue, not mauve: pale stone keeps its own colour.
- No television in front of a bedroom window. Without a solid wall the bedroom has none, unless the plan asks for it.
- Website: headline in the first screen, even fact row on phones, each floor led by a main room, `"picture": false` for rooms not worth showing.

## 2.0.0 (2026-12-31)

- One `plan.json` now makes four things: the walk, photoreal pictures and 360° rooms, the build story, the website.
- The plan is drawn back and checked for overlaps, doors off walls, unreachable rooms, stairs and written sizes.
- The walk is planned automatically through real doorways and checked for collisions, missed rooms and missing fittings.
- New rooms: fitted closets, tiled bathrooms, prayer room, fitted kitchens. Plants only on request. No wardrobe beside a dressing room.
- New scripts: `house.cjs`, `check_plan.py`, `photo/`, `site.cjs`, `pack.py`.
- The skill can improve itself: score, lessons, sources, approval (`references/improve.md`).
- Tested by a fresh helper on an unseen UK-style plan. Fixed from its report: tiles over doors and windows, stairs blocking rooms through walls,
  requested items dropped silently, stripes on brick, gable brick size, curtains over hobs, black ornate sofas as the default; pictures of each stair; plan drawn back as PNG.
- Instructions split: short `SKILL.md`, detail in `references/`.

## 1.0.0

- Tour engine with walk, tour, plan and elevation views; styles; plot and neighbours; accessibility and comfort features.
