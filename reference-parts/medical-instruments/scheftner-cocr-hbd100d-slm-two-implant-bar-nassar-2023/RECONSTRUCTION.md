# SLM CoCr custom bar over two parallel implants 14 mm apart (Scheftner Co-Cr powder, Hanbang HBD 100D; in-vitro fit study): reconstruction

A one-piece CoCr bar that splints two implants and gives a removable overdenture something to clip onto. S1 printed ten of them by SLM to compare their fit on the implants with cast and milled bars: the SLM bars' micro-gap at the implant was 4.98 um, between milled (3.22 um) and cast (7.95 um).

Catalog row `scheftner-cocr-hbd100d-slm-two-implant-bar-nassar-2023` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material CoCr. **Fidelity C**: S1 states the layout: two parallel 4 mm implants 14 mm apart. Its Fig. 1, a CAD drawing of the bar on the implants, scaled against the 4 mm implants, gives a round 3.6 mm bar between two 3.8 mm cylinders 6.7 mm tall, the bar's top just under theirs. The conical post, the screw channel and its seat are estimated. Fig. 1 draws the implants about 10 mm apart; the model keeps the stated 14 mm.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`scheftner-cocr-hbd100d-slm-two-implant-bar-nassar-2023.step`](scheftner-cocr-hbd100d-slm-two-implant-bar-nassar-2023.step), [`scheftner-cocr-hbd100d-slm-two-implant-bar-nassar-2023.stl`](scheftner-cocr-hbd100d-slm-two-implant-bar-nassar-2023.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Accuracy of fit for cobalt-chromium bar over two implants fabricated with different manufacturing techniques: an in-vitro study (BMC Oral Health 23:946)](https://doi.org/10.1186/s12903-023-03700-w) (Nassar HI, Fateen A, 2023-11-29) | CC BY 4.0 (cited only; no figure reproduced) | Methods: two Neobiotic IS-II active bone-level implants (internal Morse taper over a hex), 4 mm x 10 mm, parallel, 14 mm apart, 3 mm left exposed above an 8 x 18 x 8 mm resin block; bar designed in 3Shape on scan bodies, screw-retained into the implants' internal connection (abutment screws tightened to 30 N(cm)); SLM on an HBD 100D, 200 W, 1200 mm/s, 0.03 mm hatch, 30 um layers; argon heat treatment to 1000 C. Fig. 1: CAD drawing of the bar on the implants (a round rod between two cylinders); Fig. 2: section of one cylinder on its implant with the abutment screw; Fig. 3: SEM sections. The bar's dimensions are not stated; the figures were read from the publisher's image server |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 places two 4 mm bone-level implants parallel and 14 mm apart in a resin block with 3 mm of each left exposed,
   and screws the bar directly into their internal Morse taper connections. The model's origin is midway between the
   implant axes on the platform plane; the axes are at x = +-7 mm.
2. Each implant position gets a revolved cylinder 3.8 mm across and 6.7 mm tall standing on the 4 mm platform, as
   S1's Fig. 1 draws it against the 4 mm implants, with a conical post below the platform (3.0 mm at the top, 11 deg
   taper, 1.8 mm long, est.) that engages the implant, as in S1's Fig. 2.
3. The bar is a round 3.6 mm rod between the two axes, its top 0.15 mm under the cylinders' tops (S1 Fig. 1). Its
   underside is about 3 mm above the platform, clear of the block surface.
4. Each cylinder is bored for its abutment screw: a 2.5 mm access hole from the top down to a seat 1.2 mm above the
   platform, then a 1.8 mm shank hole through the post.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `implant_spacing` | 14 mm | S1 Methods (stated): two parallel implants 14 mm apart (taken center to center) | +-0.2 mm |
| `implant_dia` | 4 mm | S1 Methods (stated): implants 4 mm in diameter; the scale for S1's Fig. 1 and 2 (212 and 312 px across their collars) | exact |
| `sleeve_od` | 3.8 mm | S1 Fig. 1 and Fig. 2, scaled from the 4 mm implant: each cylinder is a little narrower than the implant's collar (195 px against 212 px; 290 px against 312 px) | +-0.2 mm |
| `sleeve_h` | 6.7 mm | S1 Fig. 1, scaled from the 4 mm implant: cylinders 340 px tall above the collar | +-0.4 mm |
| `bar_dia` | 3.6 mm | S1 Fig. 1, scaled from the 4 mm implant: the bar is a round rod 185 px across | +-0.2 mm |
| `bar_top_gap` | 0.15 mm | S1 Fig. 1: the bar's top sits just below the cylinders' tops (about 5 px) | +-0.1 mm |
| `post_top_dia` | 3 mm | est.: top of the conical post that engages the implant's internal Morse taper (typical for a 4 mm conical-connection implant) | +-0.3 mm |
| `post_len` | 1.8 mm | est.: depth of the post in the implant's internal cone | +-0.5 mm |
| `post_half_angle` | 5.5 deg | est.: an 11 deg Morse taper (5.5 deg a side), common for internal conical connections; S1 says only 'internal morse connection' | +-2 deg |
| `access_dia` | 2.5 mm | est.: screw-access channel for a 2.3-2.4 mm abutment-screw head | +-0.3 mm |
| `shank_dia` | 1.8 mm | est.: clearance for an M1.6-M2 abutment screw through the post | +-0.2 mm |
| `seat_z` | 1.2 mm | est.: height of the screw-head seat above the implant platform | +-0.5 mm |
| `top_chamfer` | 0.1 mm | est.: broken top edge of each cylinder (S1 Fig. 1 shows a sharp edge) | +-0.1 mm |

## What the evidence pins down

- two screw-retained cylinders on parallel axes 14 mm apart, each on a 4 mm implant, joined by one straight bar (S1)
- a round 3.6 mm bar between 3.8 mm cylinders 6.7 mm tall, its top flush with theirs (S1 Fig. 1, scaled)
- screw retention directly into the implants' internal (Morse taper) connection, no separate abutments (S1, Fig. 2)
- the build: HBD 100D, 200 W, 1200 mm/s, 30 um layers, then argon heat treatment at 1000 C (S1)

## Still guessed

- the implant spacing as drawn: Fig. 1 shows about 10 mm, the text states 14 mm (used)
- the screw size, seat height and the post's exact taper and length
- the build orientation and supports (not stated)
- **Plausible, not from evidence:** the conical post (11 deg taper, 1.8 mm long) under each cylinder; the implant's hex below the cone is not drawn
- **Plausible, not from evidence:** the screw channel: 2.5 mm access, a seat 1.2 mm above the platform, 1.8 mm shank hole
- **Plausible, not from evidence:** a sharp-edged cylinder top (0.1 mm chamfer)

## Model and FT-1

- Bounding box 17.8 × 3.8 × 8.5 mm, volume 0.2 cm³ (1.8 g in CoCr by handbook density; 0.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 2.9 (up axis y, height 3.8 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.86 (up axis y, height 3.8 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.17 (up axis z, height 8.5 mm)
- Fine features: none flagged
- Full-size section that fits: the whole bar at full size: about 17.8 x 3.8 x 8.5 mm, on any FT-1 bed

## Printing it on FT-1

At about 17.8 x 3.8 x 8.5 mm (posts included) the whole bar fits FT-1 at full size on every bed: lying on its side on the T3 plate,
or upright (posts down, on supports) on the D40 plate or D25 sleeve. Dental labs usually tilt bars so the implant
seats and the screw seats do not face down; printed upright the screw-head seats are flat overhangs inside the
channels and need either a 45 deg countersink in the design or supports. The thinnest wall is the post's tip (about
0.4 mm around the shank hole), near FT-1's resolution; the 1.8 mm shank hole is well above it. CoCr is the real
alloy; 316L or 17-4PH are FT-1's stand-ins until a CoCr powder is run.
