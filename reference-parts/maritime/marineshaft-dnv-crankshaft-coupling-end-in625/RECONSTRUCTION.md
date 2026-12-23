# Crankshaft of a marine engine (coupling end shown): damaged coupling seat rebuilt with 16 layers of Inconel 625 by laser cladding (DNV-approved, 2024): reconstruction

Crankshaft of a ship's engine (not named); the coupling end that drives the flywheel or the shaft coupling was rebuilt by laser cladding (S1).

Catalog row `marineshaft-dnv-crankshaft-coupling-end-in625` in [`../catalog.md`](../catalog.md). Process Powder laser cladding (DED) of Inconel 625, 16 layers of 0.8 mm, on the skimmed coupling end; machined; third-party NDT, material AISI 4340. **Fidelity D**: S1 and S2 give the build (16 layers of 0.8 mm of Inconel 625), the NDT and DNV's approval but no dimension of the crankshaft or the engine, so a representative crankshaft end at typical medium-speed sizes is drawn.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-dnv-crankshaft-coupling-end-in625.step` and `marineshaft-dnv-crankshaft-coupling-end-in625.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [MarineShaft expansion with the purchase of another and larger laser cladding system](https://cyprusshippingnews.com/2024/03/15/marineshaft-expansion-with-the-purchase-of-another-and-larger-laser-cladding-system/) (Cyprus Shipping News (MarineShaft's case note), 2024-03-15) | copyrighted, cited only | crankshaft with damage to the coupling end, earlier repaired temporarily by shrink fitting a ring on it; surface skimmed, then 16 layers of Inconel 625 at 0.8 mm each by laser cladding; machined; final NDT by an independent third party; 'In just three days, MS repaired the crankshaft with approval from DNV'; class approvals for laser cladding on stainless steel, carbon steel, bronze and cast iron |
| S2 | [Urgent repair of crankshaft coupling end and shaft seal liners (MarineShaft press release)](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/urgent-repair-of-crankshaft-coupling-end-and-shaft-seal-liners/) (Ship Technology (GlobalData), undated (page seen 2026-12-18)) | copyrighted, cited only | the same crankshaft case (16 layers of Inconel 625, third-party NDT, DNV approval, three days); read with a fetch tool because the page refuses the runner |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A representative crankshaft end: the cylindrical coupling seat, a shoulder, the first main journal, the first web (the hull of two circles) and half a crankpin, all at typical medium-speed sizes, since no dimension is published. The repair deposited 16 layers of 0.8 mm (12.8 mm, S1) on the skimmed seat and machined it back, so the clad metal lies inside the drawn seat and is not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_layers` | 16 count | S1, S2 stated: 16 layers of Inconel 625 | stated |
| `layer_t` | 0.8 mm | S1, S2 stated: each layer adds 0.8 mm | stated |
| `seat_d` | 240 mm | est.: coupling seat of a medium-speed engine's crankshaft (the engine is not named) | +-40 % |
| `seat_len` | 300 mm | est.: coupling seat length | +-40 % |
| `shoulder_d` | 280 mm | est.: shoulder between the seat and the main journal | +-40 % |
| `shoulder_len` | 40 mm | est. | +-50 % |
| `journal_d` | 300 mm | est.: first main journal | +-40 % |
| `journal_len` | 180 mm | est. | +-40 % |
| `web_t` | 110 mm | est.: crank web thickness | +-40 % |
| `throw` | 200 mm | est.: crank radius (half the stroke) | +-40 % |
| `web_r_main` | 210 mm | est.: web outline radius around the main journal | +-30 % |
| `web_r_pin` | 170 mm | est.: web outline radius around the crankpin | +-30 % |
| `pin_d` | 260 mm | est.: crankpin | +-40 % |
| `pin_len` | 100 mm | est.: half of the crankpin length (the model stops mid-pin) | +-40 % |

## What the evidence pins down

- damage to the coupling end, earlier patched by a shrink-fitted ring (S1)
- 16 layers of Inconel 625 at 0.8 mm each (12.8 mm in all), machined (S1, S2)
- independent third-party NDT and DNV approval; three days (S1, S2)

## Still guessed

- the engine and every dimension
- how much of the 12.8 mm deposit was machined off
- the coupling's type
- **Plausible, not from evidence:** every size: coupling seat Ø240 x 300 mm, main journal Ø300, web 110 mm thick, 200 mm throw, crankpin Ø260
- **Plausible, not from evidence:** a plain cylindrical coupling seat (a ring had been shrink fitted on it, so it is drawn without a flange)
- **Plausible, not from evidence:** only the coupling end is drawn, to mid-crankpin; the crankshaft's other throws are not
- **Plausible, not from evidence:** crankshaft steel drawn as AISI 4340 (7.85 g/cm3); the grade is not stated

## Model and FT-1

- Bounding box 730.0 × 419.9 × 579.7 mm, volume 55273.4 cm³ (433895.9 g in AISI 4340 by handbook density; 147579.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0357x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0262 (up axis y, height 419.87 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0357 (up axis y, height 419.87 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0259 (up axis z, height 579.7 mm)
- Fine features: none flagged
- Full-size section that fits: the crankshaft end is about 0.7 m long and 0.6 m across the web; a full-size 11 mm radial slab through the clad seat (about 13 mm of Inconel 625 over steel, 100 x 25 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 whole. The deposit is thick for a cladding (12.8 mm before machining), so a full-size coupon through it (about 100 x 25 x 11 mm, Inconel 625 over a few millimeters of steel) fits T3 and would test a thick multi-layer Inconel 625 build over steel; the part itself is a laser-cladding repair, not powder bed.

## Notes

Every dimension is estimated; the crankshaft's engine, ship and owner are not named.
