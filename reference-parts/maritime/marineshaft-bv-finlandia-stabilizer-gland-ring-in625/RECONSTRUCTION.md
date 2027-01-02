# Gland ring for a stabilizer fin's sealing box, ferry M/S Finlandia, laser clad with Inconel 625 (Bureau Veritas, 2026): reconstruction

Gland ring (packing follower) of the sealing box where the stabilizer fin's shaft passes into the hull; it presses the seal packing around the shaft's seal liner journal (S1 names the part).

Catalog row `marineshaft-bv-finlandia-stabilizer-gland-ring-in625` in [`../catalog.md`](../catalog.md). Process Machined new, then powder laser cladding (DED) of Inconel 625 for corrosion resistance; final machining, material HSLA steel. **Fidelity D**: S1 names the part and the cladding but gives no size, so a typical bolted gland ring is drawn (a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-bv-finlandia-stabilizer-gland-ring-in625.step` and `marineshaft-bv-finlandia-stabilizer-gland-ring-in625.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Urgent repair of corroded stabiliser fin completed in four days](https://cyprusshippingnews.com/2026/02/10/urgent-repair-of-corroded-stabiliser-fin-completed-in-four-days/) (Cyprus Shipping News (MarineShaft's case note), 2026-02-10) | copyrighted, cited only | ferry M/S Finlandia: corrosion on the stabilizer fin's seal liner journal; the fin shaft machined and a stainless-steel sleeve shrink-fitted; 'Manufacture of a new gland ring for the sealing box housing'; 'Laser cladding of the machined gland ring using Inconel 625 to ensure optimal corrosion resistance'; new composite hinge sleeves; 'within just four working days the stabiliser fin was fully repaired and returned to the customer with class approval from Bureau Veritas' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A flat ring with a spigot and a bolt circle, at typical proportions for a large ferry's fin shaft. The Inconel 625 cladding (S1) was machined to size, so it lies within the drawn surfaces and is not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `bore` | 560 mm | est.: around the fin shaft's sleeved seal liner journal (not stated) | +-35 % |
| `od` | 760 mm | est.: bore plus a 100 mm flange each side | +-30 % |
| `t` | 70 mm | est. | +-40 % |
| `spigot_od` | 620 mm | est.: spigot that presses the packing in the sealing box | +-30 % |
| `spigot_h` | 40 mm | est. | +-50 % |
| `n_bolts` | 12 count | est. | 8 to 16 |
| `bolt_d` | 26 mm | est.: M24 clearance holes | +-20 % |
| `bolt_circle` | 700 mm | est. | +-30 % |
| `layer_t` | 0.8 mm | est.: 0.8 mm per layer, MarineShaft's figure in other case notes | +-0.3 mm |

## What the evidence pins down

- a new gland ring for the sealing box housing of M/S Finlandia's stabilizer fin (S1)
- laser clad with Inconel 625 for corrosion resistance (S1)
- the whole repair approved by Bureau Veritas, four working days (S1)

## Still guessed

- every size of the ring
- the base metal
- which faces carry the cladding and how many layers
- **Plausible, not from evidence:** 560 mm bore, 760 mm across and 70 mm thick, with a 40 mm spigot (not stated)
- **Plausible, not from evidence:** twelve M24 bolt holes
- **Plausible, not from evidence:** the clad faces not marked (S1 does not say which faces were clad)
- **Plausible, not from evidence:** base steel drawn as HSLA steel; not stated

## Model and FT-1

- Bounding box 760.0 × 760.0 × 110.0 mm, volume 16290.7 cm³ (127882.3 g in HSLA steel by handbook density; 43496.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0619x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0619 (up axis z, height 110.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0471 (up axis z, height 110.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0274 (up axis z, height 110.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm radial slab through the ring and spigot (about 100 x 110 x 11 mm, so cut it to 100 x 49) fits T3

## Printing it on FT-1

Far above FT-1 at full size (760 mm). A full-size radial slab of the ring, trimmed to 110 x 49 x 11 mm, fits T3; the part itself is a new machined ring with laser cladding.

## Notes

The same repair shrink-fitted a stainless steel sleeve onto the fin shaft and fitted composite hinge sleeves (not additive).
