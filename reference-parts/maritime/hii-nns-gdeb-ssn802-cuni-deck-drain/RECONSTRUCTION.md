# Copper-nickel deck drain assembly, Virginia-class submarine Oklahoma (SSN 802), Newport News Shipbuilding: reconstruction

Deck drain on a Virginia-class submarine (non-nuclear deck drainage): collects water from a deck into the drain line; Newport News Shipbuilding's first metal printed part on a submarine (S1, S2).

Catalog row `hii-nns-gdeb-ssn802-cuni-deck-drain` in [`../catalog.md`](../catalog.md). Process LPBF (3D Systems DMP Flex 350, from S1 photo 2), machined by AMMCON, material CuNi 70/30 (C71500). **Fidelity C**: overall height and widths scaled from HII's photo of the finished part held at chest height (head-height reference, +-20 %); the shape (funnel, angled outlet, tilted lip, cup with a cross strainer and post) is read from the as-printed photo.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `hii-nns-gdeb-ssn802-cuni-deck-drain.step` and `hii-nns-gdeb-ssn802-cuni-deck-drain.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [HII Partners to Advance Additive Manufacturing on a Virginia-Class Submarine](https://hii.com/news/hii-additive-manufacturing-virginia-class-submarine-newport-news-shipbuilding-2023/) (HII, 2023-09-25) | copyrighted, cited only | photo 1 (DCS_23_263_38): the as-printed drain on its build plate with witness bars; photo 2 (DCS_23_280_25): the finished drain held by two people in front of a 3D Systems DMP Flex 350 (used for the scale and the process) |
| S2 | [One Small Part for the Virginia-Class Submarine Program, One Giant Leap for Additive Manufacturing](https://www.nnstogo.com/articles/one-small-part-for-the-virginia-class-submarine-program-one-giant-leap-for-additive-manufacturing/) (Newport News Shipbuilding (NNS TO GO), 2025-09-17) | copyrighted, cited only | installation on a new-construction submarine; approval steps with NAVSEA |
| S3 | [Navy Expands 3D Printing to Frontline Fleet Operations in 2025](https://www.dvidshub.net/news/556479/navy-expands-3d-printing-frontline-fleet-operations-2025) (NSWC Carderock / NAVSEA via DVIDS, 2026-01-21) | US-gov public domain | Navy's 2025 review calls the installation a 'giant leap' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Two HII photos (S1). Photo 2 shows the finished part held at chest height; with an adult head (chin to crown, about 230 mm) spanning about 130 px, the scale is about 1.77 mm/px, giving a height of about 177 mm (100 px), a funnel about 110 mm across (62 px) and a cup about 85 mm across and 52 mm tall. Photo 1 (as printed, on the plate with five witness bars) gives the arrangement: a funnel narrowing to an angled outlet stub, a circular lip tilted about 18 deg to the funnel axis, and a cylindrical cup on the lip with a four-spoke cross strainer and a short central post. The machine behind the group in photo 2 is labeled DMP Flex 350 (3D Systems' laser powder bed machine).

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `height` | 177 mm | S1 photo 2, scaled (100 px at 1.77 mm/px) | +-35 mm |
| `cone_top_d` | 110 mm | S1 photo 2, scaled (62 px) | +-22 mm |
| `cone_h` | 85 mm | S1 photos 1 and 2: the funnel is about half the height | +-20 mm |
| `outlet_od` | 48.3 mm | est.: NPS 1-1/2 drain line (ASME B36.10 OD 48.3 mm); S1 photo 1 shows the outlet about 0.45 of the funnel top | +-10 mm |
| `outlet_len` | 22 mm | S1 photo 1: short outlet stub below the funnel | +-10 mm |
| `outlet_angle` | 25 deg | S1 photo 1: the outlet leaves the funnel at an angle | +-10 |
| `lip_od` | 122 mm | S1 photo 1: the circular lip is a little wider than the funnel top | +-25 mm |
| `lip_t` | 8 mm | est.: seating lip for the deck fitting | +-3 mm |
| `lip_tilt` | 18 deg | S1 photo 1: the lip and cup are tilted against the funnel axis | +-8 |
| `cup_od` | 85 mm | S1 photo 2, scaled (48 px) | +-17 mm |
| `cup_h` | 52 mm | S1 photo 2, scaled (about 30 px above the lip) | +-12 mm |
| `wall` | 4 mm | est.: cast CuNi drain wall replaced by the print (S1) | +-1.5 mm |
| `spoke_w` | 9 mm | S1 photos: four-spoke cross strainer at the cup mouth | +-3 mm |
| `post_d` | 14 mm | S1 photo 1: central post on the cross | +-4 mm |
| `post_h` | 28 mm | S1 photo 1: post stands about a third of the cup height above the cross | +-8 mm |

## What the evidence pins down

- copper-nickel deck drain assembly replacing a CuNi casting, for SSN 802, printed 2023, installed by 2025 (S1, S2)
- funnel with an angled outlet, a tilted lip, a cup with a four-spoke cross and a central post (S1 photos)
- printed on a 3D Systems DMP Flex 350 laser powder bed machine (machine visible in S1 photo 2)

## Still guessed

- every dimension to +-20 %
- wall thicknesses
- how the drain mounts in the deck
- **Plausible, not from evidence:** 4 mm walls
- **Plausible, not from evidence:** NPS 1-1/2 outlet
- **Plausible, not from evidence:** the cup's inside depth and the joint between cup and funnel
- **Plausible, not from evidence:** CuNi 70/30 as the stand-in grade (the sources say copper-nickel only)

## Model and FT-1

- Bounding box 118.4 × 122.0 × 193.2 mm, volume 190.2 cm³ (1700.5 g in CuNi 70/30 (C71500) by handbook density; 507.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.127x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0929 (up axis x, height 118.43 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.127 (up axis x, height 118.43 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.108 (up axis x, height 118.43 mm)
- Fine features: none flagged
- Full-size section that fits: the cup with its cross strainer and post, cut 11 mm below the mouth, fits the D40 plate only at 0.4x; at full size, a 108 x 47 x 11 mm slab through the lip and the funnel wall fits T3

## Printing it on FT-1

The whole drain (about 120 x 120 x 180 mm) is far larger than FT-1's beds: about 0.09x fits T3 lying down (0.13x on D40). The useful full-size piece is a T3 slab (108 x 47 x 11 mm) through the tilted lip and the 4 mm funnel wall, which tests a copper-nickel thin wall and an inclined lip; for AlSi10Mg first, print the cup's top 11 mm with the cross and post at about 0.29x on the D40 plate (the 120 mm lip sets the scale).
