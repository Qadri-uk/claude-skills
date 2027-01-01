# Sources looked at

Last checked: 2026-12-31. Ideas are described in our own words; no code was copied from any of these.

| Source | Licence | Use |
|---|---|---|
| github.com/alduhi0/realistic-walkthrough | MIT | read, ideas below |
| github.com/Shoebtamboli/floorplan-3d | MIT | read, ideas below |
| github.com/cdt2019/floorplan-3d-skill | MIT | read, ideas below |
| github.com/Nyxera0x/blueprint | MIT | read, ideas below |
| Nuu-maan/skill, `floor-plan-to-house` | MIT | read, ideas below |
| github.com/JoeApo108/flat-visualisation-skill | none given | ideas only, no code |
| github.com/ahmadiqbal-tmitm/PDF-Floorplan-and-images-to-3D-model-converter | MIT | read, ideas below |
| github.com/QuantGeekDev/awesome-ai-archviz | CC0 | a list; search it again next time |
| discourse.threejs.org/t/kitchen-configurator-with-baked-lighting-you-can-still-recolour-runs-on-phones/97564 | forum | baked light, see "To try next" |
| discourse.threejs.org/t/native-gaussian-splatting-in-three-js-for-webgpu-renderer/93509 | forum | not used: splats need photographs of a real building |
| plan readers trained on CubiCasa5K | non-commercial data | turned down: licence |
| open-estate | non-commercial | turned down: licence |
| curiositech/some_claude_skills, interior-design-expert | MIT | read, ideas only: clearances, layered light |
| pepuscz/planhaus | MIT | read, ideas only: people and routes before furniture, one table of rules |
| Poly Haven | CC0 | furniture, textures, skies, plants |

## Ideas taken from the first pass (2026-12-31), pooled

| Idea | Where it went |
|---|---|
| draw the reading back and compare it with the sheet | `check_plan.py` |
| a written size beats a measured one and sets the scale | `check_plan.py`, `read-the-plan.md` |
| every room must be reachable from the front door | `check_plan.py`, `house.cjs route` |
| rough render, look at every room, then the full render | `render.py --draft`, stage 3 |
| keep a list of known mistakes and check it | `lessons.md` |
| joinery detail is what makes a kitchen look real | fitted kitchens and closets |
| say plainly what was estimated | stage 5 |
| keep private names out | `read-the-plan.md` |

## To try next

1. Baked light in the walk itself, so the live 3D looks closer to the pictures.
2. A dimension-by-dimension comparison of the drawn-back plan over the original sheet.
3. Render the photoreal pictures with higher-resolution scanned furniture than the web version.
4. More styles, and a second shape for sofas and beds, so houses differ more.
