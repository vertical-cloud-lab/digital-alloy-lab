# UK Warrior IFV front towing eye, cold-spray printed in Al 6061 at Project Convergence 2022: reconstruction

Front towing eye of the British Army's Warrior infantry fighting vehicle: bolted to the hull front, it takes the tow bar or shackle used to recover a damaged, immobile vehicle. Printed with the HEMTT shackle in a combined 8 hours at Project Convergence 2022, then heat treated and machined on site (S1).

Catalog row `spee3d-pc22-warrior-front-towing-eye` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), heat treated and machined, material Al 6061. **Fidelity D**: shape and proportions read from SPEE3D's photo of the machined part (S1): a base plate with counterbored holes along its long edges and a central lug with a sloped front and a machined pin bore. No dimension is published; the size is set so the as-printed volume matches the stated 6 kg print weight with a 20 % allowance, and the gloves beside the as-sprayed part bound it to under about 320 mm (+-25 %).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `spee3d-pc22-warrior-front-towing-eye.step` and `spee3d-pc22-warrior-front-towing-eye.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SPEE3D chosen by the British Army for the US Army's Project Convergence exercise](https://www.spee3d.com/spee3d-chosen-by-the-british-army-for-the-us-armys-project-convergence-exercise/) (SPEE3D, 2022-11) | copyrighted, cited only (photos kept out of the repo) | captions 'Aluminium 6061 UK Warrior IFV Front Towing Eye. Print time: 5 hours. Print weight: 6kg/13.2lbs.' and '... newly printed from WarpSPEE3D while at Project Convergence, Fort Irwin'; photo of the machined part (base plate with a row of four counterbored holes along each long edge, a central lug with a sloped front and a machined pin bore); photo of the as-sprayed part beside a pair of work gloves; towing eye and shackle together printed in 8 hours, then heat treated and machined on site |
| S2 | [Additive manufacturing technology demonstrated at US Army Project Convergence exercise](https://www.defenseadvancement.com/news/additive-manufacturing-technology-demonstrated-at-us-army-project-convergence-exercise/) (Defense Advancement, 2022-11) | copyrighted, cited only | second account of the same parts |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's machined-part photo gives the proportions as ratios of the base length: base width 0.62, plate thickness
   0.09, lug thickness 0.34, lug height 0.50, pin bore 0.17; four counterbored holes along the visible long edge.
2. The size is set so the as-printed volume (about 20 % over the machined volume) matches the stated 6 kg print
   weight in Al 6061 (2220 cm3) with about 20 % allowance: a 280 mm base. The gloves beside the as-sprayed part in
   S1 suggest up to about 320 mm.
3. The lug rises from the front edge on a slope to a rounded top carrying the bore near the back, as in S1.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 280 mm | sized so the as-printed volume matches the stated 6 kg in Al 6061 (2220 cm3) with a machining allowance of about 20 % (the as-sprayed part in S1 is visibly oversize); the gloves beside it give up to about 320 mm — sets the scale; every other length is a ratio read from S1's machined-part photo | +-25 % |
| `base_w` | 173.6 mm | S1 machined photo, base width about 0.62 of its length | +-15 % |
| `base_t` | 25.2 mm | S1 machined photo, base plate thickness about 0.09 of its length | +-25 % |
| `lug_t` | 95.2 mm | S1, lug thickness (measured along the bore axis, parallel to the hole rows) about 0.34 of the base length | +-20 % |
| `lug_h` | 140 mm | S1, lug top about 0.50 of the base length above the base's underside | +-20 % |
| `lug_len` | 121 mm | S1, the lug runs front to back from just behind the front hole row to the back edge (about 0.7 of the base width), sloping up from its toe | +-20 % |
| `bore` | 47.6 mm | S1, machined pin bore about 0.17 of the base length (about 0.5 of the lug thickness) | +-20 % |
| `bolt_d` | 17 mm | S1, four holes along each long edge about 0.068 of the base length (M16 clearance, est.) | +-3 mm |
| `cbore_d` | 28 mm | S1, the holes are counterbored (counterbore about 1.6x the hole) | +-5 mm |
| `corner_r` | 18 mm | S1, rounded base corners (radius est.) | +-8 mm |

## What the evidence pins down

- the topology: bolt-on base plate and a single central towing lug with a transverse pin bore (S1)
- aluminum 6061, 6 kg as printed in 5 hours, heat treated and machined on site (S1)

## Still guessed

- absolute size (scaled to the print weight)
- hole count and pitch on the far edge
- the bore diameter, which must take the tow pin or shackle
- **Plausible, not from evidence:** the two back-corner holes (S1's as-sprayed photo shows one at a back corner; the machined photo shows only the front row of four)
- **Plausible, not from evidence:** the lug's exact side profile
- **Plausible, not from evidence:** counterbore depth

## Model and FT-1

- Bounding box 280.0 × 173.6 × 140.0 mm, volume 1875.0 cm³ (5062.4 g in Al 6061 by handbook density; 5006.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.107x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0786 (up axis z, height 140.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.107 (up axis z, height 140.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.074 (up axis y, height 173.6 mm)
- Fine features: none flagged
- Full-size section that fits: the lug top with the pin bore: an 11 mm slice about 95 x 60 mm across the bore, flat on the T3 plate

## Printing it on FT-1

At about 280 x 174 x 140 mm the towing eye needs about 0.1x to fit FT-1's beds whole. Useful pieces: the lug's
top with the pin bore at full size, sliced to 11 mm builds, or a 0.3-0.35x whole eye on the D40 plate (15 mm build
height limits it). The real part is cold-sprayed Al 6061; AlSi10Mg is the LPBF stand-in.
