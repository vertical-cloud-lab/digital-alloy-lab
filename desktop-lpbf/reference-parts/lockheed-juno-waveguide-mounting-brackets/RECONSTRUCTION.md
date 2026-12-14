# Juno waveguide bracket (EBM titanium, redrawn from Lockheed Martin's photo; scale estimated, palm size): reconstruction

Standoff bracket that holds a run of Juno's X-band telecom waveguide off the spacecraft structure: the base flange bolts to the structure with two screws and the waveguide's clamp screws into the two tapped holes on the top block. Juno's eight printed titanium brackets (Arcam EBM, machined after printing) were among the first printed metal parts to fly in deep space.

Catalog row `lockheed-juno-waveguide-mounting-brackets` in [`../catalog.md`](../catalog.md). Process EBM in the original (Arcam); LPBF here, material Ti-6Al-4V. **Fidelity D**: the shape and every proportion now come from Lockheed Martin's photo of one bracket as built and as machined (S7, S8): stadium top block with two tapped holes, cross-shaped column with a pocket on each side of the web, stadium base flange with two holes. Nothing in the photo or the text has a known size, so the absolute scale (0.225 mm/px, base 76 mm) is an estimate from 'palm size' (S3) cross-checked by the base holes coming out at a #10 clearance; the grade stays D until a stated size or thread turns up.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`lockheed-juno-waveguide-mounting-brackets.step`](lockheed-juno-waveguide-mounting-brackets.step), [`lockheed-juno-waveguide-mounting-brackets.stl`](lockheed-juno-waveguide-mounting-brackets.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S2 | [Juno launches with 3D-printed parts](https://www.digitalengineering247.com/article/juno-launches-with-3d-printed-parts) (Digital Engineering 24/7 (trade press), 2011) | copyrighted, cited only | Lockheed Martin quoted: 'a set of eight titanium waveguide brackets' used 'to attach the waveguide'; flown 1.7 billion miles; the article does not name the process |
| S3 | [Juno spacecraft page](https://www.lockheedmartin.com/en-us/products/juno.html) (Lockheed Martin, n/a) | copyrighted, cited only | states a dozen printed waveguide brackets in titanium alloy; 'small enough to fit in the palm of your hand' (via search summaries) |
| S4 | [Juno host catalog: telecommunications subsystem](https://pds.nasa.gov/data/pds3/releases/latest/2024/202402-juno/zzold/HOST.CAT) (NASA Planetary Data System, 2024) | US-gov public domain | X-band uplink and downlink (Ka-band carrier only) through a 2.5 m HGA and other antennas; two 25 W X-band TWTAs, five waveguide transfer switches and two X-band diplexers: the waveguide plumbing is X band |
| S5 | [WR-112 rectangular waveguide (7.05-10 GHz): inner 28.50 x 12.62 mm, wall 1.63 mm (0.064 in)](https://en.wikipedia.org/wiki/Waveguide_(radio_frequency)) (industry standard (EIA WR-112 / WG15), n/a) | standard dimensions (cited only) | context only: the X-band guide the brackets carry (not used for the bracket's shape any more) |
| S6 | [Juno's 3D printed parts survive trip to Jupiter](https://www.fabbaloo.com/2016/07/junos-3d-printed-parts-survive-trip-to-jupiter) (Fabbaloo, 2016-07) | copyrighted, cited only | the brackets were made on an Arcam electron beam melting machine (search summary) |
| S7 | [Additive Manufactured Components Reach Jupiter (photo: one bracket as built and as machined, side by side)](https://additivemanufacturing.media/articles/additive-manufactured-components-reach-jupiter) (Additive Manufacturing magazine (Gardner Business Media); photo Lockheed Martin, 2016-07-05) | copyrighted, cited only (photo kept in the lab's private cache; the page refuses the runner, 403) | the topology and every proportion: top block, cross-shaped column with side pockets, base flange, the two tapped holes on top and the two base holes; read in pixels and scaled with the estimated 0.225 mm/px |
| S8 | [Juno's 3D-printed parts survive trip to Jupiter](https://www.engineering.com/?p=17361) (engineering.com, 2016-07) | copyrighted, cited only | the same photo captioned '3D-printed waveguide bracket before and after post-processing (Image courtesy of Lockheed Martin)'; Arcam EBM machine with an 8 x 8 x 14 in build envelope, brackets stacked in it for batch builds; about 50 % cost and time savings |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Topology and proportions from Lockheed Martin's photo of one bracket as built (left) and machined (right) (S7,
   the same photo in S8). The machined part is the flown shape, so it is the one measured. The two parts were
   photographed from opposite sides: the top block overhangs the column at the left in one and at the right in the
   other, and the pockets show on both faces.
2. Camera elevation about 30 deg from the base holes' ellipses (aspect ratio about 0.5). Horizontal lengths on the
   front face are read directly; heights are divided by cos 30 deg and front-to-back depths by sin 30 deg.
3. Scale (est.): base flange 338 px tip to tip taken as 76 mm, so that the bracket is 'small enough to fit in the
   palm of your hand' (S3); at 0.225 mm/px the base holes come out at 5.2 mm, a #10 screw clearance, which
   supports it. Every length scales with this (+-20 %).
4. Drawn: base flange 76 x 20 x 2.3 mm (stadium) with two 5.2 mm holes 59 mm apart; column 43 mm long and 22 mm
   tall, its 3.6 mm web pocketed on both faces either side of a 3.4 mm rib, the pockets running out through the
   ends with 3 mm corners at the rib; top block 49.5 x 11.3 x 17 mm (stadium), offset 6 mm toward its overhanging
   end, with two #8-32 tap-drill holes 28.6 mm apart.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `base_l` | 76 mm | S7 photo, machined bracket's base flange 338 px tip to tip; sets the scale (est.: 'small enough to fit in the palm of your hand' (S3), and the base holes then come out at a #10 screw clearance) | +-20 % |
| `base_w` | 20 mm | S7 photo, flange depth read at its ends (74 px) and next to the column (100 px, through the 30 deg foreshortening): 17-22 mm, mid value | +-25 % |
| `base_t` | 2.6 mm | S7 photo, 9-10 px at the flange's front edge (machined; the as-built flange is about three times thicker, machining stock) | +-30 % |
| `base_hole` | 5.2 mm | S7 photo, base holes 22-24 px across (a #10 clearance at this scale) | +-25 % |
| `base_hole_pitch` | 59.4 mm | S7 photo, 264 px between the base hole centers | +-20 % |
| `col_l` | 42.8 mm | S7 photo, column 190 px long, flush with the top block's left end in the machined view and with its right end in the as-built view (photographed from the other side) | +-20 % |
| `col_h` | 22.1 mm | S7 photo, column face 85 px tall below the top block | +-25 % |
| `web_t` | 3.6 mm | est.: the central web behind the pockets; the photo shows deep pockets on both faces but not their depth | +-1.5 |
| `rib_t` | 3.4 mm | S7 photo, transverse rib about 15 px wide in the machined view | +-40 % |
| `pocket_r` | 3.1 mm | S7 photo, the pocket's rounded corner next to the rib (about 14 px) | +-40 % |
| `top_l` | 49.5 mm | S7 photo, top block 220 px end to end (stadium in plan) | +-20 % |
| `top_w` | 11.2 mm | S7 photo, top face 25 px deep, foreshortened by sin 30 deg | +-30 % |
| `top_h` | 17.1 mm | S7 photo, top block's front face 66 px tall | +-25 % |
| `top_offset` | 6.3 mm | S7 photo, the top block's center sits 28 px off the base's center toward the end where it overhangs the column (29 px the other way in the as-built view, taken from the other side) | +-40 % |
| `tap_pitch` | 28.6 mm | S7 photo, 127 px between the two tapped holes, centered on the block | +-20 % |
| `tap_drill` | 3.45 mm | est.: #8-32 tap drill (the tapped holes image about 20 px across inside their chamfers, 4.5 mm at this scale; thread not stated) | +-0.8 |
| `tap_depth` | 9 mm | est.: blind tapped holes about 2 diameters deep | +-3 |

## What the evidence pins down

- topology from the photo (S7): stadium top block with two tapped holes on its top face, a column whose central web has a pocket on each face split by a transverse rib, a stadium base flange with one hole at each end; the top block overhangs the column at one end
- proportions to about +-10 % (length of base, column and top block, heights, hole pitches), read from the machined part with a 30 deg camera elevation from the base holes' ellipses
- titanium alloy, Arcam EBM, eight brackets that attach the X-band waveguide (S2, S4, S6, S8)
- the flown part is machined all over from a near-net EBM blank (as-built vs machined in S7)

## Still guessed

- the absolute size (no scale in the photo; 'palm size' only)
- the alloy grade (Ti-6Al-4V is Arcam's standard titanium)
- how the waveguide fixes to the top block (a strap or clamp on the two tapped holes is likely; not shown)
- the faces hidden in the photo
- **Plausible, not from evidence:** the absolute scale (every length scales with it, +-20 %)
- **Plausible, not from evidence:** the web thickness and pocket depth
- **Plausible, not from evidence:** the tapped holes' thread (#8-32 tap drill drawn) and depth
- **Plausible, not from evidence:** the fillets between the web, the flange and the top block, and the spot faces around the base holes (seen in the photo, not drawn)

## Model and FT-1

- Bounding box 76.0 × 20.0 × 41.8 mm, volume 16.5 cm³ (73.1 g in Ti-6Al-4V by handbook density; 44.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.55x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.55 (up axis y, height 20.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.438 (up axis y, height 20.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.274 (up axis z, height 41.8 mm)
- Fine features: none flagged
- Full-size section that fits: the base flange, the column and the rib cut at 11 mm height (about 76 x 20 x 11 mm, holes and pockets included), full size on the T3 plate

## Printing it on FT-1

The bracket is about 76 x 20 x 41 mm at the estimated scale: it fits the T3 plate's footprint lying on its side
(76 x 41 mm) but is 20 mm thick there against 11 mm builds; standing up it is 41 mm tall. Full-size option: the
lower 11 mm (flange, the pocketed column and the rib) on the T3 plate, which tests the 2.3 mm flange, the 3.6 mm web
and the pocket corners. Whole part: about 0.55 scale on the T3 plate lying on its side. The original was
electron-beam melted (Arcam) and machined all over; Ti-6Al-4V is not an FT-1 alloy yet, so use AlSi10Mg as a
stand-in.
