---
name: 3d-house
description: Use when the user types "3D HOUSE" (any case) or gives floor plans, blueprints, architect or submission drawings, elevations, sketches or a written brief and wants a 3D model, a walk-through or POV tour, photoreal renders, 360 rooms, a construction or "watch it being built" story, or a website that shows and sells a house or building. Also use when asked to improve or update this skill.
---

# 3D House

Turns an architect's drawings into four things that agree with each other because they
all come from one `plan.json`:

1. a furnished house to **walk through** in the browser, with a planned tour of every room
2. **photoreal pictures** and 360° views, inside and out, day and dusk
3. a **build story**: the same house going up on its plot, from bare ground to lights on
4. a **website** that puts these together with room descriptions, sizes and real plans

**The rule that matters most: the drawing decides, the scripts check, and you look.**
Positions and sizes come from the sheets. Every stage has a check that must pass, and
every picture must be opened and looked at before the next stage starts.

Do not ask questions first. Where a sheet is unclear, choose sensibly, mark it
`"estimated"`, and list it at the end.

## What to make

| The user asks for | Do stages |
|---|---|
| "3D HOUSE", a model, a tour or a walk-through | 1, 2, 5 |
| Realistic pictures or 360° rooms | 1, 2, 3, 5 |
| The build story, a website, a landing page, "everything" | 1 to 5 |
| "Improve the skill", "check for new techniques" | `references/improve.md` |

`S` below is this skill's folder. Work in one project folder per house (`<P>`), holding
`plan.json`. As soon as stage 1 passes, save it somewhere that lasts (commit it, or send it to
the user): containers can disappear.

## 1. Read the drawings

Read `references/read-the-plan.md`, then write `<P>/plan.json` using `references/plan-json.md`
(complete example: `tests/bench/plan.json`).

```bash
node S/scripts/house.cjs plan <P>    # checks your reading and draws it back as plan_check.png
```

**Go on when** nothing says `WRONG` **and** you have compared `plan_check.png` with the sheet,
floor by floor. A wrong number here is wrong in every picture later.

## Interiors: use the interior-decorator skill

Every house gets a design, not just furniture. If the `interior-decorator` skill is available, load it now and set
`design` and the rooms' `look` in `plan.json` before stage 2; its critique list is part of looking at pictures in stages 2
and 3. Without it, the engine picks a style that suits the outside (`design` in `references/plan-json.md`).

## 2. The walk

```bash
node S/scripts/house.cjs all <P>     # build, plan the walk, check it, one picture per stop in shots/ (about 2 min)
```

`route`, `check` and `shots` also run on their own. Only `shots` can be skipped while you adjust.

The walk is planned for you: in at the front door, through real doorways, up the stairs,
into every room. **Go on when** the check has no `WRONG` line and you have looked at
**every** picture in `shots/` and asked, room by room:

- Would a visitor know which room this is, and does its furniture fit its use?
- Is anything standing in a doorway, a window or a stair? Is any view mostly blank wall?
- Can you see each staircase start and arrive (`…-stairs-to-….jpg`)?
- Do gates, street side, glazing and stairs match the sheets?

Fix by changing `plan.json`, then run it again:

| Wrong in the picture | Change |
|---|---|
| "no space for bath" in the check | another order in `furniture`, a door moved off that wall, or a misread room size |
| the front door leaf fills the view | `style.doorOpen: false` |
| a curtain in the way | `"curtains": false` on that window, or in `style` |
| narrow lobby, nearly blank | normal for a passage under 1.2 m: `"tour": false` on it |
| neighbours crowd a small plot | leave `site.neighbours` out |
| wall or gate hides the house | `site.frontWallHeight`, as the drawing allows |
| rooms look bare, mismatched or badly arranged | the interior-decorator skill: `design`, `look`, exact positions |

`references/lessons.md` lists faults owners noticed before; check for each one.

## 3. Photoreal pictures

Read `references/photoreal.md` (one-time setup, times, faults to look for). For chosen cameras use `photo/shots.py`; to put this light into the 3D walk, see "The baked walk" there.

```bash
node S/scripts/photo/export.cjs <P>
BL S/scripts/photo/render.py <P> stills day --draft | grep SHOT     # BL = the Blender python
BL S/scripts/photo/render.py <P> stills dusk --draft --only outside
```

Each picture finds its own best viewpoint in the room. For a few only, add
`--only kitchen,bedroom-1,outside-corner` (parts of room names, or `outside-front`,
`outside-corner`, `outside-aerial`, `outside-rear`).

**Look at every draft.** Fix and draft again. Only then run the same commands without
`--draft`, in the background, and `panos` for the 360° rooms. Tell the user how long it will
take: a draft is about half a minute, a final several minutes.

## 4. Build story and website

```bash
BL S/scripts/photo/story.py <P> --draft --only 0,18,30,42,56,66,74,82,95   # look first
BL S/scripts/photo/story.py <P>              # wide screens   (resumes if stopped)
BL S/scripts/photo/story.py <P> --portrait   # phones
node S/scripts/site.cjs init <P>             # writes site.json with every room's facts
# write the words: references/website.md
node S/scripts/site.cjs build <P> && node S/scripts/site.cjs check <P>
```

**Go on when** the check has no `WRONG` line and you have looked at `site-shots/` at both widths.
A site is hidden from search (`"private": true`) until the owner says it can be public.

**Explore page** (when asked for a dollhouse view, "look around" or the richest version): the house turns at dusk, opens
floor by floor from above, and every chosen room is a 360° picture.

```bash
node S/scripts/explore.cjs init <P>          # rooms and cameras in photo/explore/data.json: trim it, write the notes
BL S/scripts/photo/explore.py <P> --draft    # look, delete the drafts, then run without --draft (about 2 hours)
node S/scripts/explore.cjs build <P> && node S/scripts/explore.cjs check <P>   # adds explore/ to the site; link to it
```

In the drafts look up, down and behind, not only ahead. A stopped run carries on where it left off. If a room opens on a bare wall
(`explore/thumb/` shows each opening view), give it `"turn": 90` (degrees to the right) in `data.json` and build again.

## 5. Hand over

Send the files (the `site/` folder as a zip, or `tour/`), or publish where the user asked.
Publishing somewhere public needs their go-ahead. Then, briefly:

- one line on the style and what it is made of
- a table per floor: room, size, "from the plan" or "estimated"
- the total indoor area beside the sheet's figure
- what you estimated or simplified, and anything to confirm on site (qibla, levels)
- what you could not check

End with: "Something off? Tell me like: make the kitchen 12 by 14 feet and I'll fix it." (use the plan's units)

**Changes later:** edit `plan.json`, moving neighbours, rooms above and below, doors and
stairs so walls still meet, then rerun from stage 2. Only redo renders the change can be seen in.

**When the owner reports a fault,** fix the cause so it cannot return: a rule in the engine or
a line in a check first, and a note in `references/lessons.md` second.

## Without code tools

In a plain chat, do stage 1 by careful reading, put the JSON in the `plan` block of
`assets/template.html`, fill `<!-- STATIC SUMMARY -->` with a heading and one Room | Size
table per floor, and hand back that one file. Say which checks could not be run. The furniture
models are left out there, and the built-in furniture is used.

## Files

| | |
|---|---|
| `references/read-the-plan.md` | reading sheets, levels, openings, stairs, plots |
| `references/plan-json.md` | every key, room type, stair shape and style |
| `references/photoreal.md` | setup, render times, known faults and their causes |
| `references/website.md` | writing the words, theme, search, publishing |
| `references/engine.md` | comfort, keyboard, phone and fallback promises of the tour |
| `references/lessons.md` | what owners complained about, and technical traps |
| `references/improve.md`, `sources.md` | how this skill improves itself, and what it has learned from |
| `tests/` | the made-up test house and the score of each version |
