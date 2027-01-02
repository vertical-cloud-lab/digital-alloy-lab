# Intermediate shaft of the ferry M/F Hardingen, damaged surface areas rebuilt with two layers of Inconel 625 by laser cladding: reconstruction

Intermediate shaft of a car ferry's shaft line, between the gearbox or engine and the propeller shaft (S1 names the part).

Catalog row `marineshaft-hardingen-ferry-intermediate-shaft-in625` in [`../catalog.md`](../catalog.md). Process Cold straightening, then powder laser cladding (DED) of Inconel 625, two layers of 0.8 mm; machined and polished, material HSLA steel. **Fidelity D**: S1 states the cladding (two 0.8 mm layers of Inconel 625) but no size of the shaft, so a typical flanged intermediate shaft is drawn (a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-hardingen-ferry-intermediate-shaft-in625.step` and `marineshaft-hardingen-ferry-intermediate-shaft-in625.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Maintaining the Shaft Line](https://ship-technology.com/contractors/bearings/marineshaft/pressreleases/maintaining-shaft-line) (Ship Technology (MarineShaft press release), undated) | copyrighted, cited only | ferry M/F Hardingen (built 1993): 'Surface areas of the intermediate shaft were damaged and needed to be restored.'; machined to prepare for laser cladding; deflection found, shaft cold straightened; MPI before and after straightening; 'We applied 2 layers of the Inconel 625. Each layer is 0.8mm.'; final polishing of the clad transitions in a lathe; NDT after cladding; 'MarineShaft have class-approval to weld on running shafts using our laser cladding welding equipment.' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A plain flanged shaft of typical proportions; no size is stated. The two clad layers (1.6 mm of Inconel 625, S1) were machined and polished, so they lie inside the drawn surface and are not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `n_layers` | 2 count | S1 stated: two layers of Inconel 625 | stated |
| `layer_t` | 0.8 mm | S1 stated: each layer 0.8 mm | +-0 (stated) |
| `D` | 200 mm | est.: intermediate shaft of a small car ferry (not stated) | +-40 % |
| `L` | 4000 mm | est. | +-50 % |
| `flange_od` | 400 mm | est.: forged coupling flange, about 2 D | +-25 % |
| `flange_t` | 50 mm | est.: about 0.25 D | +-30 % |

## What the evidence pins down

- the intermediate shaft of M/F Hardingen (built 1993) (S1)
- damaged surface areas rebuilt with two layers of Inconel 625, 0.8 mm each, by laser cladding, after cold straightening (S1)
- MPI before and after straightening; NDT after cladding (S1)

## Still guessed

- every size of the shaft
- where the damaged areas were
- the class society (S1 names none)
- **Plausible, not from evidence:** 200 mm across and 4 m long, with forged flanges 400 mm across at both ends (none stated)
- **Plausible, not from evidence:** flange bolt holes not drawn
- **Plausible, not from evidence:** shaft steel drawn as HSLA steel (7.85 g/cm3); the grade is not stated

## Model and FT-1

- Bounding box 4000.0 × 400.0 × 399.2 mm, volume 135074.5 cm³ (1060334.7 g in HSLA steel by handbook density; 360648.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0276x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0276 (up axis z, height 399.21 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0089 (up axis y, height 400.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0052 (up axis y, height 400.0 mm)
- Fine features: none flagged
- Full-size section that fits: the shaft is about 200 mm across; a full-size 11 mm radial slab through a clad area (two Inconel 625 layers over steel, about 100 x 20 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of the clad area (two 0.8 mm Inconel 625 layers over steel, up to 110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair.

## Notes

The same note describes a cargo ship's fixed propeller with a new bronze blade tip cut from plate and welded on, and two new tail shafts made for an emergency response vessel; neither is additive, so they are not cataloged.
