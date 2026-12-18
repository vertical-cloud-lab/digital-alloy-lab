# Servogear electric motor flange (propulsion system), LPBF AlSi, Wilhelmsen AM use case: reconstruction

Adapter flange that mounts an electric motor in a Servogear propulsion drive (the CPP/drive maker); printed as a Wilhelmsen on-demand spare.

Catalog row `wilhelmsen-servogear-electric-motor-flange` in [`../catalog.md`](../catalog.md). Process LPBF, machined faces and bore, material AlSi10Mg. **Fidelity C**: envelope stated on the slide (about 268 x 266 x 113 mm, S1); bore, ring flange, corner posts and the wavy-slotted side walls scaled from the slide's CAD render.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `wilhelmsen-servogear-electric-motor-flange.step` and `wilhelmsen-servogear-electric-motor-flange.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [On-demand manufacturing of spare parts: Wilhelmsen's approach to solving supply chain issues for customers using AM (NAMC 2023)](https://www.sintef.no/contentassets/2b8ec8146d3c4de2a6b0ad8143aa6444/namc-2023---wilhelmsen---on-demand-manufacturing-of-spare-parts.pdf) (Wilhelmsen (slides hosted by SINTEF), 2023) | copyrighted, cited only | slide 8: 'Flange for Electric Motor (Servogear)', propulsion system, L-PBF, AlSi, size approx. 268 x 266 x 113 mm, with a CAD render (325 x 382 px) used for the bore, ring flange, corner posts and side-wall pattern |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

S1 slide 8 states the size (about 268 x 266 x 113 mm) and shows a CAD render, 325 x 382 px. Scaled from the stated width, the bore is about 0.78 of the width (210 mm), the raised front ring about 0.93 (250 mm), the corner posts about 24 mm. The model is an inner tube, a 12 mm front ring with a raised register, a 10 mm back plate, four corner posts with bolt holes and lugs to the ring, and 3 mm side skins with seven wavy slots each (amplitude 4 mm, wavelength 40 mm) over one web per side, standing in for the render's wavy lattice walls.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `W` | 268 mm | S1 slide 8 (stated: approx. 268) | +-2 mm |
| `Hh` | 266 mm | S1 slide 8 (stated: approx. 266) | +-2 mm |
| `L` | 113 mm | S1 slide 8 (stated: approx. 113) | +-2 mm |
| `bore` | 210 mm | S1 render: bore about 0.78 of the width | +-12 mm |
| `tube_wall` | 6 mm | est.: inner tube wall of an LPBF aluminum adapter | +-2 mm |
| `ring_od` | 250 mm | S1 render: front ring flange nearly as wide as the body (about 0.93 of the width) | +-10 mm |
| `ring_t` | 12 mm | S1 render: front ring about a tenth of the depth | +-4 mm |
| `register` | 3 mm | S1 render: raised register ring on the front face (height est.) | +-2 mm |
| `back_t` | 10 mm | est.: back mounting plate (back face not shown) | +-4 mm |
| `post_d` | 24 mm | S1 render: rounded corner posts about 0.09 of the width | +-6 mm |
| `bolt` | 11 mm | S1 render: four corner bolt holes (M10 clearance est.) | +-2 mm |
| `skin_t` | 3 mm | est.: side skin of the lightweight walls | +-1 mm |
| `slots` | 7 per side | S1 render: about seven wavy bands per side | +-2 |
| `slot_w` | 6 mm | S1 render: slot about as wide as the strip between slots | +-2 mm |
| `wave` | 4 mm | S1 render: wave amplitude about 4 mm, wavelength about 40 mm | +-2 mm |

## What the evidence pins down

- about 268 x 266 x 113 mm, AlSi, L-PBF, motor flange in a Servogear propulsion system (S1)
- square body with a large through bore, a front ring flange with four corner bolt lugs, rounded corner posts and lightweight patterned side walls (S1 render)

## Still guessed

- bore, spigot and bolt sizes
- inner lattice of the side walls
- back face layout
- **Plausible, not from evidence:** back face as a plain square mounting plate (not shown in the render)
- **Plausible, not from evidence:** side walls as a 3 mm skin with seven wavy slots and one web per side; the real walls are a wavy lattice
- **Plausible, not from evidence:** AlSi10Mg for the stated 'AlSi'

## Model and FT-1

- Bounding box 268.0 × 116.0 × 266.0 mm, volume 1384.7 cm³ (3697.0 g in AlSi10Mg by handbook density; 3697.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0948x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0948 (up axis y, height 116.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0948 (up axis y, height 116.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0564 (up axis z, height 266.0 mm)
- Fine features: smallest wall 0.284 mm at 0.0948 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.569 mm at 0.0948 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 11 mm slab of one corner (post, lug, ring and two skins, about 100 x 47 mm) fits T3; the whole flange only at 0.04x

## Printing it on FT-1

An LPBF aluminum part in reality, 268 mm across, so too big for FT-1 whole. A full-size 11 mm corner slab on T3 carries the post, a bolt hole, the ring edge and the thin skins (3 mm) and slots (6 mm), which test thin-wall AlSi10Mg on FT-1.

## Notes

The same slide lists two other Wilhelmsen use cases in this catalog: the Servogear tool for differential pressure and the Kawasaki spring base.
