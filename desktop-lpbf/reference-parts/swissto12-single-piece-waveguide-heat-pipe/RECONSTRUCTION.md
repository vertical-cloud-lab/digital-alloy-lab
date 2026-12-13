# SWISSto12 monolithic waveguide assembly with integral heat pipe (US 12,294,161 B2, plausible WR-42 x 3): reconstruction

Satellite payload structure that keeps RF waveguides straight and at temperature: a heat pipe built into the same printed piece spreads heat from or to the waveguides, with links replacing brackets.

Catalog row `swissto12-single-piece-waveguide-heat-pipe` in [`../catalog.md`](../catalog.md). Process LPBF, material aluminum (assumed; patent allows polymer or ceramic cores with metal layers). **Fidelity D**: The patent (S1) names the elements (waveguides, links, fixation interfaces, a grooved heat pipe) but states no dimensions or band; this is a plausible arrangement in the sense of its Figs. 4a-4c.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`swissto12-single-piece-waveguide-heat-pipe.step`](swissto12-single-piece-waveguide-heat-pipe.step), [`swissto12-single-piece-waveguide-heat-pipe.stl`](swissto12-single-piece-waveguide-heat-pipe.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Arrangement of a waveguide assembly and its manufacturing process, US 12,294,161 B2](https://patents.google.com/patent/US12294161B2/en) (SWISSto12 SA (USPTO), 2025-05-06) | US patent (public domain drawings) | waveguide assembly + fixation interfaces + links + a heat pipe that heats or cools the waveguides, formed as a single piece by 3D printing; Figs. 4a-4c show several waveguides and a heat pipe; no dimensions stated |
| S2 | [WR-42 rectangular waveguide, standard inner size 10.668 x 4.318 mm](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard, n/a) | standard dimensions (cited only) | assumed guide |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology only from S1's abstract and figure list (Figs. 1-4c: waveguide assembly, links, fixation interfaces, heat pipe).
2. Three straight WR-42 guides, a rectangular grooved heat pipe beside them, square links across the gaps, two fixation pads.
3. Sizes chosen to be typical; all labeled plausible. The heat pipe's grooves are 0.5 mm.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `wr_a` | 10.668 mm | WR-42 inner width (standard, assumed; the patent names no band) | assumed |
| `wr_b` | 4.318 mm | WR-42 inner height | assumed |
| `wall` | 1 mm | plausible | +-0.4 |
| `length` | 110 mm | plausible run length | +-40 |
| `n_guides` | 3 count | S1 Figs. 4a-4c show several waveguides (count here plausible) | +-1 |
| `guide_pitch` | 17 mm | plausible | +-4 |
| `hp_outer_w` | 14 mm | plausible heat pipe width | +-4 |
| `hp_outer_h` | 9 mm | plausible heat pipe height | +-3 |
| `hp_wall` | 0.8 mm | plausible | +-0.3 |
| `groove` | 0.5 mm | S1: grooves or fins on the inner surface return the fluid by capillary action; size plausible | +-0.2 |
| `link_dia` | 2.5 mm | plausible rod links tying guides to the pipe | +-1 |
| `foot` | 14 mm | plausible fixation interface pads | +-4 |

## What the evidence pins down

- elements and topology from the patent abstract: waveguides + links + fixation interfaces + a heat pipe, one piece

## Still guessed

- every dimension, the band, the working fluid, wick geometry (the patent mentions grooves or fins)
- **Plausible, not from evidence:** guide count and size (WR-42 x 3), spacing, wall, run length
- **Plausible, not from evidence:** heat pipe size, groove pattern and the fill port; link positions, pad size
- **Plausible, not from evidence:** the material (the patent lists polymer or ceramic plus metal)

## Model and FT-1

- Bounding box 112.0 × 78.3 × 9.0 mm, volume 16.3 cm³ (None g in aluminum (assumed; patent allows polymer or ceramic cores with metal layers) by handbook density; 43.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.6x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.6 (up axis z, height 9.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.264 (up axis z, height 9.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.186 (up axis y, height 78.33 mm)
- Fine features: smallest channel/hole 0.5 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.3 mm at 0.6 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the heat pipe plus the two nearest guides, cut to 100 mm long (about 100 x 47 x 9 mm), full size on the T3 plate

## Printing it on FT-1

The assembly is about 112 x 78 x 9 mm. It is only 9 mm tall (fits the 11 mm builds), but 78 mm wide: the T3 plate's
usable area is about 108 x 47 mm. Print the heat pipe plus the two nearest guides, cut to 100 mm, at full size
(guide height 4.3 mm, 1 mm walls, 0.5 mm wick grooves); the whole assembly fits at 0.6 scale (walls 0.6 mm).
Tests: a closed internal vapor chamber with 0.5 mm grooves (powder removal through a 0.8 mm fill port is the hard
part, near FT-1's limit) and bridging of the flat 10.7 mm guide roofs (teardrop or chamfer them).
