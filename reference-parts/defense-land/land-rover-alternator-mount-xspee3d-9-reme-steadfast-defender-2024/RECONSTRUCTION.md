# Military Land Rover alternator mount, cold-spray printed in the field (9 Theatre Support Battalion REME, Steadfast Defender 2024): reconstruction

Bracket that carries the alternator's lower pivot on the engine of a British Army Land Rover (Wolf/Defender), so the alternator can swing on its pivot bolt to tension the drive belt. During NATO Exercise Steadfast Defender in spring 2024, 9 Theatre Support Battalion REME printed it on a containerized XSPEE3D at Sennelager, Germany, and machined and fitted it; the Army is using the printer to keep older vehicles such as the Land Rover running (S1, S2).

Catalog row `land-rover-alternator-mount-xspee3d-9-reme-steadfast-defender-2024` in [`../catalog.md`](../catalog.md). Process Cold spray AM (SPEE3D XSPEE3D), heat treated and machined, material Al 6061. **Fidelity C**: shape and size read from the British Army's photo of the machined mount fitted in a Land Rover engine bay (S1), scaled from its two M8 fixing bolts' heads and the alternator's pivot bolt (about 0.24 mm/px, +-15 %): a block with two vertical bores that open into front slots, a floor with a bolt hole under each, and the pivot bolt running through it. The block's bottom edge and its back are hidden. The alloy is not published; the machined part is aluminum-colored and SPEE3D's aluminum feedstock is 6061, so Al 6061 is assumed.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`land-rover-alternator-mount-xspee3d-9-reme-steadfast-defender-2024.step`](land-rover-alternator-mount-xspee3d-9-reme-steadfast-defender-2024.step), [`land-rover-alternator-mount-xspee3d-9-reme-steadfast-defender-2024.stl`](land-rover-alternator-mount-xspee3d-9-reme-steadfast-defender-2024.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [British Army 3D printing spare parts in the field for the first time at Ex Steadfast Defender](https://3dprintingindustry.com/news/british-army-3d-printing-spare-parts-in-the-field-for-the-first-time-at-ex-steadfast-defender-230340/) (3D Printing Industry, 2024-05-15) | copyrighted, cited only (photo kept out of the repo) | photo 'An engine bay of a military Land Rover showing a 3D printed metal mount for its alternator. Photo via the British Army.' (2560 x 1922 px): a machined aluminum block between the alternator's mounting ears, the alternator's pivot bolt through it, fixed down by two flanged hex bolts seated in vertical bores; shape, proportions and scale are read from it |
| S2 | [World-leading 3D printer used by British Army in the field for first time](https://www.gov.uk/government/news/world-leading-3d-printer-used-by-british-army-in-the-field-for-first-time) (UK Ministry of Defence (gov.uk), 2024-05-13) | Crown copyright (OGL v3.0 text), cited only | the XSPEE3D at the Field Army Additive Manufacturing Concentration, Sennelager; heat treating, milling and finishing; 'currently being used to maintain older vehicles such as the Land Rover' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 shows the machined mount fitted between the alternator's mounting ears: the pivot bolt runs left to right
   through three lugs, and two flanged hex bolts sit on the floors of two vertical bores whose circles break out
   through the front face as slots (room for a socket).
2. The bolt heads (about 55 px across flats) and the pivot bolt (about 35 px) read as M8 at about 0.24 mm/px; the
   bores' ellipses (160 x 75 px) give a camera about 28 deg above the top face.
3. At that scale: block about 115 wide, 105 tall and 45 deep; bores 38 mm with floors 30 mm up; slots 24 mm wide;
   the pivot axis 18 mm below the top and 12 mm behind the front.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `width` | 115 mm | S1 photo, the front face spans about 505 px at about 0.24 mm/px (M8 bolt heads and pivot bolt for scale) — sets the scale of the rest | +-15 % |
| `height` | 105 mm | S1, about 440 px tall corrected for the 28 deg view; where the block ends and the engine bracket begins is unclear, so taken a little short | +-20 % |
| `depth` | 45 mm | S1, the top face reads about 90 px front to back at 28 deg elevation | +-20 % |
| `bore_d` | 38 mm | S1, two vertical bores about 160 px across, for a socket on the fixing bolts | +-15 % |
| `slot_w` | 24 mm | S1, each bore breaks through the front face in a slot about 95-110 px wide | +-20 % |
| `floor_z` | 30 mm | S1, the bolt heads seat about 0.3 of the height up from the bottom | +-30 % |
| `bolt_hole` | 9 mm | est.: M8 clearance for the fixing bolts | +-1 mm |
| `pivot_d` | 8.5 mm | S1, the alternator's pivot bolt (about 8 mm) passes through the block left to right | +-1.5 mm |
| `pivot_down` | 18 mm | S1, the pivot bolt's axis sits about 55 px below the top edge | +-30 % |
| `pivot_in` | 12 mm | S1, and about 12 mm behind the front face (est.) | +-40 % |
| `lug_x` | -28 mm | S1, the left bore's center sits about 0.25 of the width left of center | +-20 % |
| `lug_x2` | 25 mm | S1, the right bore's center about 0.22 of the width right of center | +-20 % |

## What the evidence pins down

- a machined aluminum block seated between the alternator's mounting ears, carrying the alternator's pivot bolt through three lugs (S1)
- two vertical bores, opened to the front as slots, each with a flanged hex bolt on its floor fixing the block to the engine (S1)
- about 115 mm wide (S1, scaled from the M8 bolts)

## Still guessed

- height and depth to +-20 %
- the alloy (Al 6061 assumed)
- the original part it replaces (likely a cast bracket)
- **Plausible, not from evidence:** the hidden back and bottom faces as plain flats
- **Plausible, not from evidence:** the stepped lower right corner seen in S1 (left off)
- **Plausible, not from evidence:** edge breaks

## Model and FT-1

- Bounding box 115.0 × 45.0 × 105.0 mm, volume 377.2 cm³ (1018.5 g in Al 6061 by handbook density; 1007.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.244x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.244 (up axis y, height 45.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.23 (up axis y, height 45.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.143 (up axis z, height 105.0 mm)
- Fine features: none flagged
- Full-size section that fits: the top 11 mm of the block (the three lug tops, both bore openings and the pivot bore's upper half) is too wide for T3 at 115 mm; print one lug and bore, about 55 x 45 x 11 mm, flat on the T3 plate

## Printing it on FT-1

At about 115 x 45 x 105 mm the mount does not fit FT-1's beds whole; a 0.24x copy fits the T3 plate. The useful
full-size piece is one bore with its slot, floor and bolt hole and the neighboring lug, about 55 x 45 mm, in 11 mm
slices; the pivot bore (8.5 mm) is a good horizontal-hole test. The real part is cold-sprayed aluminum (6061
assumed); AlSi10Mg is the LPBF stand-in.
