# Propeller shaft (one of two, Ø200 x 8,535 mm) of a car carrier, journals and coupling end rebuilt with Inconel 625 by laser cladding (BV-approved repair plan): reconstruction

Port or starboard propeller shaft of a car carrier (not named); its worn journals and coupling ends were rebuilt by laser cladding (S1).

Catalog row `marineshaft-bv-car-carrier-propeller-shafts-in625` in [`../catalog.md`](../catalog.md). Process Cold straightening, then powder laser cladding (DED) of Inconel 625, two layers, on the journals and coupling ends; machined, material HSLA steel. **Fidelity D**: S1 states each shaft's envelope (Ø200 x 8,535 mm) and the cladding; the cone, nut end, coupling end and where the journals are are not described, so a plain shaft with a typical propeller cone is drawn (the stated envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-bv-car-carrier-propeller-shafts-in625.step` and `marineshaft-bv-car-carrier-propeller-shafts-in625.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Class-approved laser cladding (MarineShaft press release)](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/class-approved-laser-cladding/) (Ship Technology (GlobalData), undated (its image's path suggests 2023; page seen 2026-12-18)) | copyrighted, cited only | 'the cold straightening and laser cladding of two propeller shafts', 'Ø200, x 8535mm, belonging to a car carrier'; PS and STB shafts with wear and minor deflection; repair plan approved by BV; journals and coupling ends machined after cold straightening, then two layers of Inconel 625; MarineShaft says it has full class approval for laser cladding on various materials. Read with a fetch tool because the page refuses the runner |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A plain shaft at the stated diameter and length (S1) with a typical 1:12 propeller cone and nut end at the aft end and a plain coupling end forward. The two clad layers (about 1.6 mm of Inconel 625) were machined back to size, so they lie inside the drawn surface and are not marked. The two shafts are the same size; one is drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 200 mm | S1 stated: Ø200 mm | +-0 (stated) |
| `L` | 8535 mm | S1 stated: 8,535 mm long | +-0 (stated) |
| `n_layers` | 2 count | S1 stated: two layers of Inconel 625 | stated |
| `layer_t` | 0.8 mm | est.: 0.8 mm per layer, MarineShaft's figure in other case notes | +-0.3 mm |
| `cone_len` | 400 mm | est.: propeller cone about 2 shaft diameters | +-25 % |
| `taper` | 0.0833333 ratio | est.: 1:12 on diameter, a common propeller-cone taper | 1:10 to 1:15 |
| `nut_d` | 120 mm | est.: threaded end for the propeller nut, about 0.6 D | +-20 % |
| `nut_len` | 70 mm | est. | +-30 % |

## What the evidence pins down

- two shafts, port and starboard, each Ø200 x 8,535 mm (S1)
- cold straightened, then two layers of Inconel 625 laser clad on the journals and coupling ends (S1)
- Bureau Veritas approved the repair plan (S1)

## Still guessed

- the cone, nut end and coupling end
- where the journals are and how long
- the vessel (not named) and the date
- **Plausible, not from evidence:** a 1:12 propeller cone 400 mm long and a 120 mm nut end
- **Plausible, not from evidence:** a plain forward coupling end (for a sleeve coupling; not described)
- **Plausible, not from evidence:** no journals, liners or keyways drawn (the clad journals were machined back to the shaft's size)
- **Plausible, not from evidence:** shaft steel drawn as HSLA steel (7.85 g/cm3); the grade is not stated

## Model and FT-1

- Bounding box 8535.0 × 200.0 × 199.4 mm, volume 264718.9 cm³ (2078043.7 g in HSLA steel by handbook density; 706799.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0135x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0135 (up axis y, height 200.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0042 (up axis y, height 200.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0024 (up axis y, height 200.0 mm)
- Fine features: none flagged
- Full-size section that fits: the shaft is 200 mm across and 8.5 m long; a full-size 11 mm radial slab through the clad journal (Inconel 625 over steel, about 100 x 20 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of the clad zone (two Inconel 625 layers over a few millimeters of steel, up to 110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair, not powder bed.

## Notes

Car carriers usually have one shaft; this one has port and starboard shafts (S1), so it may be a smaller ro-ro type. Not named.
