# McGill/NRC five-nozzle premix/micromix hydrogen injector array (five IN625 LPBF injectors): reconstruction

Fuel injectors of a hydrogen-capable gas-turbine burner research rig at NRC: each injector premixes part of the fuel upstream of a swirler and adds the rest as micromix jets near its exit, so the split can run from premix to micromix on fuels from natural gas to pure hydrogen (S1).

Catalog row `mcgill-nrc-premix-micromix-h2-injector-array` in [`../catalog.md`](../catalog.md). Process LPBF (EOS M290), material IN625. **Fidelity C**: S1 states the five separately printed injectors, the cross pattern and the hole clocking; the pitch, injector face, exit diameter and bluff body are measured from its rig CAD figure, scaled from the figure's mm labels, and from its Fig. 7 (pitch in D). The injector length, swirler and fuel holes are plausible, since S1 gives no hole count or size.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`mcgill-nrc-premix-micromix-h2-injector-array.step`](mcgill-nrc-premix-micromix-h2-injector-array.step), [`mcgill-nrc-premix-micromix-h2-injector-array.stl`](mcgill-nrc-premix-micromix-h2-injector-array.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Characterization of a 5-nozzle array using premix/micromix injection for hydrogen (Applications in Energy and Combustion Science 18, 100260)](https://doi.org/10.1016/j.jaecs.2024.100260) (McGill University, National Research Council Canada and Siemens Energy Canada, 2024) | CC BY-NC-ND 4.0; the paper adds that its content is copyrighted by NRC and Siemens Energy Canada and licensed for publication and distribution only; cited only, no figure copied | read in full from the NRC Publications Archive copy (https://nrc-publications.canada.ca/eng/view/ft/?id=937ee951-ac8f-4ef5-9a3b-1e76728730bb). Sec. 2.1: individual injectors printed in Inconel 625 on EOS M290 machines (L-PBF), surfaces that mate with the fuel plenum or the dump plate machined; five nozzles in a cross pattern, nozzles 1-3 with the same clocking of injection holes and nozzles 4 and 5 rotated 180 deg; primary (premix) fuel injected upstream of a swirling section, secondary (micromix) jets in crossflow near the exit; a bluff body at the center of each injector (Fig. 1d); 4 primary and 5 secondary 8 mm fuel lines. Fig. 1 is the rig CAD with dimensions in mm (184, 181, 92), the scale for our measurements of Fig. 1c |
| S2 | [Edison literature search: hydrogen, fuel cells, electrolyzers, CSP and compact heat exchangers](../edison/hydrogen-fuelcells-csp-hx/answer.md) (this repository, edison/hydrogen-fuelcells-csp-hx/answer.md, 2026-12-17) | search summary (ours) | summary |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 (Sec. 2.1) says the injectors were printed one by one in IN625 and seated in a machined dump plate in a cross
   pattern, with nozzles 4 and 5 clocked 180 deg from nozzles 1-3. All five are modeled; the dump plate is not.
2. S1's Fig. 1 is the rig's CAD with labels in mm (184, 181, 92 mm), which gives 1.463 px/mm. In its top cut (Fig. 1c)
   the nozzle centers are 40.1 px apart (27.4 mm) and the drawn nozzle circles 34-35 px (about 23.5 mm, taken as the
   injector face). Fig. 7 puts the side nozzles at 1.72 D from the center, so D = 15.9 mm, the exit diameter here.
   Fig. 1d's bluff body is 0.32 of the circle drawn around it (5.1 mm if that circle is the exit).
3. Each injector is a 50 mm long tube (length estimated) with the 15.9 mm bore, a 5.1 mm bluff-body rod flush with the
   exit held by eight 45 deg swirl vanes, eight primary holes through the wall below the vanes, and twelve micromix
   jets near the exit fed by a gallery in the wall and an axial passage from the base. Hole counts and sizes are
   plausible: S1 gives none.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `injectors` | 5 count | S1 (stated: five-nozzle array; each injector printed separately) | 0 |
| `pitch` | 27.4 mm | S1 Fig. 1c, measured: 40.1 px between nozzle centers at 1.463 px/mm (the 184 and 181 mm labels of Fig. 1b); also 1.72 D in Fig. 7 | +-0.7 |
| `face_od` | 23.5 mm | S1 Fig. 1c, measured: the drawn nozzle circles are 34-35 px across (23.2-23.9 mm) | +-0.8 |
| `exit_dia` | 15.9 mm | S1 Fig. 7 (pitch = 1.72 D) with the measured pitch; 16.0 mm from Fig. 8a's field against the stated 60 mm laser-sheet height | +-0.8 |
| `bluff_dia` | 5.1 mm | S1 Fig. 1d, measured ratio 0.32 of the drawn circle, taken as the exit (schematic, not dimensioned) | +-1.5 |
| `dump_plate_dia` | 99.5 mm | S1 Fig. 1c, measured (machined part, not modeled) | +-1.5 |
| `dump_plate_bolts` | 60.3 mm | S1 Fig. 1c, measured: four bolts at 45 deg to the nozzle arms on a 60.3 mm square (not modeled) | +-1.5 |
| `length` | 50 mm | est.: the injectors sit inside the rig's internal fuel plenum (Fig. 1a schematic outline, not dimensioned) | +-20 |
| `swirl_vanes` | 8 count | plausible: vanes of the swirling section | +-4 |
| `swirl_angle` | 45 deg | plausible | +-15 |
| `vane_t` | 0.8 mm | plausible | +-0.3 |
| `primary_holes` | 8 count | plausible: radial premix holes fed from the fuel plenum around the injector base | +-4 |
| `primary_dia` | 0.8 mm | plausible | +-0.3 |
| `micromix_holes` | 12 count | plausible: secondary jets in crossflow near the exit | +-6 |
| `micromix_dia` | 0.6 mm | plausible | +-0.2 |
| `gallery` | 1.5 mm | plausible: square annular gallery in the wall feeding the micromix jets | +-0.5 |
| `feed_dia` | 1.2 mm | plausible: axial passage from the base to the gallery (one dedicated secondary line per injector, S1) | +-0.4 |

## What the evidence pins down

- five injectors, each printed separately in IN625 on EOS M290 machines, mating surfaces machined (S1)
- cross pattern; nozzles 1-3 share the hole clocking, 4 and 5 are rotated 180 deg (S1)
- 27.4 mm pitch, about 23.5 mm injector face, about 15.9 mm exit, a bluff body at each center, a 99.5 mm dump plate with four bolts (S1 Fig. 1c, 1d and 7, measured)
- primary fuel upstream of a swirling section, secondary jets in crossflow near the exit; four primary lines share an internal fuel plenum, each injector has its own secondary line (S1)
- roughness 5-20 um supported and 40-80 um unsupported; effective areas within +-4 % (S1)

## Still guessed

- injector length and outside shape
- swirler design
- fuel-hole counts and sizes
- the micromix gallery and feed path
- **Plausible, not from evidence:** injector length 50 mm
- **Plausible, not from evidence:** eight 0.8 mm swirl vanes at 45 deg between the bluff-body rod and the bore
- **Plausible, not from evidence:** eight 0.8 mm primary holes through the wall upstream of the swirler
- **Plausible, not from evidence:** twelve 0.6 mm micromix jets 4 mm below the exit, fed by a 1.5 mm square gallery and one 1.2 mm axial passage from the base
- **Plausible, not from evidence:** a plain cylindrical outside (the machined seats on the dump plate and fuel plenum are not drawn)

## Model and FT-1

- Bounding box 78.3 × 78.3 × 50.0 mm, volume 64.1 cm³ (541.4 g in IN625 by handbook density; 171.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.3x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis z, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.3 (up axis z, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.266 (up axis z, height 50.0 mm)
- Fine features: smallest wall 0.33 mm at 0.3 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.6 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.18 mm at 0.3 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 9 x 21 x 14.5 mm segment of the center injector's exit wall with the micromix gallery, jets and feed passage, full size in the D40 circle

## Printing it on FT-1

Each injector is 50 mm long, taller than any FT-1 bed (15 mm), and the bluff-body rod is held only by the swirl vanes,
so a slice at the exit would leave it loose. Print a segment of the center injector's exit wall instead: it carries the
1.5 mm gallery, the 0.6 mm micromix jets and the 1.2 mm feed passage, the finest features here. IN625 is a nickel alloy
outside FT-1's first alloys.
