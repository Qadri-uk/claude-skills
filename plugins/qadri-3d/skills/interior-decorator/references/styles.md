# House styles

Pick by the outside of the house and the owner's words. Any value can be overridden in `design`.

| Style | Suits | Background | Timber, metal | Accents | Feature wall, ceiling, light |
|---|---|---|---|---|---|
| `warm-modern` (default for modern, contemporary) | flat roofs, stone or render, black frames | warm white, oatmeal | walnut, black | rust, sage, ink blue | timber slats, tray ceiling, light rings |
| `quiet-luxury` | large villas, travertine, high ceilings | stone, putty | dark walnut, aged brass | tobacco, grey green, charcoal | raised panels, tray ceiling, light rings |
| `japandi` (default for minimal) | small or white houses, big glazing | soft white, linen | pale oak, black | moss, clay, soot | oak slats, plain ceiling, paper globes |
| `classic` | pitched roofs, cornices, brick | cream | mahogany, brass | teal, burgundy, olive | raised panels, cornice, chandelier |
| `mediterranean` (default for Spanish) | terracotta roofs, arches, stucco | lime white | chestnut, iron | terracotta, sea blue, olive | one painted wall, globes |
| `country` (default for farmhouse) | boarding, gables | chalk white | honey oak, gunmetal | slate blue, sage, tan | raised panels, cornice, globes |

**Between two styles?** The owner's words decide, then the household. A brick gable house with children is `country`; the same
house for a couple who entertain is `classic`.

**"Not a show home"** means signs of use, not mess: bookcases with books, hooks with coats, a desk that is used, one worn
timber. Fewer vases and bowls (`"styling": false` leaves out the pieces the engine adds to fill walls), plain ceilings (`"ceiling": "flat"`), no
matching pairs of everything.

Older projects: `style.sofaColor`, `accentFabric`, `cabinetColor`, `closetColor`, `interiorWall` still win over the style.

## What gives each one away as fake

- **warm-modern**: slats on every wall. Use one panel, behind the bed or the screen.
- **quiet-luxury**: shine. Keep surfaces matt and let one metal glint.
- **japandi**: emptiness without purpose. Fewer pieces, each one useful.
- **classic**: carved everything. One ornate piece in a room is plenty.
- **mediterranean**: orange overload. Terracotta is the accent, not the wall.
- **country**: slogans and props. Real materials do the work.

## Colour help

- Wall colour looks darker and stronger over a whole room than on a chip: go one step lighter and greyer.
- Rooms with little sun: warmer walls. Rooms with strong sun: cooler or greyer walls.
- Take the accent from something real: the stone outside, the front door, a rug the owner has.
- Fabrics in renders need muted colours. A strong hex value on a cushion looks like plastic.
