# US HEMTT A4 truck tie-down bow shackle, cold-spray printed in Al 6061 at Project Convergence 2022: reconstruction

Tie-down and recovery shackle of the US Army's HEMTT A4 heavy truck: links a tie-down or tow point to a chain, strap or tow bar. Printed at Project Convergence 2022 as one of the parts used to recover damaged, immobile vehicles (S1).

Catalog row `spee3d-pc22-hemtt-tie-down-bow-shackle` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D WarpSPEE3D), heat treated and machined, material Al 6061. **Fidelity C**: shape read from SPEE3D's photo of the finished shackle (S1); the outer width is scaled from the standard 6 ft folding table in S1's parts photo (+-15 %) and the section is sized to the stated 3 kg print weight. The pin (not printed, not shown) is left out.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`part.yaml`](part.yaml), [`render.png`](render.png). `spee3d-pc22-hemtt-tie-down-bow-shackle.step` and `spee3d-pc22-hemtt-tie-down-bow-shackle.stl` are in the release zip, not in git ([STEP and STL files](../README.md#step-and-stl-files)). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [SPEE3D chosen by the British Army for the US Army's Project Convergence exercise](https://www.spee3d.com/spee3d-chosen-by-the-british-army-for-the-us-armys-project-convergence-exercise/) (SPEE3D, 2022-11) | copyrighted, cited only (photos kept out of the repo) | caption 'Aluminium 6061 US HEMTT A4 Truck Tie Down Bow Shackle. Print time: 2.5 hours. Print weight: 3kg/6.6lbs.'; photo of the finished shackle (a bow of oval section, two flattened eyes with machined pin bores); the parts-table photo (the shackle on a 6 ft folding table, used for scale); towing eye and shackle together printed in 8 hours, then heat treated and machined on site |
| S2 | [Additive manufacturing technology demonstrated at US Army Project Convergence exercise](https://www.defenseadvancement.com/news/additive-manufacturing-technology-demonstrated-at-us-army-project-convergence-exercise/) (Defense Advancement, 2022-11) | copyrighted, cited only | second account of the same parts |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's photo of the finished shackle shows a round bow of flattened oval section, two straight legs and two
   flattened eyes with machined pin bores.
2. S1's parts-table photo gives the outer width (about 215 mm) from the 6 ft folding table it lies on.
3. The bow section (48 x 42 mm) is sized so the volume matches the stated 3 kg in Al 6061 (1110 cm3).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `outer_w` | 215 mm | S1 parts-table photo: the shackle is about 120 px wide at the table's front edge (1.8 mm/px from a standard 6 ft table) | +-15 % |
| `body_w` | 48 mm | sized so the volume matches the stated 3 kg print weight in Al 6061 (1110 cm3); S1 shows the bow about 0.22 of the outer width across | +-20 % |
| `body_h` | 42 mm | S1, the bow's section is a flattened oval, about 0.88 as deep as it is wide | +-20 % |
| `leg_len` | 120 mm | S1, the straight legs run about 0.56 of the outer width from the bow to the eye centers | +-20 % |
| `eye_d` | 70 mm | S1, the eyes are flattened bosses about 1.45x the bow width | +-20 % |
| `eye_t` | 40 mm | S1, the eyes are slightly thinner than the bow (est. 0.95 of its depth) | +-20 % |
| `pin_bore` | 30 mm | S1, machined pin bores about 0.43 of the eye boss | +-15 % |

## What the evidence pins down

- a bow shackle: a round bow, two straight legs and two eyes with machined pin bores (S1)
- aluminum 6061, 3 kg as printed in 2.5 hours, then heat treated and machined (S1)

## Still guessed

- the section and eye sizes (scaled to the mass)
- the pin size, which must match the truck's tie-down
- **Plausible, not from evidence:** an elliptical bow section of constant size
- **Plausible, not from evidence:** flat cylindrical eye bosses

## Model and FT-1

- Bounding box 262.2 × 237.0 × 42.0 mm, volume 943.6 cm³ (2547.8 g in Al 6061 by handbook density; 2519.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.199x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.199 (up axis z, height 42.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.12 (up axis z, height 42.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0697 (up axis z, height 42.0 mm)
- Fine features: none flagged
- Full-size section that fits: one eye with its pin bore and the start of the leg: about 90 x 70 x 40 mm, sliced to 11 mm on T3

## Printing it on FT-1

At about 270 x 215 x 42 mm the shackle needs about 0.17-0.2x to fit FT-1 whole. The useful full-size piece is an
eye with its machined bore, sliced to FT-1's 11 or 15 mm build heights. A load-bearing shackle in cold-sprayed
aluminum is a field expedient; an LPBF copy in AlSi10Mg tests geometry only.
