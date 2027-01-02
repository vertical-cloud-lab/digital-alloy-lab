# Titanium variable ballast tank for ISE's Arctic Explorer AUV, made by EBAM (Sciaky): reconstruction

Variable ballast tank of an autonomous underwater vehicle: seawater pumped in and out trims buoyancy so the vehicle can rest on the seabed or hold itself under the ice (S1, S2).

Catalog row `ise-arctic-explorer-auv-titanium-variable-ballast-tank-ebam` in [`../catalog.md`](../catalog.md). Process EBAM (electron beam wire-fed DED, Sciaky), then machined (S1), material Ti-6Al-4V. **Fidelity D**: Sciaky's photo (S1) shows the form, but no dimension of the tank is published; the size is set from the vehicle's 0.74 m hull (S2) and is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ise-arctic-explorer-auv-titanium-variable-ballast-tank-ebam.step` and `ise-arctic-explorer-auv-titanium-variable-ballast-tank-ebam.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Sciaky 3D prints a titanium variable ballast tank for submarine manufacturer](https://www.sciaky.com/news/press-releases/sciaky-3d-prints-a-titanium-variable-ballast-tank-for-submarine-manufacturer) (Sciaky, Inc. (press release), 2017-01-31) | copyrighted, cited only | titanium VB tank made by EBAM for ISE's Arctic Explorer AUV class; 16 weeks cut to 8; passed the same qualification testing as the forged tank; to be installed on a new Arctic Explorer for the University of Tasmania (spring 2017); vehicle over 7 m long and over 2,000 kg; photo of the tank (no scale) |
| S2 | [Explorer AUV data sheet 2024](https://ise.bc.ca/wp-content/uploads/2017/12/Explorer_AUV_DataSheet_2024.pdf) (International Submarine Engineering, 2024) | copyrighted, cited only | hull diameter 0.74 m; variable ballast listed for under-ice operation |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A revolved shell: a machined lower body with a shallow domed bottom, a band at the equator left as deposited (slightly proud), a machined cone up to a top boss with a port. Proportions follow Sciaky's photo (S1); the overall size is an estimate. The black frame in the photo is not part of the printed tank.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 400 mm | est.: overall diameter; the tank sits inside a 0.74 m hull (S2) with the frame and other gear; the photo (S1) gives no scale | +-100 mm |
| `H` | 380 mm | est.: overall height, 0.95 x the diameter from the photo's proportions (S1) | +-120 mm |
| `boss_d` | 108 mm | S1 photo proportion: top boss 0.27 x the diameter (scale est.) | +-40 mm |
| `boss_h` | 45 mm | S1 photo proportion: boss height 0.11 x the diameter (scale est.) | +-20 mm |
| `cone_top_d` | 180 mm | S1 photo proportion: cone top 0.45 x the diameter (scale est.) | +-60 mm |
| `cone_h` | 100 mm | S1 photo proportion: machined cone 0.25 x the diameter (scale est.) | +-40 mm |
| `band_h` | 88 mm | S1 photo proportion: as-deposited band at the equator, 0.22 x the diameter (scale est.) | +-35 mm |
| `band_proud` | 3 mm | est.: as-deposited EBAM surface left proud of the machined surfaces | +-2 mm |
| `wall` | 12 mm | est.: titanium wall for external pressure at the vehicle's depth rating (S2 lists 3,000 and 6,000 m versions) | +-6 mm |
| `port_d` | 40 mm | est.: port through the top boss (a blue cap covers it in S1) | +-15 mm |

## What the evidence pins down

- the form: machined cone and top boss, an as-deposited band at the equator, machined lower body (S1 photo)
- made by EBAM in 8 weeks instead of 16 (S1)
- passed the same qualification testing as the forged tank (S1)
- it fits inside an Explorer AUV's 0.74 m hull (S2)

## Still guessed

- every dimension (only the proportions come from the photo)
- wall thickness and depth rating
- the alloy
- the ports
- **Plausible, not from evidence:** 400 mm across and 380 mm tall (est.)
- **Plausible, not from evidence:** 12 mm wall (est.)
- **Plausible, not from evidence:** a 40 mm port in the top boss and two 16 mm ports below (est.)
- **Plausible, not from evidence:** Ti-6Al-4V as a stand-in (S1 says titanium)

## Model and FT-1

- Bounding box 405.9 × 406.0 × 380.0 mm, volume 7082.5 cm³ (31375.7 g in Ti-6Al-4V by handbook density; 18910.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0395x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0289 (up axis z, height 380.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0395 (up axis z, height 380.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0395 (up axis z, height 380.0 mm)
- Fine features: smallest channel/hole 0.632 mm at 0.0395 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: an 11 mm slab through the wall at the as-deposited band and the cone joint fits T3 at full size

## Printing it on FT-1

400 x 400 x 380 mm: no. A full-size 11 mm slab of wall through the equatorial band and cone on T3, or the whole tank at about 0.04x on D40 (its 380 mm height against 15 mm).

## Notes

Replaced a forging whose overseas supplier had closed. ISE said it planned to print other critical titanium parts with EBAM (S1). The vehicle was for the University of Tasmania (S1).
