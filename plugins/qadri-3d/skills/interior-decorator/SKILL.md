---
name: interior-decorator
description: Use when rooms need interior design or furnishing, such as choosing a style, palette or finishes, placing furniture and fittings, dressing a 3D house, floor plan or render so it looks lived in, or judging why a room picture looks empty, flat, mismatched or unrealistic. Also use alongside the 3d-house skill for every house with interiors.
---

# Interior Decorator

Turns empty or badly furnished rooms into rooms someone chose. Works in two ways:

- **With a 3d-house project** (`plan.json`): you write the design into the plan, the engine builds it, a check measures it.
- **On its own** (a photo, a floor plan, a question): you give the same decisions as a room scheme (step 6).

**The order matters: people first, then the plan of the room, then colour, then objects.**
A room fails at the first step it skipped, and no amount of styling hides it.

## 1. Read the house

From the drawings and the brief, write down in one line each:

- **Who lives here** and what each room is for. Receiving guests separately from family? Prayer? Children? Working at home?
- **What is fixed**: windows, doors, stairs, plumbing, floor finishes, a colour or material the owner named.
- **The house's own character**: outside finish, frame colour, height, light. The inside should belong to it.

Do not ask what the drawings or brief already answer. Pick sensibly and say what you picked.
Follow the household's customs: for a Muslim home, no pictures or figures of people or animals, no wine
or bar items, and a prayer space facing the qibla. When unsure, keep art abstract anywhere.
Plants only when the owner wants them; dried stems and branches are the default.

## 2. One idea for the whole house

Choose one style from `references/styles.md` and keep it on every floor. Then fix the palette:

- about **60%** quiet background (walls, big rugs, curtains), **30%** second tone (timber, sofas, cabinets), **10%** accent
- **one timber and one metal** through the house. Two timbers look like an accident.
- each room takes **two** of the three accents, so rooms differ but clearly belong together

```json
"design": "warm-modern"
"design": { "style": "warm-modern", "timber": "#7d5a3f", "accents": ["#8a4f3a", "#5f6b57", "#32475a"] }
```

## 3. Lay out each room

In this order, using `references/rooms.md`:

1. **Route**: the way between the doors stays clear. Nothing else is placed until this is settled.
2. **Focal point**: bed wall, screen, fireplace, view. One for each room.
3. **Anchor**: the largest piece faces or carries the focal point.
4. **Group**: seats close enough to talk, a surface within reach of every seat, a rug that ties them together.
5. **Storage** on the wall that is left, then **three light sources at different heights**.
6. **Walls** last: something at eye level wherever more than about 4 m would be bare.

The engine does this for you with sensible defaults. Build first, look, then change only what is wrong:

```json
{ "name": "Living Room", "type": "living",
  "look":  { "accent": "#8a4f3a", "feature": "slats", "featureWall": "N", "wall": "#e4ddd0" },
  "extra": ["pouf"] }
```

When a default does not suit the room, place the pieces yourself. Units and axes are the plan's; the angle is
the way the piece faces: `0` down the page, `90` left, `180` up, `270` right.

```json
"furniture": [["rug", 14, 19, 0, 3.2, 2.3], ["sofa", 14, 22.6, 180, 2.6], ["tv", 14, 11, 0], ["armchair", 9.2, 18.5, 270], ["floorLamp", 19, 22.8, 0]]
```

Every key and item is listed in `references/plan-keys.md`.

## 4. Check the measurements

```bash
node <3d-house>/scripts/house.cjs route <P> && node <3d-house>/scripts/house.cjs check <P>
```

`WRONG interior design` must be fixed. Read each `note  design, …` line and either fix it or be able to say why it is
right for this room. The numbers behind the check, and the ones to use by hand, are in `references/measurements.md`.

## 5. Look like a decorator

Render a draft of every main room (3d-house stage 3) and look at each one full size. Ask:

| Look for | If so |
|---|---|
| Does one thing draw the eye? | if several do, calm all but one |
| Everything pushed against the walls? | pull the seating together, let the sofa stand free if there is about 0.9 m behind it |
| Everything the same height? | add one tall piece or a taller lamp |
| Everything the same beige, or one colour shouting? | move an accent closer to or further from the wall colour |
| Same picture, cushion or lamp in every room? | change `accent` and `accent2` in that room |
| Bare worktops, tables, beds? | group two or three objects of different heights, then stop |
| Cluttered? | remove a third |
| Would a person sit, read, cook, sleep here comfortably? | go back to step 3 |

Change the plan, draft again. Stop when a stranger would guess the room's use and the owner's taste at a glance.

## 6. Hand over

- the style in one sentence, the palette as named colours with hex values
- a table per room: focal point, main pieces with sizes, accent colours, feature wall, lighting
- what follows the drawings, what you chose, and anything to check on site (sockets, radiators, door swings, ceiling height)

Without a 3d-house project this table **is** the result; give positions as distances from two walls.

## Files

| | |
|---|---|
| `references/styles.md` | six house styles: palette, materials, what to avoid |
| `references/rooms.md` | a recipe for each kind of room |
| `references/measurements.md` | distances, heights and proportions, with sources |
| `references/plan-keys.md` | everything the 3d-house engine understands |
