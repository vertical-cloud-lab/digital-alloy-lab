# Scaled spent-fuel canister with integrated basket (WAAM 316L test unit): reconstruction

Confinement canister with a built-in fuel basket, printed in one piece so it has no long seam or girth welds whose residual stresses drive chloride-induced stress corrosion cracking; drop- and puncture-tested as a transport test unit [S1]

Catalog row `ornl-waam-316l-spent-fuel-canister-with-integrated-basket` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), material 316L. **Fidelity C**: Length (36 in) and diameter (17.25 in) are stated (S1) and the mass (837 lb) too (S2); the basket layout is read from the photo of the print (S1 Fig. 11), and one wall thickness for shell, basket and bottom is solved from the stated mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ornl-waam-316l-spent-fuel-canister-with-integrated-basket.step`](ornl-waam-316l-spent-fuel-canister-with-integrated-basket.step), [`ornl-waam-316l-spent-fuel-canister-with-integrated-basket.stl`](ornl-waam-316l-spent-fuel-canister-with-integrated-basket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Recent Radioactive Material Package Testing Experiences at Oak Ridge National Laboratory (PATRAM 2022 proceedings, held June 11-15, 2023)](https://www.osti.gov/servlets/purl/1986211) (Oak Ridge National Laboratory, 2023-06) | US-gov public domain | Sec. on AM canister: 316L WAAM canister 36 in long x 17.25 in diameter with integrated basket; Fig. 10 test unit design; Fig. 11 WAAM print; Fig. 13 post-test damage; NCT 1.2 m drop, HAC 9 m drop, HAC 1 m puncture; HandyScan 3D scans |
| S2 | [Four ways 3D-printing innovations are fueling the future of nuclear energy](https://www.ornl.gov/news/four-ways-3d-printing-innovations-are-fueling-future-nuclear-energy/) (Oak Ridge National Laboratory (news feature), 2025-07-23) | US-gov public domain | 837-pound stainless steel canister printed on the MedUSA metal AM platform at the MDF; drop and puncture tested |
| S3 | [Additive manufacturing and regulatory testing of canisters for spent nuclear fuel management (ORNL publication record)](https://www.ornl.gov/publication/additive-manufacturing-and-regulatory-testing-canisters-spent-nuclear-fuel-management) (Oak Ridge National Laboratory, 2023) | copyrighted, cited only | canister designs printed by WAAM with 316L welding wire; one design subjected to penetration, free drop and puncture tests per 10 CFR 71.71 and 71.73 (abstract) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Cylinder of the stated length and diameter with a closed bottom and an open top. The basket is the 4 x 4 grid seen in the photo of the print (S1 Fig. 11): three walls each way, clipped to the shell bore and fused to it. One thickness (15 mm) for shell, basket walls and bottom brings the volume to 48.5 x 10^6 mm3, about 385 kg at 7.95 g/cm3, against the stated 380 kg.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `overall_length` | 914.4 mm | S1 (stated 36 in) — overall length | +-5 (as-printed WAAM surface) |
| `outer_diameter` | 438.2 mm | S1 (stated 17.25 in) — outer diameter | +-5 |
| `mass` | 380 kg | S2 (stated 837 lb) — mass | +-5 |
| `shell_wall_thickness` | 15 mm | est.: 380 kg total split between shell, basket and ends; a 438 mm x 914 mm shell at 12 mm is ~120 kg, leaving the rest for basket and ends; check S1 Fig. 10; refined: S1 Fig. 11 shows basket walls about as thick as the shell, and one 15 mm thickness for shell, basket walls and bottom brings the model to the stated 380 kg (S2) within 2 % — shell wall thickness | +-3 |
| `basket_cells_across` | 4 count | S1 Fig. 11 (photo of the WAAM print from above): three walls each way inside the shell, a 4 x 4 grid clipped by the circle; the design rendering of S1 Fig. 10 shows a finer grid — basket cells across the diameter | +-0 |
| `bottom_t` | 15 mm | est.: closed bottom, same thickness as the walls (the lid is not described in S1) — bottom thickness | +-5 |

## What the evidence pins down

- 36 in (914 mm) long, 17.25 in (438 mm) diameter (S1, stated)
- 837 lb (380 kg) (S2, stated); the model lands within 1.5 %
- integrated square-cell basket printed with the shell in one piece (S1 sec. on AM canisters, Fig. 10-11)
- 316L welding wire, WAAM at the ORNL MDF (S1, S3)

## Still guessed

- wall and bottom thicknesses (+-3 mm)
- lid and closure (not described)
- whether the basket count of the print (4 x 4) or the finer grid of the design rendering (S1 Fig. 10) was intended for a full-size canister
- **Plausible, not from evidence:** closed 15 mm bottom (the print may instead have stood on a separate base plate)
- **Plausible, not from evidence:** one uniform 15 mm thickness for shell and basket walls, solved from the 380 kg mass
- **Plausible, not from evidence:** smooth surfaces: the WAAM bead texture is not modeled

## Model and FT-1

- Bounding box 437.9 × 438.1 × 914.4 mm, volume 48458.3 cm³ (385243.5 g in 316L by handbook density; 129383.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0343x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0251 (up axis x, height 437.93 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0343 (up axis x, height 437.93 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0205 (up axis y, height 438.06 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 35 mm patch where a basket wall meets the shell (a tee of two 15 mm walls), 15 mm tall, on the D40 plate

## Printing it on FT-1

The 438 x 914 mm canister is a WAAM part far beyond FT-1; even 0.1x makes the walls 1.5 mm. The useful FT-1 print is a full-size patch: a 35 mm piece where a basket wall meets the shell (a tee of two 15 mm walls), printed 15 mm tall on D40, to compare LPBF and WAAM microstructure at the same wall size.
