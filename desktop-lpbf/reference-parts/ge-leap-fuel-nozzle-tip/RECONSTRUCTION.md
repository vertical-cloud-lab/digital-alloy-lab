# GE/CFM LEAP additive fuel nozzle tip (inner injector body, D-grade reconstruction): reconstruction

Tip of the LEAP engine's fuel nozzle (18-19 per engine): its pilot and main fuel passages and air swirlers make the fuel spray that burns in the TAPS combustor. GE prints it in one piece instead of about 20 brazed and welded parts, 25 % lighter and five times more durable (S1).

Catalog row `ge-leap-fuel-nozzle-tip` in [`../catalog.md`](../catalog.md). Process LPBF, material cobalt-chrome (S8 names CoCr; GE9X's near-identical tip is CoCr). **Fidelity D**: front-face diameters are scaled from CFM's photo of the whole nozzle (S7) via its fuel fittings, assumed -4 (+-25 %), and agree with 'walnut-sized' (S1) only if the printed tip is the inner injector body inside the outer mixer cup, which is our reading of S1's caption, not a stated fact. The body length is hidden and estimated. Internal features follow GE's TAPS patent (S8), whose hole and wall sizes are stated, but GE does not tie the patent to the LEAP tip.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-leap-fuel-nozzle-tip.step`](ge-leap-fuel-nozzle-tip.step), [`ge-leap-fuel-nozzle-tip.stl`](ge-leap-fuel-nozzle-tip.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The transformation: the 3D walnut-sized part that changed how GE builds jet engines](https://www.ge.com/news/reports/transformation-3d-walnut-sized-part-changed-way-ge-aviation-builds-jet-engines) (GE Aerospace, 2018) | copyrighted, cited only | walnut-sized, small enough to hold in a palm; one piece replacing about 20 brazed and welded parts; 25 % lighter; the tip sits inside a ring section (photo caption) |
| S7 | [Photo: 'A 3D-printed fuel nozzle for the LEAP' (image credit CFM International), in 'The FAA cleared the first 3D printed part to fly in GE jet engines'](https://www.ge.com/news/sites/default/files/Reports/uploads/2015/04/14193347/tumblr_inline_nmtb8sXUfK1qzgziy_540.jpg) (GE Reports / CFM International, 2015-04-14) | copyrighted, cited only (copy in the private vendor cache, not committed) | the whole LEAP fuel nozzle: tip cup with concentric front rings, stem, four-hole flange and two 37 deg flared fuel fittings; front-face diameters scaled from the fittings |
| S8 | [US 8,806,871 B2, Fuel nozzle (unitary conduit, swirler, distributor, venturi and centerbody made by laser sintering; TAPS nozzles)](https://patents.google.com/patent/US8806871B2/en) (General Electric (Google Patents), 2014-08-19) | US patent (public domain drawings) | internal layout (figs. 2-4, 18) and stated sizes: insulation gaps 0.015-0.025 in, CoCr heat shield 0.030-0.060 in thick, centerbody with three rows of 60-80 openings of 0.020-0.030 in, heat-shield cooling holes 0.026-0.030 in (50-70 per row); a GE TAPS nozzle, not confirmed by GE as the LEAP tip |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S7 (CFM's photo of the whole LEAP nozzle) shows the tip cup with concentric front rings, the stem, the flange and
   two 37 deg flared fuel fittings. Taking the fittings as -4 (7/16-20 thread, about 31 px) gives 0.358 mm/px.
2. Front-face diameters read off the face ellipses (major axes): outer mixer cup 207 px (74 mm), inner injector face
   117 px (42 mm), pilot lip 55 px (20 mm), pilot tip 25 px (9 mm), central orifice about 12 px (4 mm).
3. S1 calls the printed tip walnut-sized and its photo caption puts the tip inside a ring section, so the printed part is
   read as the 42 mm inner body; the cup is not modeled.
4. Internal layout and feature sizes follow GE's TAPS patent S8 (laser-sintered unitary distributor and centerbody):
   a closed main fuel gallery wrapped by a 0.5 mm insulation gap, a 1.1 mm front wall, and one row of 64 openings of
   0.64 mm drawn for its three rows of 60-80.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `fitting_thread` | 11.1125 mm | assumed -4 (7/16-20) 37 deg flared fitting; about 31 px in S7 — sets the photo scale, 0.358 mm/px; a -3 or -6 fitting would scale everything by 0.86 or 1.29 | +-20 % (dash size) |
| `cup_od` | 74.106 mm | S7, outer mixer cup 207 px (major axis of the face ellipse); not modeled, see note — if the printed tip is the whole cup, the part is about 74 mm across, not walnut-sized | +-25 % |
| `body_od` | 41.886 mm | S7, inner injector face 117 px across, inside the cup; consistent with 'walnut-sized' (S1) | +-25 % |
| `pilot_lip_od` | 19.69 mm | S7, bright inner ring 55 px | +-25 % |
| `pilot_tip_od` | 8.95 mm | S7, innermost ring 25 px | +-30 % |
| `pilot_orifice` | 4.296 mm | S7, central dark hole about 12 px | +-40 % |
| `body_len` | 30 mm | est.: hidden in S7; walnut-like proportions (S1) | +-10 mm |
| `stem_od` | 14 mm | est.: stub where the tip joins the stem (S7 shows the stem about 0.35 of the cup width) | +-4 mm |
| `stem_len` | 8 mm | est. | +-4 mm |
| `row_holes` | 64 count | S8, 60-80 openings per centerbody row (one of the three rows drawn) | +-10 |
| `row_hole_dia` | 0.635 mm | S8, openings 0.020-0.030 in (stated) | +-0.13 mm |
| `ins_gap` | 0.508 mm | S8, insulation gaps 0.015-0.025 in (stated) | +-0.13 mm |
| `shield_t` | 1.143 mm | S8, CoCr heat shield 0.030-0.060 in (stated); used for the front wall | +-0.4 mm |
| `gallery_w` | 2 mm | est.: main fuel gallery radial width | +-1 mm |
| `feed_dia` | 2.5 mm | est.: pilot and main fuel feeds from the stem | +-1 mm |

## What the evidence pins down

- front-face ring diameters relative to the fuel fittings: body about 42 mm, pilot lip about 20 mm, pilot tip about 9 mm (S7, +-25 %)
- feature sizes of GE's laser-sintered TAPS nozzle: 0.5-0.76 mm openings, 0.38-0.64 mm insulation gaps, 0.76-1.5 mm CoCr heat shield (S8, stated)

## Still guessed

- which part of the nozzle is the printed one-piece tip (inner body, about 42 mm, or the whole cup, about 74 mm)
- the fitting dash size behind the scale
- the real pilot and main fuel circuits and their 14 passages (S1), the swirlers and the length
- **Plausible, not from evidence:** the body length, the stem stub and the conical front recess
- **Plausible, not from evidence:** the gallery, the feeds and the insulation gap's placement (sizes from S8, layout est.)
- **Plausible, not from evidence:** one row of 64 openings standing for S8's three rows

## Model and FT-1

- Bounding box 41.9 × 41.9 × 38.0 mm, volume 34.2 cm³ (None g in cobalt-chrome (S8 names CoCr; GE9X's near-identical tip is CoCr) by handbook density; 91.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.395x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.289 (up axis z, height 38.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.395 (up axis z, height 38.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.395 (up axis z, height 38.0 mm)
- Fine features: smallest wall 0.201 mm at 0.395 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.635 mm full size: near FT-1's resolution (< 0.8 mm, est.); smallest channel/hole 0.251 mm at 0.395 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the front 14 mm of the tip (pilot boss, lip, recess and the opening row) at full size on the D40 plate

## Printing it on FT-1

At about 42 mm across and 38 mm long (with the stem stub) the tip is too tall for FT-1's 15 mm builds and slightly
wider than the D40 plate's usable 35.8 mm. A full-size slice of the front 14 mm at 0.85x fits the D40 plate; full-size
pilot features fit the D25 sleeve. The patent's 0.64 mm openings are near FT-1's resolution and the 0.5 mm insulation
gap is near its limit; a closed gap cannot be cleared of powder, so print it as an open slot or leave it out.
