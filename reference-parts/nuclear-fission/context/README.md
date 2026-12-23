# Context view: printed parts in a 17x17 PWR fuel assembly

![Fuel assembly context](fuel_assembly_context.png)

![The two ends of the assembly turning](fuel_assembly_turntable.gif)

This shows where the two printed parts that have run in 17x17 PWR fuel assemblies sit:

- **Lower end:** the Westinghouse AM debris-filtering bottom nozzle (AMBN, Alloy 718), in blue. It is
  [`westinghouse-am-bottom-nozzle-ambn-farley`](../westinghouse-am-bottom-nozzle-ambn-farley/), grade C.
- **Upper end:** the Westinghouse AM thimble-plugging device (316L rodlets), in orange, seated on the top-nozzle
  adapter plate with its 24 rodlets down in the guide thimbles. It is
  [`westinghouse-am-thimble-plugging-device-byron-1`](../westinghouse-am-thimble-plugging-device-byron-1/), grade C.

The fuel rods, guide thimbles, spacer grids and top nozzle are ghosted. In the still, the left panel is a to-scale
elevation of the whole assembly (about 4 m), with the two windows marked. The animation (`fuel_assembly_turntable.gif`,
24 frames, 2.6 MB) turns the same two windows once about the assembly axis.

## Dimensions

| What | Value | Source |
|---|---|---|
| Pin pitch | 12.5984 mm | BEAVRS benchmark specification ([MIT CRPG](https://github.com/mit-crpg/BEAVRS), MIT license) |
| Assembly width | 214.0 mm (8.426 in) | AP1000 DCD Tier 2 Table 4.1-1 (NRC ADAMS ML071580895) |
| Fuel clad outer radius | 4.572 mm | BEAVRS |
| Guide tube radii (outer / inner) | 6.0198 / 5.6134 mm | BEAVRS (dashpot narrowing not drawn) |
| Axial positions of the rod ends, eight grids and top nozzle | as listed in `build_context.py` | BEAVRS axial table, measured from the bottom of the fuel rods |
| Grid strap thickness | 0.5 mm | est., typical grid strip |
| Gap from bottom nozzle to the rod end plugs | 5 mm | est. |
| Top-nozzle adapter plate, walls, top ring | 12.7, 6, 18 mm | est. (the holddown leaf springs are not drawn) |

The grids are plain egg-crates, with no mixing vanes or springs. The top nozzle's flow holes are schematic. The two
printed parts are the reconstructions from their own folders: their `part.yaml` files list each dimension's source,
and their grades apply here.

## Rebuild

Build the two parts first, because their STL files are git-ignored. Then, from this folder:

```bash
DISPLAY=:97 python build_context.py          # the still
DISPLAY=:97 python build_context.py --gif    # the turntable animation
```
