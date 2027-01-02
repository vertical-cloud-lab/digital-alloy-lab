# Thin-walled cladding burst-test tube (LPBF 316L, TCR program; 9.525 mm OD x 0.254 mm wall x 150 mm, thinnest of five variants): reconstruction

LOCA-type burst-test specimen for printed 316L thin-walled cladding in the Transformational Challenge Reactor (TCR) program [S1]

Catalog row `ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes` in [`../catalog.md`](../catalog.md). Process LPBF (Concept Laser M2), material 316L. **Fidelity B**: The tube is fully set by three stated numbers. S1 Table 6 gives the OD and wall thickness of every tube, and S1 Sec. 3.5.4 says all tubes were ~150 mm long. A plain tube has no other features. Only the length carries a tilde (~150 mm, +-5 mm assumed).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes.step`](ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes.step), [`ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes.stl`](ornl-tcr-lpbf-316l-thin-wall-fuel-clad-burst-tubes.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Handbook of Advanced Manufactured Material Properties from TCR Structure Builds at ORNL - FY 2019 (ORNL/TM-2019/1328, milestone M3CT-19OR06090121)](https://doi.org/10.2172/1817605) (Oak Ridge National Laboratory, Transformational Challenge Reactor (TCR) program, 2019-09-20) | US-gov public domain | Table 1 builds (thin-walled tube builds 20190502, 20190507, 20190508 on a Concept Laser M2, no post-processing); Table 2 powder composition; Fig. 3b photo of build 20190502 with the tube array standing on the plate; Sec. 3.5.4 burst test method (~150 mm tubes, zirconia rods, LOCA furnace module, 5 C/s to 1,200 C); Table 6 OD and wall of all 20 tubes; Fig. 22 CT of the pause defect; Fig. 23 LOCA profile of sample 8L12; Fig. 24 burst temperature vs hoop stress; Fig. 25 post-burst photos |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S1 Table 6 lists all 20 burst tubes, from builds 20190502 and 20190508 on both lasers of the Concept Laser M2, in five OD/wall combinations: 12.7 x 0.508, 12.7 x 0.381, 9.525 x 0.508, 9.525 x 0.381 and 9.525 x 0.254 mm. All are ~150 mm long (S1 Sec. 3.5.4). The model is the thinnest variant, 9.525 mm OD x 0.254 mm wall (samples 2L15, 2L25, 8L15, 8L25), as a plain tube along Z, the build direction in the S1 Fig. 3b photo. The others differ only in OD and wall. The zirconia rod and fittings used in the test are not part of the printed article and are not modeled.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tube_length` | 150 mm | S1 Sec. 3.5.4 (stated 'All tubes were ~150 mm long') — tube length | +-5 |
| `tube_od` | 9.525 mm | S1 Table 6 (stated; samples 2L15, 2L25, 8L15, 8L25) — tube OD (modeled, thinnest variant) | +-0.05 |
| `wall_thickness` | 0.254 mm | S1 Table 6 (stated) — wall thickness (modeled, thinnest variant) | +-0.03 |
| `tube_od_large` | 12.7 mm | S1 Table 6 (stated) — tube OD (large variant) | +-0.05 |
| `wall_thick` | 0.508 mm | S1 Table 6 (stated) — wall thickness (thick variant) | +-0.03 |
| `wall_middle` | 0.381 mm | S1 Table 6 (stated) — wall thickness (middle variant) | +-0.03 |
| `number_of_tubes_tested` | 20 count | S1 Table 6 (stated) — number of tubes tested | 0 |

## What the evidence pins down

- OD 9.525 mm and wall 0.254 mm of the modeled variant, and the other four OD/wall combinations (S1 Table 6)
- length ~150 mm (S1 Sec. 3.5.4)
- plain tube built standing on the plate and cut off it (S1 Fig. 3b, Sec. 3.5.4)

## Still guessed

- exact length of each tube (stated as ~150 mm)
- as-built surface roughness and the local wall thinning at the pause defect of build 20190502 (not modeled)

## Model and FT-1

- Bounding box 9.5 × 9.5 × 150.0 mm, volume 1.1 cm³ (8.8 g in 316L by handbook density; 3.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.75x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.75 (up axis y, height 9.52 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.238 (up axis y, height 9.52 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.138 (up axis y, height 9.52 mm)
- Fine features: smallest wall 0.254 mm full size: near FT-1's resolution (< 0.4 mm, est.); smallest wall 0.191 mm at 0.75 scale: BELOW FT-1's resolution (< 0.2 mm, est.)
- Full-size section that fits: full-size 15 mm tall rings of the five OD/wall variants (9.525 and 12.7 mm OD, 0.254-0.508 mm walls) standing on the D40 plate

## Printing it on FT-1

The 150 mm tube does not fit FT-1 at full length: lying diagonally on T3 it fits only at 0.75x, and that would thin the 0.254 mm wall to 0.19 mm, below FT-1's resolution. Print full-size short sections instead: 15 mm tall rings standing vertical, as the originals were built. One 9.525 mm ring fits the D25 plate. The five OD/wall variants fit together on the D40 plate (two 12.7 mm and three 9.525 mm rings around the center). The 0.254 mm wall is about three 76 um laser spots wide, near FT-1's resolution, so it tests the thinnest wall FT-1 can close. The 0.381 and 0.508 mm walls are the comparison.
