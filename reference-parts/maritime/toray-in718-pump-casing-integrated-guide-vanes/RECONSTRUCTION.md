# Toray Precision Inconel 718 pump casing with integral guide vanes (LPBF): reconstruction

Casing of a small centrifugal pump whose diffuser guide vanes are printed in the casing instead of being a separate multi-part assembly (S1, S2).

Catalog row `toray-in718-pump-casing-integrated-guide-vanes` in [`../catalog.md`](../catalog.md). Process LPBF (Inconel 718), material IN718. **Fidelity D**: only the envelope is stated (S1: about 150 mm diameter x 50 mm, IN718, LPBF); the vanes, eye and outlet are a plausible diffuser casing, so grade D under the aerospace rules (a stated envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `toray-in718-pump-casing-integrated-guide-vanes.step` and `toray-in718-pump-casing-integrated-guide-vanes.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Review of additive manufacturing in marine and offshore applications (Metals 16:596)](https://doi.org/10.3390/met16060596) (MDPI Metals, 2026-05) | CC BY 4.0 | Inconel 718 LPBF pump casing with guide vanes, about 150 mm x 50 mm, surface Ra 3.2 to 1.1 um |
| S2 | [Edison Scientific search summary (this repo)](edison/propulsors-pumps-valves/answer.md) (Edison Scientific, 2026-12-17) | search summary (this repo) | table row 14: replaces a multi-part casing and guide-vane assembly |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A 150 x 50 mm drum (4 mm wall) with a vane ring of nine leaning plates, a shaft hub, a cover eye and a lateral outlet bore. Only the envelope is published (S1).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 150 mm | S1 text: about 150 mm diameter | stated |
| `H` | 50 mm | S1 text: 50 mm | stated |
| `wall` | 4 mm | est.: casing wall in LPBF Inconel 718 | +-40 % |
| `eye_d` | 44 mm | est.: suction eye in the cover (about 0.3 of the casing diameter) | +-30 % |
| `shaft_d` | 18 mm | est.: shaft hole in the back plate | +-30 % |
| `n_vane` | 9 count | est.: guide vanes in the diffuser ring | +-3 |
| `vane_t` | 2.5 mm | est.: guide vane thickness | +-40 % |
| `r_in` | 34 mm | est.: inner radius of the vane ring (leaves room for a 60 mm impeller) | +-20 % |
| `vane_ang` | 22 deg | est.: vane lean from radial, in the flow direction | +-10 |
| `out_d` | 22 mm | est.: outlet bore, tangential, on the +X side | +-30 % |

## What the evidence pins down

- about 150 mm diameter by 50 mm; Inconel 718 by LPBF; the guide vanes are printed in one piece with the casing; surface Ra 3.2 to 1.1 um (S1)

## Still guessed

- vane count, shape and thickness
- wall thickness
- outlet position and size
- **Plausible, not from evidence:** nine straight guide vanes leaning 22 deg from radial
- **Plausible, not from evidence:** 4 mm casing wall
- **Plausible, not from evidence:** 44 mm cover eye, 18 mm shaft hole, one 22 mm outlet
- **Plausible, not from evidence:** the impeller is not part of this casing and is not drawn

## Model and FT-1

- Bounding box 150.0 × 150.0 × 50.0 mm, volume 255.2 cm³ (2089.8 g in IN718 by handbook density; 681.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.239x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.22 (up axis z, height 50.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.239 (up axis z, height 50.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.139 (up axis z, height 50.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole casing at 0.25x fits D40; a full-size 11 mm sector slice through three vanes (about 70 x 50 mm; T3's depth limit is 47 mm) at 0.9x fits T3

## Printing it on FT-1

The casing is 150 mm across and 50 mm tall. Print it at 0.25x on D40 (the 2.5 mm vanes become 0.6 mm), or print only an 11 mm slice of the vane ring at full size on T3 to test thin Inconel vanes.

## Notes

S2 says it replaces a multi-part casing and guide-vane assembly.
