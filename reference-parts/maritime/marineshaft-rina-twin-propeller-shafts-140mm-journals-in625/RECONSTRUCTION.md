# Propeller shaft (one of two), bearing journals rebuilt with Inconel 625 by laser cladding and machined to Ø140.0 mm (RINA-approved repair plan, 2025): reconstruction

Port or starboard propeller shaft of a twin-screw vessel (not named); its worn bearing journals were rebuilt by laser cladding (S1).

Catalog row `marineshaft-rina-twin-propeller-shafts-140mm-journals-in625` in [`../catalog.md`](../catalog.md). Process Cold straightening (one shaft), then powder laser cladding (DED) of Inconel 625, two layers, on the bearing journals; machined to Ø140.0 mm, material HSLA steel. **Fidelity D**: S1 states the journals' final diameter and the cladding but not the shafts' length, cone or coupling end, so a plain shaft of a typical length is drawn at the journal diameter (a stated dimension and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-rina-twin-propeller-shafts-140mm-journals-in625.step` and `marineshaft-rina-twin-propeller-shafts-140mm-journals-in625.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Fast and permanent propeller shaft repair - class-approved techniques](https://cyprusshippingnews.com/2025/12/02/fast-and-permanent-propeller-shaft-repair-class-approved-techniques/) (Cyprus Shipping News (MarineShaft's case note), 2025-12-02) | copyrighted, cited only | two damaged propeller shafts received with their propellers and couplings during docking at a German shipyard; crack detection; repair plan approved by RINA; one shaft bent, cold straightened and inspected again; bearing journals machined and rebuilt with two layers of Inconel 625 by laser cladding, then 'machined to their final dimension of Ø140.0 mm'; coupling flange face re-machined; STB and PS propellers welded, ground and polished; 9 working days |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A plain shaft drawn at the stated journal diameter (140.0 mm, S1) and an estimated 4.5 m length, with a typical 1:12 propeller cone and nut end. The two clad layers (about 1.6 mm of Inconel 625) were machined to the final 140.0 mm, so they lie inside the drawn surface and are not marked. One of the two shafts is drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 140 mm | S1 stated: journals machined to a final Ø140.0 mm (the shaft is drawn at the journal diameter) | +-0 (stated) |
| `n_layers` | 2 count | S1 stated: two layers of Inconel 625 | stated |
| `layer_t` | 0.8 mm | est.: 0.8 mm per layer, MarineShaft's figure in other case notes | +-0.3 mm |
| `L` | 4500 mm | est.: a twin-screw propeller shaft of a small vessel (not stated) | +-50 % |
| `cone_len` | 280 mm | est.: propeller cone about 2 shaft diameters | +-25 % |
| `taper` | 0.0833333 ratio | est.: 1:12 on diameter, a common propeller-cone taper | 1:10 to 1:15 |
| `nut_d` | 85 mm | est.: threaded end for the propeller nut, about 0.6 D | +-20 % |
| `nut_len` | 50 mm | est. | +-30 % |

## What the evidence pins down

- two propeller shafts, port and starboard, received with propellers and couplings (S1)
- bearing journals rebuilt with two layers of Inconel 625 by laser cladding and machined to Ø140.0 mm (S1)
- RINA approved the repair plan; the bent shaft was cold straightened and inspected again; 9 working days (S1)

## Still guessed

- the shafts' length, cone and coupling end
- how many journals and where
- the vessel and the shipyard (not named)
- **Plausible, not from evidence:** 4.5 m long (not stated)
- **Plausible, not from evidence:** the whole shaft drawn at the 140 mm journal diameter (steps between journals not described)
- **Plausible, not from evidence:** a 1:12 propeller cone and a nut end; the coupling (a separate part with the re-machined flange face) is not drawn
- **Plausible, not from evidence:** shaft steel drawn as HSLA steel (7.85 g/cm3); the grade is not stated

## Model and FT-1

- Bounding box 4500.0 × 140.0 × 139.6 mm, volume 68099.6 cm³ (534581.6 g in HSLA steel by handbook density; 181825.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0256x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0256 (up axis y, height 140.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.008 (up axis y, height 140.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0046 (up axis y, height 140.0 mm)
- Fine features: none flagged
- Full-size section that fits: the shaft is 140 mm across; a full-size 11 mm radial slab through a clad journal (Inconel 625 over steel, about 100 x 20 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of the clad zone (two Inconel 625 layers over a few millimeters of steel, up to 110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair, not powder bed.

## Notes

The same job welded, ground and polished both propellers (S1); that is a conventional repair and is not cataloged.
