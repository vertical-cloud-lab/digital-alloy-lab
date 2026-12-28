# GE T901 front frame and B-sump (drawn to the Army photos): reconstruction

Two printed parts of the T901, GE's turboshaft for the Army's Black Hawk and Apache upgrade (Improved Turbine Engine Program): the front frame, the engine's largest additive part, a structural casing with a stud deck, a central hub and mount pads, built in two pieces because it is taller than the qualified printer's z height; and the lubrication-system B-sump, a ribbed conical bearing-sump housing with oil tubes that replaces more than 50 T700 parts and is 20% lighter (S1).

Catalog row `ge-t901-b-sump-front-frame` in [`../catalog.md`](../catalog.md). Process LPBF (DMLM), material not named. **Fidelity D**: the shapes follow the two US Army photos (S1 Figures 6 and 3), but neither photo has an object of stated size. The front frame's size is an estimate bounded by the engine's 640-660 mm diameter (S3, itself an estimate) and its proportions are read from Fig. 6; the B-sump is scaled from tube fittings assumed to be 1/4 in, so both stay grade D. Walls, holes, struts and internal layout are estimates.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ge-t901-b-sump-front-frame.step`](ge-t901-b-sump-front-frame.step), [`ge-t901-b-sump-front-frame.stl`](ge-t901-b-sump-front-frame.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Additive manufacturing and the U.S. Army's Improved Turbine Engine](https://www.army.mil/article/248519/additive_manufacturing_and_the_u_s_armys_improved_turbine_engine) (U.S. Army, 2021-07-16) | US-gov public domain | the B-sump (Figure 3, one printed part replacing more than 50 T700 parts, 20% lighter) and the front frame (Figure 6, the T901's largest additive part, built in two pieces because it exceeds the qualified printer's z height); both photos are committed here; no dimensions |
| S3 | [General Electric T901 (General characteristics)](https://web.archive.org/web/20251219144728/https://en.wikipedia.org/wiki/General_Electric_T901) (Wikipedia, 2025-12-19) | CC BY-SA 4.0 (text, cited only) | engine length 48.2 in (1,220 mm) and diameter 25-26 in (640-660 mm), marked as estimates: the bound on the front frame's size |

Committed reference images (public domain or openly licensed only):

- [`ref-army-2021-07-16-t901-front-frame.jpg`](ref-army-2021-07-16-t901-front-frame.jpg): S1 Figure 6: the printed T901 front frame, axis vertical, stud deck up (S1; US Army photo, public domain (army.mil, 2021-07-16))
- [`ref-army-2021-07-16-t901-b-sump.jpg`](ref-army-2021-07-16-t901-b-sump.jpg): S1 Figure 3: the printed T901 B-sump on a fixture plate (S1; US Army photo, public domain (army.mil, 2021-07-16))

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Shapes: the front frame follows S1 Fig. 6 (barrel, bottom ring, stud deck, hub, side pad with five holes, three downward bosses, side and upright bosses); the B-sump follows S1 Fig. 3 (cone with ribs, neck, 12-lobe flange, inner band of holes, lugged base flange, six tube stubs).
2. Front frame scale: neither photo has an object of stated size. The engine's diameter is given as 640-660 mm (S3, an estimate), so the frame's largest width (over the side pad) is set at 500 mm, and the other sizes are proportions of that width read from Fig. 6 (the camera is only a few degrees above the deck, so heights are barely foreshortened).
3. B-sump scale: the tube stubs are taken as 1/4 in (6.35 mm) tubes, which makes the base about 260 mm across; heights are corrected for the roughly 25 deg downward view (the base ellipse is about 0.43 as tall as it is wide). An assumed fitting size keeps grade D.
4. Walls (4 mm frame, 3 mm sump), hole counts, struts and internal passages are estimates. The two parts are drawn side by side, 60 mm apart, for layout only.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `ff_dmax` | 500 mm | est.: largest width over the side pad; bounded by the engine's stated 640-660 mm diameter (S3, itself an estimate), which must contain the frame | +-80 mm |
| `ff_len` | 310 mm | S1 Fig. 6 (front frame photo), proportion read from the photo, scaled from ff_dmax: bottom ring to stud deck about 0.62 of the largest width | +-60 mm |
| `ff_barrel_d` | 460 mm | S1 Fig. 6 (front frame photo), proportion read from the photo, scaled from ff_dmax: barrel (scroll) about 0.92 of the largest width | +-80 mm |
| `ff_ring_od` | 300 mm | S1 Fig. 6 (front frame photo), proportion read from the photo, scaled from ff_dmax: bottom ring about 0.60 of the largest width | +-60 mm |
| `ff_ring_t` | 12 mm | est.: plausible for this part type, not published | +-4 mm |
| `ff_deck_od` | 370 mm | S1 Fig. 6 (front frame photo), proportion read from the photo, scaled from ff_dmax: stud deck about 0.74 of the largest width | +-60 mm |
| `ff_hub_od` | 80 mm | S1 Fig. 6 (front frame photo), proportion read from the photo, scaled from ff_dmax: central hub about 0.16 of the largest width | +-25 mm |
| `ff_hub_rise` | 35 mm | S1 Fig. 6 (front frame photo), proportion read from the photo, scaled from ff_dmax: hub stands about 0.07 of the largest width above the deck | +-15 mm |
| `ff_pad` | 85 mm | S1 Fig. 6 (front frame photo), proportion read from the photo, scaled from ff_dmax: flat side pad about 0.17 of the largest width, square, five holes | +-25 mm |
| `ff_studs` | 16 count | S1 Fig. 6: about 16 studs on the deck in uneven groups; drawn equally spaced | +-4 |
| `ff_stud_d` | 8 mm | est.: plausible for this part type, not published | +-2 mm |
| `ff_stud_len` | 28 mm | S1 Fig. 6 (front frame photo), proportion read from the photo, scaled from ff_dmax | +-10 mm |
| `ff_wall` | 4 mm | est.: plausible for this part type, not published | +-1.5 mm |
| `ff_ring_holes` | 36 count | S1 Fig. 6 shows a close row of small holes in the bottom ring; count est. | +-12 |
| `ff_struts` | 8 count | est.: plausible for this part type, not published (the struts are not visible in Fig. 6) | +-3 |
| `ff_drains` | 3 count | S1 Fig. 6: three downward bosses under the side pad | - |
| `bs_w` | 260 mm | est.: scaled from the tube fittings in S1 Fig. 3 taken as 1/4 in (6.35 mm) tubes; an assumed fitting size, so grade D | +-40 % |
| `bs_h` | 182 mm | S1 Fig. 3 (B-sump photo), proportion read from the photo (about 25 deg downward view allowed for), scaled from bs_w: height about 0.70 of the base width | +-40 % |
| `bs_neck_d` | 135 mm | S1 Fig. 3 (B-sump photo), proportion read from the photo (about 25 deg downward view allowed for), scaled from bs_w: neck about 0.52 of the base width | +-40 % |
| `bs_flange_d` | 159 mm | S1 Fig. 3 (B-sump photo), proportion read from the photo (about 25 deg downward view allowed for), scaled from bs_w: scalloped top flange about 0.61 of the base width | +-40 % |
| `bs_lobes` | 12 count | S1 Fig. 3: twelve lobes on the top flange (counted) | - |
| `bs_ribs` | 12 count | S1 Fig. 3: ribs from the neck down to the base flange, about 12 | +-2 |
| `bs_tubes` | 6 count | S1 Fig. 3: six tube stubs with fittings visible (some may be hidden) | +-2 |
| `bs_lugs` | 8 count | S1 Fig. 3: about five clamped lugs visible on the near side; 8 drawn equally spaced | +-2 |
| `bs_wall` | 3 mm | est.: plausible for this part type, not published | +-1 mm |
| `bs_jet_holes` | 36 count | S1 Fig. 3 shows a band of about 50-60 small holes inside the neck; 36 drawn | unknown |
| `bs_jet_d` | 3 mm | est.: plausible for this part type, not published | +-1 mm |
| `layout_gap` | 60 mm | layout only: the B-sump is drawn 60 mm beside the frame (not its place in the engine) | - |

## What the evidence pins down

- front frame: squat barrel with a bottom ring, a stud deck, a central hub standing above the deck, a square side pad with five holes and three downward bosses below it (S1 Fig. 6)
- B-sump: trumpet-shaped cone with about 12 ribs, a neck with a 12-lobe top flange, a band of small holes inside the neck, a lugged base flange and tube stubs with fittings (S1 Fig. 3)
- the front frame is the T901's largest additive part and is built in two pieces because it exceeds the qualified printer's z height; the B-sump replaces more than 50 T700 parts and is 20% lighter (S1)

## Still guessed

- every absolute size (no stated dimension or object of known size in either photo)
- the alloy (not named in S1)
- wall thicknesses, internal passages and the split plane
- where the B-sump sits in the engine (drawn beside the frame for layout only)
- **Plausible, not from evidence:** internal struts and hub of the front frame (not visible in Fig. 6)
- **Plausible, not from evidence:** the scroll bulges and raised veins of the frame's barrel drawn as a smooth revolved barrel
- **Plausible, not from evidence:** stud, hole, rib, lug and tube counts where the photo shows only part of the ring
- **Plausible, not from evidence:** B-sump wall thickness, the inner sleeve and its jet holes (Fig. 3 shows a band of small holes)
- **Plausible, not from evidence:** the two-piece split of the front frame (S1) is not drawn: neither the joint nor its height is public

## Model and FT-1

- Bounding box 812.0 × 479.6 × 345.0 mm, volume 6367.0 cm³ (None g in not named by handbook density; 16999.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0435x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0319 (up axis z, height 345.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0435 (up axis z, height 345.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0254 (up axis z, height 345.0 mm)
- Fine features: smallest wall 0.131 mm at 0.0435 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0.131 mm at 0.0435 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 60 mm sector of the B-sump's base flange, rib and cone wall at full size on T3

## Printing it on FT-1

The front frame (about 500 mm across) is about 13x the D40 plate (whole-part scale about 0.07) and the B-sump (about 260 mm across) about 6.5x (scale about 0.14). At full size, print a sector of the B-sump's cone with two ribs and a lug stub (3 mm wall) or a frame deck segment with two studs on T3.
