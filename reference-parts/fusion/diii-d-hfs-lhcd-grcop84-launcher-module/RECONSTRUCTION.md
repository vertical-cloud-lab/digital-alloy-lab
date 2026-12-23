# DIII-D high-field-side LHCD launcher: grill end of one LPBF GRCop-84 coupler module (24 apertures): reconstruction

Phased-array waveguide grill launching 4.6 GHz lower hybrid waves from DIII-D's high-field side for off-axis current drive.

Catalog row `diii-d-hfs-lhcd-grcop84-launcher-module` in [`../catalog.md`](../catalog.md). Process LPBF, material GRCop-84. **Fidelity C**: aperture size, the 6 x 4 split, the 0.5 mm walls and two-wall septa are stated (S1-S3) and the pitch follows from S3's phasing equation; the depth is estimated and only the grill end of the module is modeled.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `diii-d-hfs-lhcd-grcop84-launcher-module.step` and `diii-d-hfs-lhcd-grcop84-launcher-module.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [DIII-D High Field Side Lower Hybrid Current Drive Experiment Overview (EPJ Web Conf. 346, 02023)](https://doi.org/10.1051/epjconf/202634602023) (MIT Plasma Science and Fusion Center, General Atomics, 2026) | CC BY 4.0 | 8 modules at the midplane, six 4-way splitters each; launcher, floor and center-post waveguides AM GRCop-84; tri-junction 0.5 mm wall, S-bend 1.5 mm wall; septa are two 0.5 mm walls; 45 of 192 apertures melted by NB shine-through in FY2024; module about 4.5 cm wide ('half a launcher module or 2.25 cm') |
| S2 | [Design, Manufacturing, and Installation of DIII-D Lower Hybrid Current Drive Outer Wall Waveguides and Expandable Vacuum Interface (EPJ Web Conf. 346, 03018)](https://doi.org/10.1051/epjconf/202634603018) (MIT Plasma Science and Fusion Center, 2026) | CC BY 4.0 | modules built from thin-walled (~0.5 mm) waveguide sections pulse-laser welded together; 44 weld joints per module; low-cycle fatigue of the laser welds is the leading leak cause |
| S3 | [A high field side multijunction launcher with aperture impedance matching for lower hybrid current drive in DIII-D advanced tokamak plasmas (Nucl. Fusion 59 (2019) 096003; accepted manuscript)](https://doi.org/10.1088/1741-4326/ab22c8) (MIT Plasma Science and Fusion Center, General Atomics, 2019) | CC BY-NC-ND 4.0 (accepted manuscript), cited only | 6-way toroidal by 4-way poloidal split per module; 5 mm aperture design chosen; aperture height of a WR-187 guide (47.56 mm); radial build restricted to 75 mm; 1 mm recess behind graphite limiter guides; n|| = 2.7 |
| S4 | [Fracture characteristics and heat treatment of laser powder bed fusion additively manufactured GRCop-84 copper (Mater. Sci. Eng. A 2021, 141690; accepted manuscript)](https://www.osti.gov/servlets/purl/1977462) (MIT Plasma Science and Fusion Center, 2021) | accepted manuscript, cited only | LPBF on a Concept Laser M2; build plates of LPBF poloidal RF power dividers and phase shifters (fig. 1) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rectangular block, 6 x 4 apertures of 5 x 47.56 mm at a 6.0 mm toroidal pitch, with 0.5 mm outer walls and 1.0 mm septa (two 0.5 mm walls in the installed modules), run straight through the modeled 50 mm depth. The printed traveling-wave splitters and phase shifters behind the grill are left out.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ap_w` | 5 mm | S3: 'A 5mm aperture design ... is chosen' (toroidal width) | +-0 |
| `ap_h` | 47.56 mm | S3: aperture height of a WR-187 waveguide, 47.56 mm (poloidal) | +-0 |
| `n_tor` | 6 count | S1, S3: six-way toroidal split per module | +-0 |
| `n_pol` | 4 count | S1, S3: four-way poloidal split per module | +-0 |
| `wall` | 0.5 mm | S1, S2: thin walls about 0.5 mm (outer walls of the module) | +-0.1 |
| `septum` | 1 mm | S1: septa formed by two 0.5 mm walls; S3 eq. (1) with 90-degree phasing, n|| = 2.7 and 4.6 GHz gives a 6.0 mm aperture pitch, so 1.0 mm septa | +-0.1 |
| `row_septum` | 1 mm | est.: poloidal septa taken as two 0.5 mm walls too | +-1 |
| `depth` | 50 mm | est.: modeled grill depth; S3 limits the launcher's radial build to 75 mm | +-15 |

## What the evidence pins down

- 24 apertures per module, 5 x 47.56 mm, 6 toroidal by 4 poloidal (S1, S3)
- about 0.5 mm walls, septa of two 0.5 mm walls, 44 laser weld joints per module (S1, S2)
- LPBF GRCop-84 on a Concept Laser M2 (S4); 1 mm TZM noses brazed to the apertures (not modeled)

## Still guessed

- the splitter internals (stubs 6 mm, irises 4 mm in S3), vacuum windows, phase shifters, bi- and tri-junctions and the S-bend behind the grill
- the module's mounting to the center post
- **Plausible, not from evidence:** the 50 mm grill depth
- **Plausible, not from evidence:** the poloidal septa
- **Plausible, not from evidence:** straight aperture guides through the whole depth (the real ones turn into traveling-wave splitters behind the face)

## Model and FT-1

- Bounding box 194.2 × 36.0 × 50.0 mm, volume 64.3 cm³ (566.2 g in GRCop-84 by handbook density; 171.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.306x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.306 (up axis y, height 36.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.181 (up axis z, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.105 (up axis z, height 50.0 mm)
- Fine features: smallest wall 0.153 mm at 0.306 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: two rows of apertures, 11 mm deep from the face (about 98 x 36 x 11 mm)

## Printing it on FT-1

The grill is 194 x 36 mm: print a full-size 11 mm deep slice of two rows (about 98 x 36 x 11 mm) on T3 to test 0.5 mm walls and 1 mm septa over 47.6 mm tall slots.
