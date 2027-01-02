# Spinal Elements Lucent 3D lumbar cage, 10 x 32 mm, 10 mm, 5 deg typical size (AM Ti-6Al-4V ELI, K203254): reconstruction

Placed in a lumbar disc space (L2-S1) from behind or the side, it restores disc height and lordosis and holds bone graft while the two vertebrae fuse; supplemental fixation (pedicle screws and rods) carries most of the load.

Catalog row `spinal-elements-lucent-3d` in [`../catalog.md`](../catalog.md). Process powder bed fusion (S1: additive, ASTM F3001 material; laser or electron beam not named), material Ti-6Al-4V ELI. **Fidelity D**: S1 gives only the shape ('generally box-shaped with various holes'); the size is a Lucent-family GUDID size (S2) not confirmed for the 3D version, so this is a typical part of its class

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `spinal-elements-lucent-3d.step`, `spinal-elements-lucent-3d.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Lucent 3D Spinal System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K203254.pdf) (US FDA, 2021-03-26) | US-gov public record | box-shaped cage with holes for graft, L2-S1, Ti-6Al-4V ELI per ASTM F3001 (additive) |
| S2 | [GUDID, Spinal Elements LUCENT devices](https://api.fda.gov/device/udi.json?search=brand_name:Lucent+AND+company_name:Spinal&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | Lucent-family footprints 10 x 22 to 22 x 50 mm; the 10 x 32 mm, 10 mm, 5 deg size (family, not confirmed for the 3D version) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Rounded box extruded and cut by the lordotic wedge (medlib.interbody_cage), then the graft window, side windows, teeth and inserter hole are cut.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `L` | 32 mm | S2 GUDID, a Lucent-family length (not confirmed for Lucent 3D); typical size | +-4 |
| `W` | 10 mm | S2 GUDID, a Lucent-family width (not confirmed for Lucent 3D) | +-2 |
| `H` | 10 mm | S2 GUDID, a Lucent-family height, taken as the taller (anterior) end (est.) | +-2 |
| `lordosis` | 5 deg | S2 GUDID, a Lucent-family lordosis (not confirmed for Lucent 3D) | +-1 |
| `corner_r` | 2 mm | est.: rounded box corners | +-1 |
| `window_l` | 15 mm | est.: central graft window | +-4 |
| `window_w` | 4.8 mm | est. | +-1 |
| `side_window_l` | 5 mm | est.: two lateral windows per side ('various holes', S1) | +-2 |
| `side_window_h` | 3.6 mm | est. | +-1 |
| `tooth_pitch` | 1.5 mm | est.: endplate teeth | +-0.4 |
| `tooth_depth` | 0.6 mm | est. | +-0.2 |
| `inserter_d` | 4 mm | est.: threaded inserter hole at the trailing end | +-0.5 |

## What the evidence pins down

- box-shaped lumbar cage with graft holes (S1)
- Lucent-family size range (S2)

## Still guessed

- which sizes the 3D version is made in
- window layout
- teeth
- any porous regions
- **Plausible, not from evidence:** central graft window
- **Plausible, not from evidence:** two lateral windows per side
- **Plausible, not from evidence:** endplate teeth
- **Plausible, not from evidence:** inserter hole
- **Plausible, not from evidence:** the cage is drawn solid; any internal lattice is not published

## Model and FT-1

- Bounding box 32.0 × 10.0 × 10.0 mm, volume 1.7 cm³ (7.5 g in Ti-6Al-4V ELI by handbook density; 4.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis y, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.1 (up axis z, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.637 (up axis z, height 10.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size (T3 plate, lying flat). Print the whole cage.

## Regulatory route

- Regulator: FDA 510(k) K203254 (2021-03-26)
