# Stainless steel propeller shaft (one of two) of the oil tanker MT Keilir, Ø120 x 3,190 mm, corroded journals rebuilt with Inconel 625 by laser cladding (about 2021): reconstruction

Port or starboard propeller shaft of a small twin-screw tanker; its journals under the seals had corroded (S1).

Catalog row `marineshaft-keilir-tanker-propeller-shafts-in625` in [`../catalog.md`](../catalog.md). Process Straightening, then powder laser cladding (DED) of Inconel 625 on the journals, machined to the original size, material 316L. **Fidelity D**: S1 states each shaft's envelope (Ø120 x 3,190 mm) and the cladding; the cone, ends and journals are not described, so a plain shaft with a typical propeller cone is drawn (the stated envelope and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-keilir-tanker-propeller-shafts-in625.step` and `marineshaft-keilir-tanker-propeller-shafts-in625.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Tanker Propeller Shaft Repair](https://www.ship-technology.com/contractors/data//pressreleases/tanker-propeller-shaft-repair) (Ship Technology (MarineShaft press release), undated (feature image uploaded 2021-12)) | copyrighted, cited only | 'MT Keilir is the only oil tanker in Iceland'; 'The vessel has two stainless steel propeller shafts with a diameter of Ø120 x 3190 mm long.'; both shafts corroded under the seals; the superintendent knew of MarineShaft's 'class-approved repair capabilities'; run-out test showed a minor deflection on both; 'The shafts were put straight'; 'the journal areas were machined down and rebuilt by laser cladding using Inconel 625 powder'; 'In only eight days, MarineShaft completed this repair job.' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A plain shaft at the stated 120 mm diameter and 3,190 mm length (S1), with a typical 1:12 propeller cone and nut end. The Inconel 625 cladding was machined back to the original size, so it lies inside the drawn surface and is not marked. One of the two shafts is drawn.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 120 mm | S1 stated: Ø120 mm | +-0 (stated) |
| `L` | 3190 mm | S1 stated: 3,190 mm long | +-0 (stated) |
| `cone_len` | 240 mm | est.: propeller cone about 2 shaft diameters | +-25 % |
| `taper` | 0.0833333 ratio | est.: 1:12 on diameter, a common propeller-cone taper | 1:10 to 1:15 |
| `nut_d` | 72 mm | est.: threaded end for the propeller nut, about 0.6 D | +-20 % |
| `nut_len` | 42 mm | est. | +-30 % |
| `layer_t` | 0.8 mm | est.: 0.8 mm per layer, MarineShaft's figure in other case notes | +-0.3 mm |

## What the evidence pins down

- two stainless steel propeller shafts, Ø120 x 3,190 mm (S1)
- corroded journals machined down and rebuilt to the original size by laser cladding with Inconel 625 powder, after straightening (S1)
- eight days (S1)

## Still guessed

- the cone, the ends and where the journals are
- the number of layers
- the class society (S1 names none)
- **Plausible, not from evidence:** a 1:12 propeller cone and a nut end; the forward end drawn plain
- **Plausible, not from evidence:** the journals' positions and lengths (not stated)
- **Plausible, not from evidence:** stainless steel drawn at 316L's density (7.95 g/cm3); the grade is not stated

## Model and FT-1

- Bounding box 3190.0 × 120.0 × 119.7 mm, volume 35342.5 cm³ (280972.5 g in 316L by handbook density; 94364.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0361x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0361 (up axis y, height 120.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0112 (up axis y, height 120.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0065 (up axis y, height 120.0 mm)
- Fine features: none flagged
- Full-size section that fits: the shaft is 120 mm across; a full-size 11 mm radial slab through a clad journal (Inconel 625 over stainless steel, about 60 x 20 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of the clad journal (Inconel 625 over stainless steel, up to 110 x 20 x 11 mm) fits T3; the part itself is a laser-cladding repair, not powder bed.

## Notes

S1 says the superintendent knew of MarineShaft's class-approved capabilities but names no class society for this job.
