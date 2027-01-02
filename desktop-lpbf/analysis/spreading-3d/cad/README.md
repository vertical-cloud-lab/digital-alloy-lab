# Strip meshes of FT-1's beds, recoaters and dose chambers for DEM-Engine

These are thin-strip triangle meshes (Wavefront OBJ, **meters**) cut from the repo's own CadQuery models. They are
not redrawn. [`extract_meshes.py`](extract_meshes.py) makes all of them in about 7 s, together with
[`geometry.json`](geometry.json) and the two section plots.

```
python -B desktop-lpbf/analysis/spreading-3d/cad/extract_meshes.py            # CadQuery 2.8, trimesh, matplotlib
python -B .../extract_meshes.py --half-width 1.0 --zmin -6 --zmax 15 --chamber-zmin -40   # the defaults
```

## Frame

- x runs along the recoat stroke; the blade moves +x. y runs across the strip and z points up.
- z = 0 is the powder plane, the well block's top.
- x = 0 is the plate's upstream edge on the center line.
- y = 0 is the bed's center line: world y 8.5 for the T3 (`T3["c"]`), 0 for the Ø40.
- DEM = ft_model world + (56.0, -8.5, 0) for the T3 and + (19.9, 0, 0) for the Ø40, then mm to m.
- Each recoater sits with its cord's lowest point at (x, z) = (0, 0). Translate it along x to place it.
- The plates and the dose heads have their tops at z = 0. Move them yourself.

## Meshes

Every shell is closed, wound consistently and has positive volume, so the normals face out. The script checks this
on every run and records it in `geometry.json["meshes"]`.

| File | What | Source | Triangles |
|---|---|---|---:|
| `t3_land.obj` | MK-24 T3 well block, z -6..0: land, bore walls, 5 mm overflow slot (3 boxes) | fab `mk24()` | 36 |
| `t3_plate.obj` | MK-26 T3 substrate, 6 mm, top at z 0 | fab `mk26()` | 1,468 |
| `t3_hopper.obj` | MK-28a/b T3 hopper walls: in z <= 15 only the two V lips | fab `mk28()` | 24 |
| `t3_clamp.obj` | MK-28c cord clamp | fab `mk28()` | 28 |
| `t3_cord.obj` | 3.0 mm silicone cord | ft_model `cyl(P["cord_d"]/2, ...)` | 1,004 |
| `d40_land.obj` | MK-03 Ø40 well block, z -6..0: land, bore walls, 7 mm overflow slot | fab `mk03()` | 64 |
| `d40_plate.obj` | MK-05 Ø39.8 substrate disc, top at z 0 | fab `mk05()` | 40 |
| `d40_hopper.obj` | MK-08a/b Ø40 hopper walls with their lips (#413's 1.5 mm slit) | fab `mk08_hopper()` | 56 |
| `d40_clamp.obj` | MK-08c cord clamp | fab `mk08_clamp()` | 28 |
| `d40_cord.obj` | 3.0 mm silicone cord | ft_model | 1,004 |
| `chamber_t3.obj` | FPV-05 dose-route block, z -40..0: land, bore, overflow slot, 30 mm through-pocket | `dose_chamber.block("t3")` | 48 |
| `chamber_t3_head.obj` | FPV-07 head (12 mm) and FPV-18 rope, top at z 0 | `dose_chamber.head("t3", 0)` | 320 |
| `chamber_d40.obj` | FPV-04 dose-route block, z -40..0: land, bore, overflow slot, 30 mm pocket 36 deep | `dose_chamber.block("d40")` | 144 |
| `chamber_d40_head.obj` | FPV-07 head (9 mm) and FPV-18 rope, top at z 0 | `dose_chamber.head("d40", 0)` | 320 |

`sections_t3.png` and `sections_d40.png` are x-z sections at y = 0, cut from the OBJ files themselves. Each has five
panels: the hopper route, the recoater, the upstream bore gap, the downstream end with the overflow, and the dose
route.

## How the meshes were made

Each solid is intersected with the box |y| <= 1 mm (about the bed's center line) and the z window. OCCT then
tessellates it with an absolute linear deflection of 0.1 mm and an angular deflection of 0.1 rad; the cord uses
0.005 mm and 0.05 rad, which gives 126 facets round. Triangles are wound by each face's orientation, then merged and
checked with trimesh.

## Approximations and things to know

1. **The MK numbers in the brief were swapped.** MK-08 is the Ø40 hopper (20 x 46 mm, V from z 6) and MK-28 is the T3
   hopper (30 x 57 mm, V from z 30). Sources: ft_model `MADE`, parts.csv M3 and fab `mk08_hopper()`/`mk28()`. Since
   #413 both have a 1.5 mm slit (between the lips' inner corners) with the lips' lowest corners at z 1.0. The files
   are named by bed, and `geometry.json` gives each recoater's MK number.
2. **The lips are as fab draws them.** `lip_fold()` solves the lip's angle and length so that the folded flat lands
   with its inner corner at x ±0.75 and its lowest corner at z 1.0. The bend's arc is drawn as a chord across the
   bend. In the shop the slit is set with a shim to 1.5 ± 0.2.
3. **The cord is ft_model's ideal cylinder,** r 1.5 at z 1.5, 2 mm outside wall A. The clamp's 3.2 x 1.6 slot leaves
   0.1 mm round its sides and top, which is RTV in the real part. The two meshes don't touch. Close the gap, or merge
   the two meshes, if fines must not get in.
4. **The clamps.** MK-08c is placed from its part frame by a shift. In the slab it is symmetric about its slot, so
   the shift is exact. MK-28c comes in the hopper frame. Both clamps' M2 holes are outside the slab (y ±12 and ±20).
   At z <= 15, MK-28c is a free bar, because it is screwed to wall A at z 36.
5. **The z windows.** The beds are cut at z -6..0. The recoaters are cut at z <= 15, so the T3 hopper's vertical
   walls (from z 30) are left out; `--zmax` keeps more. The chamber blocks go down to z -40 (the whole block) rather
   than -6, so that the pockets' walls are usable: the Ø40 head's top runs from z -25 to -5 over a build.
   The T3 head starts at -85 in a sleeve below the block, and the sleeve isn't included. `--chamber-zmin -6` gives
   the brief's window.
6. **The chambers come from the CadQuery solids, not the STL.** `dose_chamber_<bed>.stl` is these same solids
   tessellated at 0.2 mm, in the same frame (ft_model world, powder plane at z 0). The dose blocks replace MK-03 and
   MK-24 on the dose route, so `chamber_<bed>.obj` includes the bore and overflow as well. Use it instead of
   `<bed>_land.obj`, not together with it.
7. **The plates.** Only the 6 mm substrate is included; the heater plate below it is outside the window. The T3
   substrate keeps its two Ø4.2 dowel holes from below at x 6 and 106, on the center line, with drill points up to
   z -1.5. That is real geometry on the underside. The Ø40 disc's three countersunk M2 holes are outside the slab.
8. **The overflow cups** (MK-30 and MK-16) sit below z -41, outside every window. Their top, floor and inside x
   range are in `geometry.json`.
9. **Every shell is closed by faces on the cut planes** (y ±1, z -6 or -40, z 15). Recut if you trim the strip.
   Large flat faces are left as a few long triangles; nothing is remeshed. The chord error on the Ø40's curved bore
   wall and plate ends is under 3 µm.
10. **The parts are drawn at room-temperature size.** The 0.1 mm bore gap assumes the plate and the block are the
    same alloy at the same temperature, as the study does.
