# ASCOD rear access door axis (hinge shaft), thread rebuilt by wire-laser DED in 316LSi at the EDA AM Village: reconstruction

Hinge axis of the heavy rear access door of a GDELS ASCOD tracked vehicle (Spanish Army Pizarro, est.). Its thread was damaged in maintenance so the door could not be reassembled; at the EDA AM Village in Albacete, Meltio cut the damaged end away and rebuilt it in 316LSi by wire-laser DED (41 minutes) instead of turning a new axis from oversized bar (S1).

Catalog row `gdels-ascod-rear-door-axis-meltio-wire-laser-repair` in [`../catalog.md`](../catalog.md). Process Wire-laser DED repair (Meltio): damaged thread cut away, end rebuilt in 316LSi, machined (est.), material 316L. **Fidelity D**: no photo, drawing or dimension of the axis is published; S1's image is an illustration of the vehicle. The axis is drawn as a turned hinge shaft (a 40 mm pin with a head collar and an M30 threaded end), with the threaded end as the rebuilt deposit, sized so its volume matches the stated 22 minutes of laser-on time at a typical wire-laser rate (a loose check). The deposit is 316LSi (S1); the shaft's own steel is not stated, and 316L is used for the whole mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`gdels-ascod-rear-door-axis-meltio-wire-laser-repair.step`](gdels-ascod-rear-door-axis-meltio-wire-laser-repair.step), [`gdels-ascod-rear-door-axis-meltio-wire-laser-repair.stl`](gdels-ascod-rear-door-axis-meltio-wire-laser-repair.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Point of need manufacturing: Metal Additive Manufacturing in Defense](https://meltio3d.com/point-of-need-manufacturing-metal-additive-manufacturing-in-defense/) (Meltio, 2026-05) | copyrighted, cited only | 'Combat damage repair: GDELS vehicle door axis': an axis supporting the rear access door, under constant wear from the heavy door; 'the thread was damaged, making assembly impossible'; 'Traditionally, this is manufactured by turning an oversized bar stock'; 'Meltio eliminated the damaged area entirely and the geometry was rebuilt with 316LSi Stainless Steel'; total print time 41 min 12 s, 21 min 57 s of active laser; the image placed with it (AM_village_5) is an illustration of a GDELS tracked vehicle, not the part; the FAQ names 'ASCOD door axes' (the catalog's meltio3d.com/?p=92136 redirects here) |
| S2 | [On-demand repair and manufacturing (Meltio defense)](https://meltio3d.com/meltio-defense) (Meltio, unknown) | copyrighted, cited only | mentions ASCOD door axes among Spanish armored-vehicle spare parts; no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the part, the damage (the thread), the usual manufacture (turned from oversized bar), the repair (damaged
   area removed, rebuilt in 316LSi) and its times; no dimensions or photo.
2. The axis is drawn as a turned hinge shaft: a 56 x 12 mm head collar, a 40 mm shank and an M30 x 3.5 threaded
   end 30 mm long behind a 6 mm undercut, with a 6 mm cotter-pin hole.
3. The rebuilt end (from the shoulder to the tip) is a separate revolved body unioned to the shank. Its as-built
   volume, about 24 cm3 (0.19 kg of 316LSi), matches about 22 minutes of laser-on time at about 0.5 kg/h, which
   supports the size class but not the exact numbers.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pin_d` | 40 mm | est.: hinge-pin diameter for a heavy armored rear door (ASCOD's rear door is a large single door) | +-30 % |
| `length` | 260 mm | est.: through two or three hinge knuckles | +-35 % |
| `head_d` | 56 mm | est.: head collar at the unthreaded end | +-25 % |
| `head_l` | 12 mm | est.: head collar length | +-30 % |
| `thread_d` | 30 mm | est.: M30 x 3.5 thread for the retaining nut; with the rebuilt length below, the deposit (as built about 32 mm across) is about 24 cm3, 0.19 kg of 316LSi, which a wire-laser head lays in about 22 min at about 0.5 kg/h, matching S1's laser-on time | +-25 % |
| `thread_l` | 30 mm | est.: threaded length (see thread_d) | +-30 % |
| `pitch` | 3.5 mm | M30 coarse pitch (drawn as rings, not a helix) | +-0.5 mm |
| `undercut_l` | 6 mm | est.: thread run-out groove at the shoulder | +-3 mm |
| `deposit_extra` | 1 mm | est.: radial machining allowance on the as-deposited end (not modeled; the model shows the machined thread) | +-1 mm |
| `grease_d` | 6 mm | est.: cross hole for a cotter pin through the threaded end | +-2 mm |

## What the evidence pins down

- the part: the axis carrying the heavy rear access door of a GDELS vehicle (ASCOD in S1's FAQ), normally turned from oversized bar (S1)
- the repair: damaged thread removed entirely, geometry rebuilt in 316LSi by wire-laser DED in 41 min 12 s, 21 min 57 s with the laser on (S1)

## Still guessed

- every dimension (the rebuilt volume is a loose check)
- the base steel
- post-machining and thread size
- **Plausible, not from evidence:** the whole shape: head collar, plain shank, undercut, threaded end, cotter-pin hole
- **Plausible, not from evidence:** threads drawn as rings
- **Plausible, not from evidence:** every dimension

## Model and FT-1

- Bounding box 260.0 × 56.0 × 56.0 mm, volume 316.3 cm³ (2514.7 g in 316L by handbook density; 844.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.196x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.196 (up axis y, height 56.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.136 (up axis y, height 56.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.079 (up axis y, height 56.0 mm)
- Fine features: none flagged
- Full-size section that fits: the rebuilt threaded end with the shoulder: a 40 mm diameter x 50 mm piece, cut lengthwise to an 11 mm slab on T3

## Printing it on FT-1

At about 56 x 56 x 260 mm the axis needs about 0.2x to fit FT-1 whole. The useful full-size piece is the repaired
end: the shoulder, undercut and threaded length (about 40 mm across, 45 mm long), which fits the D40 plate upright
only if shortened to 15 mm; lying down, an 11 mm slab through the axis fits the T3 plate. A DED repair is a bead
build-up on a bar, so an LPBF piece shows the geometry, not the bond.
