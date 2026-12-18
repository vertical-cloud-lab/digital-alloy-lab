# Toray Precision Inconel 718 pump casing with integral guide vanes (LPBF): reconstruction

Casing of a small centrifugal pump whose diffuser guide vanes are printed in the casing instead of being a separate multi-part assembly (S1, S2).

Catalog row `toray-in718-pump-casing-integrated-guide-vanes` in [`../catalog.md`](../catalog.md). Process LPBF (Inconel 718), material IN718. **Fidelity C**: size stated by Toray Precision (S3: ODphi150 mm, H50 mm) and four photos of this casing on Toray's page: the volute scroll, flat top ring with an eye, ring of about 22 thin diffuser vanes and a square-flanged tangential outlet are scaled from photo 2 using the stated 150 mm scroll diameter (385 px, 2.57 px/mm). Wall, inside of the scroll and vane leaning are estimated.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `toray-in718-pump-casing-integrated-guide-vanes.step` and `toray-in718-pump-casing-integrated-guide-vanes.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review of additive manufacturing in marine and offshore applications (Metals 16:596)](https://doi.org/10.3390/met16060596) (MDPI Metals, 2026-05) | CC BY 4.0 | Inconel 718 LPBF pump casing with guide vanes, about 150 mm x 50 mm, surface Ra 3.2 to 1.1 um |
| S2 | [Edison Scientific search summary (this repo)](../edison/propulsors-pumps-valves/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table row 14: replaces a multi-part casing and guide-vane assembly |
| S3 | [Trial case study: Pump casing (Metal 3D printers)](https://www.tpc.toray/en/technology/additive-print/add_002_012.html) (Toray Precision Co., Ltd., undated (accessed 2026-12)) | copyrighted, cited only | four photos (620 x 430 px) of the printed Inconel 718 casing: a volute scroll with a flat top ring, a vaned diffuser seen through the eye, and a square-flanged tangential outlet with four small holes; text: sample ODphi150 mm, H50 mm, diffuser pump casing with guide vanes |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Toray's photos (620 x 430 px, S3) show a volute casing. Scaled from the stated 150 mm scroll diameter (385 px silhouette in photo 2, 2.57 px/mm): a spiral scroll (radius 55 to 75 mm) 50 mm tall with rounded edges, a flat top ring (116 mm) with an 80 mm eye, 22 thin vanes between a hub disk and the eye, and a 36 mm tangential outlet pipe ending in a 50 mm rounded-square flange with four holes.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 150 mm | S3 (stated): sample size ODphi150 mm; in photo 2 (add_002_012_02.jpg) the scroll's silhouette is 385 px wide (x 205 to 590) = 150 mm, so 2.57 px/mm | stated |
| `H` | 50 mm | S3 (stated): H50 mm; check in photo 2: 56 mm from the top-face center to the lowest scroll edge at elevation about 32 deg (rounded edge, so the 50 mm holds) | stated |
| `wall` | 4 mm | est.: casing wall in LPBF Inconel 718 (not visible) | +-40 % |
| `r_min` | 55 mm | est.: scroll radius at the cutwater; the radius grows linearly to 75 mm over one turn (photo 2: the scroll widens toward the outlet) | +-8 mm |
| `top_od` | 116 mm | S3 photo 2, scaled: flat top ring outer ellipse 300 px / 2.57 px/mm | +-8 mm |
| `eye_d` | 80 mm | S3 photos 1 and 2, scaled: eye opening about 0.70 of the top ring OD (190/290 and 225/300 px) | +-8 mm |
| `hub_r` | 33 mm | S3 photo 3, scaled: inner disk (hub) radius, slightly inside the vane ring, about 0.41 of the eye diameter | +-5 mm |
| `r_vane_out` | 42 mm | S3 photo 3: vanes end just outside the eye edge, about 0.52 of the eye diameter | +-5 mm |
| `n_vane` | 22 count | S3 photo 3: about 14 vane gaps over the visible 220 deg arc, so about 22 around | +-4 |
| `vane_t` | 1.5 mm | S3 photo 3: thin vanes (about 1.5 mm, est.) | +-1 mm |
| `vane_ang` | 30 deg | S3 photos 2 and 3: vanes lean from radial | +-10 |
| `pipe_od` | 36 mm | S3 photo 2, scaled: outlet pipe about 92 px wide / 2.57 px/mm | +-5 mm |
| `pipe_id` | 28 mm | S3 photo 4: bore about 0.78 of the pipe's outside (est.) | +-4 mm |
| `flange_w` | 50 mm | S3 photo 2, scaled: square flange about 130 px / 2.57; capped at the stated 50 mm height | +-5 mm |
| `flange_t` | 7 mm | S3 photo 1, scaled: flange thickness about 18 px / 2.57 | +-2 mm |
| `pipe_len` | 78 mm | S3 photos 1 and 2, scaled: flange face about 30 mm beyond the scroll edge (scroll edge at y = 46 mm at the pipe axis), measured from the cutwater plane y = 0 | +-8 mm |
| `hole_d` | 3 mm | S3 photo 4: four small holes near the flange corners (est.) | +-1 mm |

## What the evidence pins down

- about 150 mm diameter by 50 mm; Inconel 718 by LPBF; the guide vanes are printed in one piece with the casing; surface Ra 3.2 to 1.1 um (S1, S3)
- form from Toray's photos: volute scroll, flat top ring with an eye, ring of diffuser vanes, tangential outlet with a square four-hole flange (S3)

## Still guessed

- inside of the scroll (wall, section)
- vane thickness and exact count
- the hub height
- **Plausible, not from evidence:** 4 mm casing wall
- **Plausible, not from evidence:** a linear spiral for the scroll (the true volute section is not visible)
- **Plausible, not from evidence:** vane thickness and lean
- **Plausible, not from evidence:** hub height

## Model and FT-1

- Bounding box 148.0 × 154.4 × 50.0 mm, volume 261.5 cm³ (2141.6 g in IN718 by handbook density; 698.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.22x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis z, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.193 (up axis z, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.112 (up axis z, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole casing at 0.25x fits D40; a full-size 11 mm sector slice through three vanes (about 70 x 50 mm; T3's depth limit is 47 mm) at 0.9x fits T3

## Printing it on FT-1

The casing is 150 mm across and 50 mm tall. Print it at about 0.22x on T3 or 0.19x on D40 (the 2.5 mm vanes become about 0.5 mm), or print only an 11 mm slice of the vane ring at full size on T3 to test thin Inconel vanes.

## Notes

S2 says it replaces a multi-part casing and guide-vane assembly. Photo 1 shows the maker's name embossed on the outlet pipe.
