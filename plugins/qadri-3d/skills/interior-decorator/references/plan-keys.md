# What the 3d-house engine understands

## `design` (whole house) and `look` (one room)

A style name, or an object with `style` and any of these. The same keys work in a room's `look`.

| Key | Sets |
|---|---|
| `wall`, `trim` | wall paint; skirting, cornice and wardrobe doors |
| `timber`, `metal` | furniture timber; handles, legs, lamps, poles |
| `sofa`, `armchair`, `headboard`, `curtain`, `rug`, `rugEdge` | fabrics |
| `accents` (house, list of three), `accent`, `accent2` (room) | cushions, art, throws, china |
| `beds` (house, list), `bed` (room) | blankets and pillows |
| `cabinet`, `upper`, `island`, `top`, `splash` | kitchen fronts, wall units, island, worktop, wall behind it |
| `tile`, `closet`, `wardrobe` | wet room tiles, dressing room timber, wardrobe doors. Giving a bathroom or WC its own `wall` lowers the tiles to 1.2 m and paints above them |
| `diningChair` | `leather`, or a colour for fabric chairs with timber legs |
| `feature` | `slats`, `panels`, `paint`, `stone`, `none` |
| `featureWall`, `featureColor` (room) | `N` `E` `S` `W` (top of the page is N); its colour. Without it: behind the bed or screen, never across a window. Set it when the slats or paint do not appear |
| `ceiling` | `tray` (dropped border with hidden light), `cornice`, `flat` |
| `light` | `ring`, `globe`, `chandelier` over dining tables and in tall rooms |
| `rugs`, `art`, `curtains`, `sideboard`, `styling` | `false` leaves them out |

A colour that is not brown is built as painted wood, without grain.

## Furniture

`"extra": [...]` adds to a room. `"furniture": [...]` replaces everything: pictures, small pieces and, in a kitchen, the
units too (put `"units"` in the list to have them back). In both, each entry is a name (the engine finds the place) or
`[name, x, y, angle, size…]` (exact, middle of the piece). An exact position is not moved for you, so run the check afterwards.
The angle is the way the piece looks away from its wall; for `desk` it is the side the person sits on.

| Item | Size argument (metres) | Footprint w × d |
|---|---|---|
| `sofa` | width | 1.5 to 3.0 × 0.95 |
| `armchair`, `pouf` | | 0.86 × 0.88, 0.5 × 0.5 |
| `rug` (carries the coffee table), `runnerMat` | width, depth | as given |
| `sideTable`, `floorLamp` | | about 0.45 × 0.45 |
| `tv` | | 1.95 × 0.48 |
| `sideboard`, `shelf`, `console` | width (first two) | 1.7 × 0.46, 1.2 × 0.36, 1.3 × 0.4 |
| `bed` | mattress width | width + 1.05 × 2.3. Brings its own two tables, lamps, rug, bench (doubles) and pictures over it: do not add those |
| `twin` | | 2.75 × 2.15, two single beds sharing one table and lamp |
| `bunk`, `toyShelf` | | 2.1 × 1.0, 1.35 × 0.38 (low, with boxes and books) |
| `hooks` | | 1.1 × 0.36, coats, bench and shoes, for halls and utility rooms |
| `units` | | kitchen units, placed by the engine. `"runs": 1` in `look` keeps them on one wall |
| `wardrobe` | width | 0.9 to 2.4 × 0.6 |
| `dining` | seats: 4, 6, 8, 10 | 1.4 to 3.2 × 2.0 to 2.15 |
| `desk` | | 1.5 × 1.3 with chair |
| `picture`, `mirror`, `towels` | width (picture) | on the wall |
| `island` | width | width × 0.95, stools in front |

In the short form without a position, dining tables are `dining4`, `dining6`, `dining8`, `dining10`, and `runner` is a hall runner.

## Making it better

A missing item: add it to `F` in `assets/template.html` with `finish(kind, colour)` materials (`paint`, `cloth`, `timber`,
`lacquer`, `slab`, `brass`, `ceramic`, `leather`), so the photoreal scene gives it a real surface. A scanned CC0 model:
`scripts/photo/add_model.py <Poly Haven id>`, then `slot(...)`. Test on `tests/bench` and follow `improve.md` in 3d-house.
