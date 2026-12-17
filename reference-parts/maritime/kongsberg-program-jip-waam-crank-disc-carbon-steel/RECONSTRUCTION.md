# Crank disc by WAAM from DNV type-approved carbon-steel wire (Kongsberg Maritime, ProGRAM JIP): reconstruction

Crank disc of a pitch-changing hub (our reading): carries the blade foot and the eccentric crankpin.

Catalog row `kongsberg-program-jip-waam-crank-disc-carbon-steel` in [`../catalog.md`](../catalog.md). Process WAAM (wire-arc DED), solid carbon-steel wire (voestalpine Bohler Welding), machined, material Low-carbon steel. **Fidelity D**: S1 names the part, the process and the type-approved wire; there is no image or size, so a plausible 300 mm disc is drawn, the same design class as the LPBF Inconel disk.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `kongsberg-program-jip-waam-crank-disc-carbon-steel.step` and `kongsberg-program-jip-waam-crank-disc-carbon-steel.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing enters the maritime mainstream](https://www.dnv.com/expert-story/maritime-impact/Additive-Manufacturing-enters-the-maritime-mainstream/) (DNV, 2022-03-24) | copyrighted, cited only | Kongsberg Maritime crank disc by WAAM from DNV type-approved carbon-steel wire (voestalpine Bohler Welding); no image or dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: a 300 mm disc, 55 mm thick, with a 180 mm boss, eight M20 holes on a 140 mm circle, an eccentric 50 mm pin bore (3 mm undersize on the radius as machining stock) and a 30 mm central bore. No source dimension.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 300 mm | est.: crank disc of a mid-size CPP hub (S1 gives no size) | +-40 % |
| `t` | 55 mm | est.: disc thickness | +-30 % |
| `stock` | 3 mm | est.: machining stock left on the WAAM near-net shape (WAAM practice) | +-1.5 mm |
| `boss_d` | 180 mm | est.: boss | +-25 % |
| `boss_h` | 12 mm | est.: boss height | +-5 mm |
| `bolts` | 8 count | est.: bolts on the boss | +-2 |
| `bolt_d` | 17 mm | est.: M20 tap drill | +-3 mm |
| `bolt_circle` | 140 mm | est.: bolt circle | +-20 mm |
| `pin_bore` | 50 mm | est.: eccentric crankpin bore | +-15 mm |
| `pin_off` | 95 mm | est.: crankpin offset | +-25 mm |
| `ctr_bore` | 30 mm | est.: central bore | +-15 mm |

## What the evidence pins down

- a crank disc made by WAAM from DNV type-approved solid carbon-steel wire made by voestalpine Bohler Welding (S1)
- Kongsberg Maritime's ProGRAM JIP case study (S1)

## Still guessed

- all dimensions
- the features
- the grade of the wire (only 'carbon steel')
- **Plausible, not from evidence:** every dimension
- **Plausible, not from evidence:** boss, bolts, eccentric pin bore and central bore
- **Plausible, not from evidence:** pin bore left 3 mm undersize on the radius as machining stock
- **Plausible, not from evidence:** the same design as the LPBF disk (the sources do not say)

## Model and FT-1

- Bounding box 299.8 × 299.9 × 67.0 mm, volume 4004.0 cm³ (31431.2 g in Low-carbon steel by handbook density; 10690.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.157x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.157 (up axis z, height 67.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.119 (up axis z, height 67.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0693 (up axis z, height 67.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice through the boss and pin bore (about 110 x 67 mm; fits T3 cut to size) tests a thick low-alloy steel section

## Printing it on FT-1

300 x 300 x 67 mm: far above FT-1; a full-size 11 mm slice through the boss and the eccentric bore fits T3 or the whole disc at 0.157x fits T3. WAAM is a bead-by-bead process, not powder bed.

## Notes

The part is a near-net WAAM shape: the model leaves 3 mm of stock on the pin bore; the real stock is not stated.
