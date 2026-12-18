# Oil scraper for propeller shaft-line bearings of a French Navy frigate, LPBF aluminum (AddUp FormUp 350): reconstruction

Keeps the shaft-line bearing continuously lubricated by scraping oil off the splash disc (disque de barbotage) and guiding it to the bearing; it rubs on the disc and the bearing housing (S1, S2).

Catalog row `french-navy-frigate-shaft-bearing-oil-scraper` in [`../catalog.md`](../catalog.md). Process LPBF (AddUp FormUp 350), aluminum; reverse engineered from a scan and a 1990 manual drawing; printed at AddUp Salon-de-Provence, material AlSi10Mg. **Fidelity C**: S2 states the part's size (127 x 110 mm) and mass (224 g); the profile is scaled from the original drawing in S2 using the 127 mm flange as the scale (cross-checked by the drawing's own 10 mm callout and R 298.4); the depth into the page is not drawn and is solved from the mass; end-wall and web details are read from a small figure.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `french-navy-frigate-shaft-bearing-oil-scraper.step` and `french-navy-frigate-shaft-bearing-oil-scraper.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [French Navy oil scraper case study](https://addupsolutions.com/applications/french-navy-scraper) (AddUp, 2023) | copyrighted, cited only | aluminum LPBF scraper for propeller shaft-line bearings, replacing an out-of-stock cast-and-machined part; +-0.4 mm; first test because it carries no critical stress (page refused this run's network; read through S2) |
| S2 | [Racleur - Marine, case study (PDF, French)](https://addupsolutions.com/wp-content/uploads/2023/10/Oil-Scraper-Case-Study_French.pdf) (AddUp, 2022-06) | copyrighted, cited only | states 'Dimensions : 127 x 110 mm' and 'Poids : 224 g' (aluminum); prints the original drawing (side view with a 10 mm callout, R = 298.4, R 3 and 'surepaisseur de fonderie 5 mm') and a photo of the printed part with its build plate; FormUp 350; 1990 drawing; tolerance +-0.4 mm |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

AddUp's French case-study PDF (S2) gives 'Dimensions : 127 x 110 mm' and 'Poids : 224 g', a photo of the printed part (shown with its build plate) and a hand drawing of the 1990 original in side view. In the drawing the flange spans 840 px for 127 mm (6.6 px/mm); its '10' callout measures 9.8 mm and the body width 110 mm, so the three agree. Scaled from it: a 4 mm flange, 2.5 mm end walls 110 mm apart, a 3 mm central web, and a pad whose convex top has R = 298.4 mm over a 90 mm chord, with feet and a flat bottom 60 mm below the flange top (a further 5 mm casting allowance is not printed). The depth into the page is not drawn; the model extrudes the profile to the depth that gives 224 g in AlSi10Mg (38 mm). The photo shows a thin web carrying a ridge-shaped lower body with a rounded end, which is only partly reconciled with the drawing.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `flange_w` | 127 mm | S2 stated 'Dimensions: 127 x 110 mm'; flange width in the drawing (840 px = scale reference) | +-1 mm |
| `body_w` | 110 mm | S2 stated 110 mm; drawing: width between the outer walls (725 px at 6.6 px/mm) | +-2 mm |
| `flange_t` | 4 mm | S2 drawing, scaled (26 px) | +-1 mm |
| `height` | 62 mm | S2 drawing, scaled: flange top to foot bottom (408 px); the 5 mm casting allowance below is not printed | +-3 mm |
| `wall` | 2.5 mm | S2 drawing, scaled (15 px): thin end walls | +-1 mm |
| `web_t` | 3 mm | S2 drawing, scaled: central web (two dashed lines 20 px apart) | +-1 mm |
| `web_bottom` | 46 mm | S2 drawing, scaled (303 px): web runs from the flange down to the crown of the pad | +-3 mm |
| `arc_R` | 298.4 mm | S2 drawing: 'R=298,4' on the pad's convex surface (the splash disc it follows) | stated |
| `arc_half` | 45 mm | S2 drawing, scaled: half-width of the curved pad (about 585 px) | +-3 mm |
| `pad_bottom` | 60 mm | S2 drawing, scaled (373 to 430 px below the pad crown plus the crown depth) | +-3 mm |
| `foot_ext` | 5 mm | S2 drawing, scaled: the pad's feet reach beyond the arc | +-2 mm |
| `depth` | 38.4 mm | solved from S2's stated 224 g in AlSi10Mg (the drawing is one side view; the depth into the page is not shown) | +-40 % |
| `fillet` | 3 mm | S2 drawing: R 3 notes (not modeled as fillets) | stated |
| `tol` | 0.4 mm | S2 text: tolerance +-0.4 mm | stated |

## What the evidence pins down

- an oil scraper for the shaft-line bearings of a frigate, replacing a cast-and-machined original that was out of stock (S1, S2)
- LPBF on an AddUp FormUp 350 in aluminum, one piece, +-0.4 mm, 127 x 110 mm and 224 g (S2)
- side-view profile of the original: a flat top flange 127 mm wide, a central web, thin end walls 110 mm apart and a pad whose convex face has R = 298.4 mm (S2 drawing)

## Still guessed

- the depth into the page (about 38 mm from the mass, +-40 %)
- how the photo's V-shaped lower body relates to the drawing's pad
- alloy grade
- wall and web thickness to +-1 mm
- **Plausible, not from evidence:** the depth (38 mm, from the mass)
- **Plausible, not from evidence:** which walls and ribs exist outside the one side view
- **Plausible, not from evidence:** AlSi10Mg as the alloy (S2 says aluminum)
- **Plausible, not from evidence:** the R 3 fillets are not modeled

## Model and FT-1

- Bounding box 127.0 × 38.4 × 62.0 mm, volume 84.0 cm³ (224.3 g in AlSi10Mg by handbook density; 224.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.286x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.286 (up axis y, height 38.4 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.265 (up axis y, height 38.4 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.157 (up axis z, height 62.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm tall slice (127 mm cut to 108 mm) of the flange, web and pad fits T3; the whole part fits T3 only at about 0.29x

## Printing it on FT-1

127 x 38 x 62 mm: the shortest side is 38 mm, over T3's 11 mm height, so the whole part fits only at about 0.29x on T3. A full-size piece is better: an 11 mm thick slab cut across the depth (108 x 62 x 11 mm), which tests the 4 mm flange, the 3 mm web, 2.5 mm end walls and the R 298.4 convex face at full size.

## Notes

Earlier versions of this folder drew a generic curved-blade scraper at grade D because the English page showed no size. The French PDF states the size and mass.
