# B-1 cold-spray repairs: hydraulic tube sleeve and FEB panel fastener-hole repair coupon: reconstruction

Cold-spray repairs on B-1B bombers at Ellsworth AFB (28th Maintenance Group, with the South Dakota School of Mines and Technology): worn countersunk fastener holes in the aluminum forward equipment bay panels are filled with deposited aluminum, ground flush and re-drilled, saving about $225,000 per panel (S3, S4); hydraulic lines are also restored (S1). The repairs flew about 3,000 hours without formal certification (S1).

Catalog row `b1-cold-spray-hydraulic-line-and-panel-repairs` in [`../catalog.md`](../catalog.md). Process Cold spray (repair), material Aluminum panel with steel fasteners (S4); hydraulic tube alloy not stated; aluminum stand-in. **Fidelity D**: The panel repair's topology is now from US Air Force photos: the 28th Bomb Wing poster (S4) shows worn and elongated countersunk fastener holes in the aluminum forward equipment bay (FEB) panel, repaired by filling with cold-spray deposit, grinding flush and re-drilling to OEM size, and S5 shows a row of countersunk edge holes being sprayed. Neither photo has a scale that can be trusted (the only hand is a glove well in front of the panel), so every size is an estimate. The hydraulic tube repair has no photo.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`b1-cold-spray-hydraulic-line-and-panel-repairs.step`](b1-cold-spray-hydraulic-line-and-panel-repairs.step), [`b1-cold-spray-hydraulic-line-and-panel-repairs.stl`](b1-cold-spray-hydraulic-line-and-panel-repairs.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Army researchers develop cold-spray system, transition to industry](https://www.army.mil/article/148465/Army_researchers_develop_cold_spray_system__transition_to_industry/) (US Army, 2015-05) | US-gov public domain | B-1 repairs (hydraulic lines and panels) in service about 3,000 flight hours; text only, no certification |
| S3 | [Cold War technology savior for aging B-1s](https://www.dvidshub.net/news/188640/cold-war-technology-savior-aging-b-1s) (28th Bomb Wing Public Affairs (US Air Force, via DVIDS), 2016-02-11) | US-gov public domain | 28th Maintenance Group at Ellsworth AFB repairs B-1 parts by cold spray with SDSMT; about $225,000 saved per equipment bay panel; text only |
| S4 | [Cold War technology savior for aging B-1s [Image 2 of 2] (VIRIN 160120-F-SE307-034)](https://www.dvidshub.net/image/2398159/cold-war-technology-savior-aging-b-1s) (US Air Force (28th Bomb Wing, via DVIDS), 2016-01-25) | US-gov public domain (U.S. Air Force photo) | 28th Bomb Wing poster: FEB panel photo, "Typical Damage on FEB Fastener Holes" (chafing wear from repeated opening and closing, steel fastener in an aluminum panel; damaged elongated countersunk hole) and "Repaired Surface" (deposited material ground flush, hole filled and re-drilled back to OEM specifications) |
| S5 | [Cold War technology savior for aging B-1s [Image 1 of 2] (VIRIN 130131-F-FM358-013)](https://www.dvidshub.net/image/2398157/cold-war-technology-savior-aging-b-1s) (US Air Force (via DVIDS), 2013-01-31) | US-gov public domain (U.S. Air Force photo) | cold spray of an aircraft panel at SDSMT: a row of countersunk holes along a primed panel edge, each with an abraded prep area, one with a fresh deposit ring |

Committed reference images (public domain or openly licensed only):

- [`ref-usaf-160120-F-SE307-034-feb-panel-poster.jpg`](ref-usaf-160120-F-SE307-034-feb-panel-poster.jpg): 28th Bomb Wing cold-spray poster: FEB panel, typical fastener-hole damage and the repaired surface (downsized to 1200 px) (S4; U.S. Air Force photo, public domain)
- [`ref-usaf-130131-F-FM358-013-panel-spray.jpg`](ref-usaf-130131-F-FM358-013-panel-spray.jpg): cold spray of countersunk edge holes on an aircraft panel at SDSMT (downsized to 1200 px) (S5; U.S. Air Force photo, public domain)

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S4 (poster in a public-domain US Air Force photo) gives the panel repair's topology: a countersunk fastener hole worn
   oval by a steel fastener, then filled with cold-spray deposit, ground flush with the surface and re-drilled to OEM
   size. S5 shows evenly spaced countersunk holes along a primed panel edge, each with an abraded prep area.
2. Neither photo has a scale: S4's close-ups are cropped, and in S5 the gloved hand is well in front of the panel, so
   the two possible readings (from the glove and from a 1/4 in fastener hole) differ by about 2x. Sizes are therefore
   estimates: a 100 x 45 x 3.2 mm aluminum edge coupon with three 1/4 in countersunk holes (6.6 mm bore, 100 deg x
   12.7 mm countersink) at 35 mm pitch, 13 mm from the edge.
3. The middle hole is the repair: a 20 mm x 1.5 mm blend round the worn countersink, filled by the deposit (a separate
   solid, ground flush), re-drilled and re-countersunk to the original size.
4. The hydraulic tube coupon (3/4 in tube with a 30 mm sprayed band) is unchanged; no photo of a tube repair was found.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tube_od` | 19.05 mm | est.: 3/4 in hydraulic tube | +-6 mm |
| `tube_wall` | 1.2 mm | est. | +-0.5 mm |
| `tube_len` | 120 mm | est. | +-40 mm |
| `sleeve_len` | 30 mm | est.: sprayed repair band | +-15 mm |
| `sleeve_thk` | 1 mm | est. | +-0.6 mm |
| `panel_l` | 100 mm | est.: coupon along the fastener row (three holes), sized to fit the T3 plate — the real FEB panel is a large curved skin (S4 photo); its curvature is ignored over a coupon | +-30 mm |
| `panel_w` | 45 mm | est.: coupon width from the edge | +-15 mm |
| `panel_t` | 3.2 mm | est.: 0.125 in aluminum skin, thick enough for a flush countersink | +-1 mm |
| `hole_d` | 6.6 mm | est.: clearance for a 1/4 in steel fastener (S4 says steel fasteners) | +-1.5 mm |
| `csk_d` | 12.7 mm | est.: 100 deg flush countersink for a 1/4 in head | +-2 mm |
| `csk_angle` | 100 deg | est.: standard aircraft flush-head countersink | +-0 |
| `pitch` | 35 mm | est.: perimeter fastener pitch (S5 shows evenly spaced edge holes; no scale) | +-15 mm |
| `edge` | 13 mm | est.: 2D edge distance for a 1/4 in fastener | +-4 mm |
| `blend_d` | 20 mm | est.: worn, elongated countersink area blended out before spraying (S4 close-ups, S5 prep areas) | +-6 mm |
| `blend_depth` | 1.5 mm | est.: blend depth below the skin surface | +-0.8 mm |

## What the evidence pins down

- FEB panel damage is chafing wear and elongation of countersunk fastener holes, from steel fasteners in an aluminum panel opened and closed repeatedly (S4)
- the repair fills the hole with cold-spray deposit, grinds it flush with the surface and re-drills the hole to OEM size (S4)
- about $225,000 saved per FEB panel repaired (S3, S4)
- B-1 hydraulic line and panel repairs flew about 3,000 hours (S1)

## Still guessed

- every dimension
- panel curvature (ignored)
- tube size and band length
- **Plausible, not from evidence:** 1/4 in countersunk fasteners at 35 mm pitch, 13 mm from the edge
- **Plausible, not from evidence:** 3.2 mm skin
- **Plausible, not from evidence:** a 20 mm x 1.5 mm blend round the repaired hole
- **Plausible, not from evidence:** the whole hydraulic tube coupon (3/4 in tube, 30 mm sprayed band)

## Model and FT-1

- Bounding box 120.0 × 80.5 × 25.5 mm, volume 23.4 cm³ (None g in Aluminum panel with steel fasteners (S4); hydraulic tube alloy not stated; aluminum stand-in by handbook density; 62.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.431x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.431 (up axis z, height 25.52 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.262 (up axis z, height 25.52 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.171 (up axis y, height 80.51 mm)
- Fine features: smallest wall 0.366 mm at 0.431 scale: near FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: the panel coupon (100 x 45 x 3.2 mm) whole on the T3 plate, flat

## Printing it on FT-1

The panel coupon is 100 x 45 x 3.2 mm and fits the T3 plate whole; the tube coupon is 120 mm long (too long for T3; cut it to 100 mm). The countersinks leave a 0.6 mm cylindrical land under a 2.6 mm cone in a 3.2 mm skin, a good check of thin features. Printed in AlSi10Mg it is a shape and fit check; the real repair is cold-sprayed aluminum on a wrought panel.
