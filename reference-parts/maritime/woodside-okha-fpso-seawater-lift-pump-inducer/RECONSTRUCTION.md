# Super Duplex 2507 inducer for a seawater lift pump, Woodside Okha FPSO (voestalpine LMD, Geographe reverse engineering): reconstruction

Inlet inducer of a seawater lift pump on the Okha FPSO: it raises suction pressure ahead of the first impeller so the pump does not cavitate; Woodside's first printed rotating part in service (S1).

Catalog row `woodside-okha-fpso-seawater-lift-pump-inducer` in [`../catalog.md`](../catalog.md). Process laser metal deposition (powder DED) of the vanes onto a machined hub, heat treated, machined, balanced, material Super duplex 2507. **Fidelity C**: no dimension is published; the diameter is scaled from S1's photo of the part held by a person (head height), and hub, bore, vane count, wrap and swept leading edges are proportioned from S1's three photos.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `woodside-okha-fpso-seawater-lift-pump-inducer.step` and `woodside-okha-fpso-seawater-lift-pump-inducer.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [An impelling case: 3D printing on-demand parts for oil & gas](https://www.voestalpine.com/highperformancemetals/en/blogposts/an-impelling-case-3d-printing-on-demand-parts-for-oil-gas/) (voestalpine High Performance Metals, 2022) | copyrighted, cited only | Super Duplex 2507, hybrid LMD vanes on a hub, machined, balanced, NDT; photo 1: the finished inducer held by a person (diameter scaled from his head); photo 2: the as-printed inducer on the LMD machine (vane shape, swept leading edges); photo 3: the finished inducer in its case, seen from the inlet (four leading edges, hub, bore, keyway) |
| S2 | [First Metal 3D Printed Product, Up and Running](https://www.woodside.com/media-centre/news-stories/story/first-metal-3d-printed-product-up-and-running) (Woodside Energy, 2022-03-11) | copyrighted, cited only | the inducer named as the next printed part, for the Okha FPSO |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The hub is a tube; each vane is a loft of nine radial rectangles in horizontal planes, turned through the vane's wrap so the vane is a helicoid of constant lead (wrap 120 deg over 100 mm, a lead of 300 mm, 22 deg at the tip). The rectangles keep one circumferential width, so the vane's true thickness is 6 mm at the tip and about 12 mm at the hub. Above mid-height the rectangles stop short of the tip radius, which sweeps the leading edge back as in S1 photo 2. Scale: in S1 photo 1 (900 px wide copy) the holder's head measures about 130 px from chin to crown, taken as 230 mm, so 1.77 mm/px; the inducer spans about 141 px, 248 mm, reduced about 5 % because it is held in front of his body, giving 235 mm. Photo 3 gives hub and bore as 0.37 and 0.28 of the tip diameter; photo 1 gives 0.36 and 0.28.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `D` | 235 mm | S1 photo 1: inducer about 141 px across (900 px wide copy) against the holder's head, chin to crown about 130 px taken as 230 mm (adult average), so 1.77 mm/px, less about 5 % for the part being nearer the camera | +-15 % |
| `Z` | 4 vanes | S1 photo 3: four vane leading edges about 90 deg apart, seen from the inlet; four vanes also fit photos 1 and 2 | exact |
| `hub_d` | 85 mm | S1 photos 1 and 3: hub tube 0.35-0.37 of the tip diameter | +-10 mm |
| `bore_d` | 66 mm | S1 photos 1 and 3: bore 0.28 of the tip diameter, with a keyway | +-8 mm |
| `key_w` | 18 mm | standard: DIN 6885 parallel key for a 65 mm shaft (18 mm wide, hub groove 4.4 mm deep) | +-2 mm |
| `key_t` | 4.4 mm | standard: DIN 6885 hub groove depth for 18 x 11 key | +-1 mm |
| `hub_len` | 125 mm | S1 photo 1: hub about 0.5 of the tip diameter long, standing above the vane roots | +-25 mm |
| `vane_len` | 100 mm | S1 photos 1 and 2: vanes run most of the hub length at the root (est. 0.43 D) | +-20 mm |
| `wrap` | 120 deg | S1 photos 1-3: each vane wraps about a third of a turn (vanes overlap, solidity above 1) | +-30 |
| `t_tip` | 6 mm | est.: machined vane tip, as thin as photo 1's edges look | +-2 mm |
| `le_r` | 65 mm | S1 photo 2: leading edges swept back, meeting the vane top about 0.3 of the vane height out from the hub | +-15 mm |

## What the evidence pins down

- Super Duplex 2507 vanes deposited by LMD onto a hub of the same alloy, machined, balanced, NDT, in service since May 2022 (S1)
- four overlapping helical vanes with swept leading edges on a keyed hub tube (S1 photos)
- hand-held size, about 0.24 m across (S1 photo 1)

## Still guessed

- exact diameter (scaled from a head height)
- vane lead, thickness and length
- hub length
- **Plausible, not from evidence:** helicoidal vanes of constant lead (a real inducer's lead often grows from inlet to outlet)
- **Plausible, not from evidence:** keyway drawn to DIN 6885 for a 65 mm shaft
- **Plausible, not from evidence:** vane thickness

## Model and FT-1

- Bounding box 235.0 × 235.0 × 125.0 mm, volume 682.9 cm³ (5326.8 g in Super duplex 2507 by handbook density; 1823.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.12x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.088 (up axis z, height 125.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.12 (up axis z, height 125.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0879 (up axis z, height 125.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole inducer at 0.2x fits D40 (47 mm across); a full-size 47 x 47 x 11 mm slice through one vane's tip (6-8 mm thick) and the hub wall fits T3

## Printing it on FT-1

At 235 mm across it is too big for FT-1 at full size. On FT-1: the whole inducer at about 0.15x on D40 tests the overlapping helical vanes as overhangs, or a full-size T3 slice of one vane from the hub out to the swept tip tests a thin super duplex edge, the feature that sets the inducer's suction performance.
