# M142 HIMARS crew cab roof (corrosion repaired by cold spray at Letterkenny Army Depot), typical panel: reconstruction

Crew cab roof of the M142 HIMARS launcher's truck (a vehicle part, not part of the launcher). Corrosion would have meant replacing the cab; Letterkenny Army Depot instead filled and blended the corroded area with hand-held cold spray, returning the vehicle to service (S1, S2, 2022). Approval: LEAD engineering under AMCOM, with ARL-developed military specifications for the process and powders (S3).

Catalog row `himars-cab-roof-floor-cold-spray-corrosion-repair-lead` in [`../catalog.md`](../catalog.md). Process Hand-held cold spray corrosion repair on the existing cab (commercial systems, model not stated), material Al 5083. **Fidelity D**: no photo or dimension of the roof or the repair is published; the panel is a typical cab roof sized inside the vehicle's published 2.44 m width (S4), with an estimated depth, sheet thickness and stiffeners. The cab's armor and the corroded area are not published and not modeled. The alloy is not stated: LEAD repairs several aluminum alloys and a high-hard steel (S2), and an aluminum armor alloy (5083) is assumed for mass.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`himars-cab-roof-floor-cold-spray-corrosion-repair-lead.step`](himars-cab-roof-floor-cold-spray-corrosion-repair-lead.step), [`himars-cab-roof-floor-cold-spray-corrosion-repair-lead.stl`](himars-cab-roof-floor-cold-spray-corrosion-repair-lead.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [(Breaking Defense report on Letterkenny Army Depot modernization and cold spray)](https://breakingdefense.com/?p=18038) (Breaking Defense, 2022-09-06) | copyrighted | text: replacing the HIMARS roof 'would've cost $750,000 and knocked the vehicle out of service for over a year'; 'The cold spray completed the roof in about a week for less than $2,000'; the deposit is harder than the armor; HIMARS and Patriot systems cold sprayed since March 2022. No part photo |
| S2 | [Army depot demos additive manufacturing advancements](https://www.army.mil/article/264105) (US Army (army.mil / DVIDS), 2023-02-17) | US-gov public domain | LEAD's cold spray demonstration (Feb 9, 2023); repairs cover several aluminum alloys and a high-hard steel; no part dimensions |
| S3 | [OIB Modernization in Action: The Impact of Cold Spray](https://www.army.mil/article/291282/oib_modernization_in_action_the_impact_of_cold_spray) (US Army (army.mil), 2025) | US-gov public domain | the HIMARS cabin floor repair; LEAD's program totals (13 parts repaired); ARL-developed military specifications standardize the cold spray process and powders |
| S4 | [Fact Sheet: High Mobility Artillery Rocket System](https://www.mindef.gov.sg/news-and-events/latest-releases/2011sep05-news-releases-00222/) (Singapore Ministry of Defence, 2011-09-05) | government fact sheet | overall dimensions 6.94 x 2.44 x 3.18 m (L x W x H); Increased Crew Protection cabin for a crew of three |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. The roof is drawn as a rounded-corner tray 2.2 x 1.5 m with a 6 mm sheet, a 60 mm turned-down edge flange and two
   transverse channel stiffeners underneath, all estimated inside the 2.44 m vehicle width (S4).
2. The repair itself changes no geometry (the corroded area is filled back to the original surface), so it is not
   drawn, and neither is the armor package, which is not published.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `roof_w` | 2200 mm | est.: inside the vehicle's 2.44 m overall width (S4), less mirrors and the cab's side slope | +-10 % |
| `roof_d` | 1500 mm | est.: a three-seat forward-control cab roof, fore to aft | +-20 % |
| `sheet_t` | 6 mm | est.: roof sheet thickness; the armor package is not published and not modeled | +-50 % |
| `flange_h` | 60 mm | est.: turned-down edge flange that joins the cab sides | +-50 % |
| `rib_w` | 80 mm | est.: two transverse channel stiffeners under the roof | +-50 % |
| `rib_h` | 40 mm | est.: stiffener depth | +-50 % |
| `corner_r` | 120 mm | est.: plan-view corner radius | +-50 % |

## What the evidence pins down

- the HIMARS roof was repaired by cold spray in about a week for under $2,000, against $750,000 and more than a year out of service for a replacement (S1)
- the vehicle is 2.44 m wide overall (S4)
- sources disagree on roof (S1, S2) versus cabin floor (S3)

## Still guessed

- every dimension of the roof
- the alloy
- where the corrosion was
- **Plausible, not from evidence:** the panel's depth, thickness, edge flange and stiffeners
- **Plausible, not from evidence:** the alloy

## Model and FT-1

- Bounding box 2200.0 × 1500.0 × 60.0 mm, volume 25926.9 cm³ (68965.7 g in Al 5083 by handbook density; 69224.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.0313x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0313 (up axis z, height 60.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0139 (up axis z, height 60.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0095 (up axis y, height 1500.0 mm)
- Fine features: smallest wall 0.188 mm at 0.0313 scale: BELOW FT-1's resolution (< 0.2 mm, est.); smallest channel/hole 0 mm full size: BELOW FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0 mm at 0.0313 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 100 x 45 mm coupon of roof sheet with one stiffener, at full thickness, as a cold spray repair substrate

## Printing it on FT-1

The roof is far too large for FT-1 and is not a printed part: the AM content here is the cold spray deposit. The
useful FT-1 piece is a small sheet-and-stiffener coupon in an aluminum alloy, used as a substrate for repair trials.
