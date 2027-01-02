# plan.json

One file describes the whole house. `tests/bench/plan.json` is a complete, checked example: copy its shape.

Coordinates are in the plan's units. The origin is the **top-left corner of the
plot** (or of the house when there is no plot), `x` to the right, `y` downwards,
the same on every floor.

```json
{
  "title": "Name for the house",
  "units": "ft",
  "floorHeight": 10.5,
  "style": { "preset": "contemporary" },
  "floors": [
    {
      "name": "Ground Floor", "short": "GF",
      "rooms":    [ {"name": "Living Room", "type": "living", "x": 5, "y": 10, "w": 16, "d": 14, "source": "plan"} ],
      "stairs":   [ {"x": 24, "y": 29, "w": 4, "d": 13, "type": "straight", "up": "N"} ],
      "openings": [ {"kind": "door", "x": 13, "y": 24, "w": 3, "front": true},
                    {"kind": "window", "x": 5, "y": 17, "w": 5},
                    {"kind": "opening", "x": 21, "y": 17, "w": 8} ]
    },
    { "name": "First Floor", "short": "FF", "rooms": [], "stairs": [], "openings": [] }
  ],
  "site": {
    "x": 0, "y": 0, "w": 70, "d": 65, "wallHeight": 7,
    "gates":  [ {"x": 59, "y": 65, "w": 18, "kind": "main"}, {"x": 3, "y": 0, "w": 3.5, "kind": "wicket"} ],
    "lawns":  [ {"x": 56, "y": 1, "w": 13, "d": 50} ],
    "paving": [ {"x": 50, "y": 55, "w": 19, "d": 9, "car": true} ],
    "patio":  {"x": 48, "y": 10, "w": 8, "d": 40},
    "pool":   {"x": 2, "y": 34, "w": 16, "d": 8}
  },
  "cta": {"label": "Book a viewing", "href": "https://…"}
}
```

- `cta` (optional): the page's one action, shown as a button on every screen
  and in the Rooms & areas panel. Only set it when the user gives a real link.
- `tier` (optional, testing only): `"high"`, `"mid"` or `"low"` forces a device
  tier. Normally the page decides for itself.

### Floors and rooms
- `floorHeight`: default floor-to-floor height in plan units (default 3 m). A
  floor's own `"height"` overrides it (e.g. ground 12.5, first 12.5, mumty 10).
- `size` on a room: the size written on the sheet, e.g. `"16' × 13'"`. It is shown
  everywhere and checked against the rectangle.
- `area`: the covered area written on the sheet, e.g. `"5,041 sq ft"`.
- `qibla`: degrees clockwise from the top of the sheet, when the drawing or the
  north arrow gives it. Prayer mats and the mihrab face it. Say it must be confirmed on site.
- `wallThickness`: outside walls, in plan units (default 0.18 m). `thinWall`: inside walls.
  Without it, inside walls are the same, or 0.12 m when the outside is over 0.2 m. Only when
  inside walls differ among themselves, list the thin ones per floor:
  `"thin": [[horizontal 1|0, line, from, to]]`, in plot coordinates (`[1, 11.2, 2, 8]` = the
  wall along y 11.2 from x 2 to x 8). `"low": [[horizontal, line, from, to, height]]` marks half-height walls.
- `"tiles": false` (or a height in metres) on a wet room changes its wall tiles;
  `style.tileColor` their colour. `"tour": false` leaves a room out of the walk.
- Plants appear only where you ask for them with `"extra": ["plant"]`.
- `plinth`: how far the ground floor sits above the ground (e.g. 2 for
  "F.F LEV +2'-0""). The house sits on a stone plinth, and steps are added
  automatically outside every exterior door.
- Rooms are rectangles: `x`, `y` = top-left corner, `w` = width (left to right),
  `d` = depth (top to bottom). Neighbouring rooms share their edge exactly
  (one room's `x + w` equals the next room's `x`); walls are built on room edges,
  so a gap or overlap makes a double or missing wall. The edge is the middle of the wall
  (read-the-plan.md, Sizes). An L-shaped room is two
  rectangles with the same name joined by an `"opening"` as wide as the shared
  edge.
- `type` picks the floor finish and furniture:

  | type | floor | furniture |
  |---|---|---|
  | `bedroom` | wood | bed (double/king if the room allows), nightstands; a wardrobe only when no `closet` opens off it |
  | `living` | wood | sofa facing a TV, second sofa in big rooms, rug, coffee table |
  | `kitchen` | tiles | fitted runs with wall units, sink, hob, fridge; island if ≥ 3.2 m |
  | `dining` | wood | table with 8, 6 or 4 chairs |
  | `drawing` | wood | two sofas and a rug |
  | `bathroom` | tiles | shower, toilet, vanity with mirror, tiled walls (double vanity over 8.5 m²) |
  | `wc` | tiles | toilet and vanity, or a small hand basin when tight |
  | `office` | wood | desk, chair, computer, bookshelf |
  | `closet` (dress, walk-in) | wood | fitted bays (hanging, shelves, drawers) along the clear walls, 0.8 m kept free |
  | `prayer` | wood | mihrab, prayer mats facing `qibla`, Quran shelf |
  | `laundry` | tiles | washer, dryer |
  | `garage` | concrete | car |
  | `hall` (lobby, landing, foyer) | marble | console when there is space |
  | `stair` | marble | none: the room that holds a staircase |
  | `void` | none | none: double-height space open to the floor below; give it the same rectangle as the room below |
  | `balcony` / `terrace` / `porch` / `deck` | deck / stone | none; no walls; railings on upper floors |
  | `roofgarden` | deck + lawn | pergola lounge (L-shaped outdoor sofa, coffee table, string lights), bistro dining sets, planter boxes with greenery, artificial lawn; glass railings |
  | anything else (store, other) | wood | none |

  Optional `"floor"` overrides the finish: `wood`, `tile`, `marble`, `stone`,
  `carpet`, `concrete`, `deck`.
- `source`: `"plan"` if the size is written on the plan, `"estimated"` otherwise.
- **Furniture overrides** (match what the plan draws): `"furniture": [...]`
  replaces the room's default set; `"extra": [...]` adds to it. Items: `bath`,
  `shower`, `toilet`, `basin`, `doubleBasin`, `bed`, `wardrobe`, `desk`, `shelf`,
  `tv`, `sofa`, `armchair`, `lounge` (rug, coffee table, sofas round three sides,
  armchair, plants), `dining4`, `dining6`, `dining8`, `dining10`, `island`,
  `plant`, `prayer`, `washer`, `console`, `car`, `handBasin`, `prayerMat`, `mihrab`, `quranShelf`. Example: a master bath with a tub, shower
  cabin and twin basins: `"furniture": ["bath", "shower", "toilet", "doubleBasin"]`;
  a kitchen with an 8-seat table: `"extra": ["dining8"]`.
- `drawing` rooms longer than about 5.5 m get a dining table at one end and a
  full sitting area at the other. Double-height rooms, dining and drawing rooms
  get a crystal chandelier (`"chandelier": false` to drop it). Every other room
  gets ceiling downlights. Big windows get curtains except in kitchens and wet rooms
  (`"curtains": false` on a window or in `style`).

### Stairs, floors and prayer room
- `style.stairRailing`: `glass` or `metal`. `style.stairStyle`: `closed` (the default: treads, risers and a smooth underside), `floating`, or `solid` (only for a stair with nothing below it). On a flight, `"wind": 1` fans the steps round the turn between the flights before and after it. `style.stairLights`: lit nosings; `false` turns them off.
- `"floor": "herringbone"` on a room, or `design.floor` for every timber floor.
- `"leaf"` on a door: a leaf standing open, hinged at the start (`a`) or end (`b`) of the opening, swung to the `+` or `-` side. Check the plan view: it must miss the furniture.
- `"art": [[floor, x, y, "S", width, height, middle above that floor]]`: a large picture at a wall face, facing N, S, E or W, in plan units.
- `P.prayer`: `mats` (separate mats) or `plain` (one rug) in place of the fitted niche and carpet. `P.prayerText: false` leaves out all lettering.
  Get `qibla` from the drawing; ask for it to be confirmed on site. Lettering must come from the supplied pictures, never be redrawn by hand.

### Interior design
`"design"`: `warm-modern`, `quiet-luxury`, `japandi`, `classic`, `mediterranean`, `country`, or an object with `style` and
overrides. A room's `"look"` changes that room only: `{"accent": "#8a4f3a", "wall": "#e4ddd0", "feature": "slats", "featureWall": "N"}`.
The engine arranges seating in groups, adds rugs, lamps, pictures, bedding, tableware, skirting, panelling and ceilings from it.
All keys, all items and exact positions (`["sofa", x, y, angle, width]`) are in the interior-decorator skill,
`references/plan-keys.md`. More items for `furniture` and `extra`: `sideboard`, `floorLamp`, `sideTable`, `pouf`,
`mirror`, `picture`, `towels`, `runner`, `dresser`.

### Stairs
Each stair is listed on the floor it **starts** on and rises one floor (or
`"rise"` in plan units). The floor above automatically gets a hole and a guard
rail, and Walk mode lets you climb it.
- `x`, `y`, `w`, `d`: the stair's footprint (flights plus any half landing).
- `"up"`: `N`, `S`, `E` or `W`, the direction you walk on the first flight going
  up (N = up the page).
- `"type": "straight"`: one flight along `up`. The top is the far edge of the
  footprint; you step off it there onto the next floor, so a room on the floor
  above must touch that edge.
- `"type": "u"` (dog-leg, the default): the footprint is split into two lanes
  side by side. The first flight climbs along `up`, a half landing fills the far
  end, and the second flight comes back the other way. You start and arrive at
  the same end of the footprint, in different lanes. `"turn": "left"` (default)
  means you turn left at the landing, so the first flight runs in the right
  lane; `"turn": "right"` is the mirror.
- The room you step on at the bottom and the room you arrive in at the top must
  both exist, just outside the footprint, or around it when the stair has a room of its own. Doors and openings must let you reach
  them. Furniture is kept clear of stairs automatically.

- **Any other stair shape** (L-shaped, split landings, a flight that turns
  twice): list its parts in order as `"flights"`. Each part is a rectangle
  with the direction you walk going up (`up`) and the fraction of the rise at
  its start and end (`from`, `to`). A landing has `from` = `to`, and its `up`
  is the direction you cross it. Parts must touch end to end; the last part's
  far edge is where you arrive.
  ```json
  {"flights": [
    {"x": 25.25, "y": 27.9, "w": 4, "d": 11.5, "up": "N", "from": 0,   "to": 0.6},
    {"x": 25.25, "y": 23.9, "w": 8, "d": 4,    "up": "E", "from": 0.6, "to": 0.6},
    {"x": 29.25, "y": 16.3, "w": 4, "d": 7.6,  "up": "N", "from": 0.6, "to": 1}]}
  ```
  `"wind": true` on a part makes winder treads; `"noHole": true` keeps the floor above whole over it.
  Rooms beneath a flight or landing that has headroom (a WC under the landing)
  stay usable. `"stairStyle": "floating"` in the style draws open treads
  instead of a solid stair.

### Openings
`x`, `y` = the centre point of the opening, exactly on a room edge.
- `door`: 2.1 m high with a frame (the front door is taller). `"front": true`
  marks the main entrance: it gets a porch canopy, the path and the start of
  the tour, and it decides which side is the **front elevation**.
- `window`: sill and head heights come from the style; override with `"sill"`
  and `"head"` (plan units above that floor). `"arch": true/false` overrides
  the arch.
- `opening`: full-height gap for open-plan spaces, arches and void edges.
- `w` = width in plan units. Leave it out for a normal size.
- Every room needs at least one door or opening.

### Style (the elevation design)
`"style": {"preset": "..."}` plus any overrides:

| preset | look |
|---|---|
| `modern` | white render, wood cladding on the upper front, flat roof with deep white overhang, black frames, tall windows, glass balconies, dark floor band |
| `contemporary` | warm render, stone on the ground-floor front, flat roof behind parapets, bronze-grey frames, glass rails, stone boundary wall |
| `minimal` | all white, parapet roof, floor-to-ceiling black-framed glazing, no ornament |
| `classic` | cream render, slate hip roof, white frames and cornice bands, columned porch, iron railings, brick boundary |
| `spanish` (also `mediterranean`, `tuscan`) | rough stucco, terracotta barrel-tile hip roof, arched windows, dark timber frames, wrought-iron balconies, columned porch |
| `farmhouse` | white lap boarding, steep standing-seam metal gable roof, black frames, porch posts, picket-style fence |

Overrides (any of these, all optional): `wall` (`render`, `stucco`, `brick`,
`stone`, `wood`, `board`, `concrete`), `wallColor`, `accent` (a wall material or
`none`), `accentColor`, `accentOn` (`upper-front`, `ground-front`, `front`,
`upper`, `all`, `none`), `roof` (`flat`, `parapet`, `hip`, `gable`, `none`),
`roofPitch` (degrees), `roofColor`, `roofTile` (`barrel`, `slate`, `metal`),
`overhang` (m), `fascia`, `frameColor`, `windowStyle` (`rect`, `arched`), `windowGrid` (true: black
mullions and transoms on every window), `sill` and `head` (m above floor),
`railing` (`glass`, `metal`, `wrought`, `louver`: full-height black slats with
climbing plants; set `louverHeight`, `louverColor`, `greenery`; one balcony can
override it with its own `"railing"`), `stairStyle` (`solid`, `floating`), `band`
(colour of the floor band, or `null`), `plinth` (colour or `null`), `canopy`,
`columns`, `columnColor`, `frontDoor` (leaf colour, or `false`), `portal` (true:
a projecting frame round the entrance, rising above the parapet; set
`portalThickness` and `portalDepth` in plan units, `portalMaterial`,
`portalColor`, `soffit`), `led` (true: LED strips lining the portal),
`boundary` (`render`, `stucco`, `stone`, `brick`, `travertine`, `fence`,
`railing`), `boundaryColor`, `furniture` (`ornate` for carved sofas and consoles; otherwise contemporary), `closetColor`, `gateColor`, `gateGlow` (true: a glowing lattice
lantern motif on the gates), `sofaColor`, `accentFabric`, `headboard`, `interiorWall`, `exposure` (default
0.92), `doorOpen` (front door stands open; default true unless the hall behind is under 2.3 m deep), `time` (`day` or `dusk`: purple-pink sky, lit
windows, glowing LEDs; the viewer can switch between them). Wall materials
also include `travertine` (warm stone cladding laid in long horizontal
courses). Colours are `"#rrggbb"`.

**Reading a render:** match the cladding colour and material, where it is used,
the parapet and roof form, the frame colour and glazing grid, balcony screens
(louvres, glass), any entrance portal and lighting strips, the gate design and
house number, and the time of day. Example (a Pakistani modern villa at dusk):
`{"preset": "contemporary", "wall": "travertine", "wallColor": "#e8d3b6", "roof": "parapet", "frameColor": "#141414", "windowGrid": true, "railing": "louver", "portal": true, "portalThickness": 2.67, "led": true, "gateGlow": true, "stairStyle": "floating", "time": "dusk"}`.
Example from an elevation photo:
`{"preset": "contemporary", "accent": "stone", "accentColor": "#9a8f80", "accentOn": "front", "roof": "parapet", "frameColor": "#111111", "railing": "glass"}`.

### Site
`site` is the plot rectangle; leave it out if the plan shows no plot. A boundary
wall (`wallHeight`, default 1.8 m) is built round it with piers, and gates open
inward. The road runs past the main gate. Inside the plot the ground is paved;
`lawns` are grass (trees are planted in the larger ones); `paving`/`driveway`
are stone, with `"car": true` to park a car. `patio` and `pool` take one
rectangle or a list. `hedges` are rectangles planted with clipped shrubs.
`houseNumber` puts a gold plate on the gates. `roads`: a list of
`{"side": "top"|"bottom"|"left"|"right", "width": 40}` (right of way in plan
units, footpaths included). Each road gets kerbs, centre markings, street lights
and street trees. `neighbours: true` (with `neighbourWidth`, the plot width)
adds typical neighbouring houses on the plots either side and across each road,
for context. Each one is two storeys plus a mumty with parapets, framed windows, a
door canopy, a first-floor balcony, and a boundary wall and gate. On a plot under about 15 m wide
they fill the outside views: leave them out unless the surroundings matter. Finishes vary
(render, travertine, stone, brick, concrete), and every house faces its own road. `frontWallHeight` sets the
boundary wall on the road side alone (0 = no wall, gates and piers only).
Gates are drawn closed but you can walk through them. Older plans with an `outdoor` block and a single-floor
`rooms` list still work.

