# Stabilizer fin of a ferry (about 25 t), sealing surfaces rebuilt by laser cladding, four layers (RINA, about 2023): reconstruction

Active fin stabilizer of a ferry: the fin, turned on its shaft through a seal in the hull, damps the ship's roll. The worn sealing surfaces let the stabilizer system leak (S1).

Catalog row `marineshaft-rina-ferry-stabilizer-fin-sealing-surface` in [`../catalog.md`](../catalog.md). Process Powder laser cladding (DED), four layers of 0.8 mm on the sealing surfaces, the head moving in a circle around the fin; machined with a tool fitted to a horizontal boring machine, material HSLA steel. **Fidelity D**: S1 states the fin's mass and the cladding but no size or shape, and not where the sealing surfaces are; a typical fin and shaft are drawn, with the skin thickness solved from the stated 25 t (a stated mass and a plausible shape).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `marineshaft-rina-ferry-stabilizer-fin-sealing-surface.step` and `marineshaft-rina-ferry-stabilizer-fin-sealing-surface.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Repair of Sealing Surface of a Heavy Stabiliser Fin](https://www.ship-technology.com/contractors/bearings/marineshaft/pressreleases/repair-sealing-surface-heavy-stabiliser-fin/) (Ship Technology (MarineShaft press release), undated (feature image uploaded 2023-02)) | copyrighted, cited only | a ferry's stabilizer system leaked; the fins' sealing surfaces were worn; 'Each stabiliser fin weighed 25 tons and was too big to place in our lathes'; the numerically controlled cladding head was programmed to move in a circle; 0.8 mm per layer; 'We used a stainless-steel material/powder to build up the surface' and 'we welded up four layers of Inconel 625 for this repair'; the sealing surface machined before and after cladding with a tool fitted to a horizontal boring machine; liquid penetrant inspection before and after; 'The involved classification society in this case was RINA'; finished within the planned docking |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A rectangular fin with a NACA 0020 section, extruded along its span, hollow between spars at 8 % and 80 % of the chord, with a solid shaft standing inboard of the root at 30 % of the chord. Every size is an estimate; the skin and end plates have one thickness, solved so the fin and its shaft weigh the stated 25 t (S1). The clad sealing surface (four layers of 0.8 mm, S1, machined afterward) is taken to be on the shaft and is not marked.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `mass` | 25000 kg | S1 stated: each fin weighed 25 tons (taken as metric tonnes, fin with its shaft) | +-5 % |
| `n_layers` | 4 count | S1 stated: four layers | stated |
| `layer_t` | 0.8 mm | S1 stated: 0.8 mm of material per layer | +-0 (stated) |
| `chord` | 3200 mm | est.: a large ferry's fin of about 15 m2 | +-25 % |
| `span` | 4800 mm | est.: aspect ratio about 1.5 | +-25 % |
| `tc` | 0.2 ratio | est.: NACA 0020 section, about 20 % thick | 0.15 to 0.25 |
| `shaft_d` | 560 mm | est.: fin shaft, where the hull seal runs (the sealing surface taken to be on it) | +-25 % |
| `shaft_len` | 1400 mm | est.: shaft standing inboard of the fin's root | +-30 % |
| `shaft_x` | 0.3 ratio | est.: shaft axis at 30 % of the chord, near the center of pressure | 0.25 to 0.35 |
| `cav_x0` | 0.08 ratio | est.: front spar at 8 % of the chord | +-0.04 |
| `cav_x1` | 0.8 ratio | est.: rear spar at 80 % of the chord | +-0.05 |
| `t` | 83 mm | S1 mass: skin thickness solved so the fin and its shaft weigh 25 t; it stands for the plating and the internal frames, which are not drawn — filled in at build time | +-40 % |

## What the evidence pins down

- a ferry's stabilizer fins, about 25 t each, too large for MarineShaft's lathes (S1)
- worn sealing surfaces rebuilt with four layers of 0.8 mm by laser cladding and machined on a horizontal boring machine (S1)
- liquid penetrant inspection before and after; RINA the class society involved; done within the planned docking (S1)

## Still guessed

- every size of the fin and its shaft
- where the sealing surfaces are
- the cladding alloy: S1 names both 'a stainless-steel material/powder' and 'four layers of Inconel 625'
- the ferry and the stabilizer's maker (not named)
- **Plausible, not from evidence:** a rectangular fin 3.2 m in chord and 4.8 m in span with a NACA 0020 section (not stated)
- **Plausible, not from evidence:** hollow between two spars, with a skin thickness solved from the mass that stands for the plating and internal frames
- **Plausible, not from evidence:** a 560 mm shaft 1.4 m long at 30 % of the chord, taken to carry the sealing surface (S1 does not say where it is)
- **Plausible, not from evidence:** steel drawn as HSLA steel (7.85 g/cm3); the fin's metal is not stated

## Model and FT-1

- Bounding box 3200.0 × 640.2 × 6200.0 mm, volume 3178568.4 cm³ (24951762.2 g in HSLA steel by handbook density; 8486777.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0147x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0147 (up axis y, height 640.17 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0053 (up axis y, height 640.17 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0033 (up axis x, height 3200.0 mm)
- Fine features: none flagged
- Full-size section that fits: the fin is 4.8 m in span; a full-size 11 mm slab through the clad sealing surface (cladding over the shaft steel, about 100 x 30 x 11 mm) fits T3

## Printing it on FT-1

Far above FT-1 at any scale. A full-size coupon of the clad sealing surface (four 0.8 mm layers over the base steel, up to 110 x 49 x 11 mm) fits T3; the part itself is a laser-cladding repair.

## Notes

S1 also says laser cladding suits hub seal surfaces and that two layers of bronze were applied 'for this repair'; it is not clear whether that refers to this ferry. The hub case cataloged as marineshaft-abs-zf-cpp-hub-blade-carriers-bronze-in625 is a different ship (a chemical tanker, ABS).
