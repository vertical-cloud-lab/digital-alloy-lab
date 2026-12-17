# Oil scraper for propeller shaft-line bearings of a French Navy ship, LPBF aluminum alloy (AddUp): reconstruction

Keeps the shaft-line bearing continuously lubricated by scraping oil off a rotating collar and guiding it to the bearing; it rubs on the splash plate and housing (S1).

Catalog row `french-navy-frigate-shaft-bearing-oil-scraper` in [`../catalog.md`](../catalog.md). Process LPBF (AddUp), aluminum alloy; reverse engineered from a scan and a manual drawing, material AlSi10Mg. **Fidelity D**: S1 and S2 show a drawing and a photo of the part but no dimensions are in the text (only +-0.4 mm); the scraper is drawn as a typical oil scraper of 150 mm collar radius, so form class is right but size is a guess.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `french-navy-frigate-shaft-bearing-oil-scraper.step` and `french-navy-frigate-shaft-bearing-oil-scraper.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [French Navy oil scraper case study](https://addupsolutions.com/applications/french-navy-scraper) (AddUp, 2023) | copyrighted, cited only | aluminum LPBF scraper for propeller shaft-line bearings, replacing an out-of-stock cast-and-machined part; +-0.4 mm; first test because it carries no critical stress |
| S2 | [Oil scraper case study (PDF)](https://addupsolutions.com/wp-content/uploads/2023/10/Oil-Scraper-Case-Study_French.pdf) (AddUp, 2023-10) | copyrighted, cited only | scan and manual drawing used to reverse engineer the part |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Plain CadQuery: a 150 deg curved body of 75 mm radius and 5 mm wall, 36 mm wide; a thin scraping lip at one end; a curved scoop and its end rib on the outside of the other end; two mounting lugs with M8 holes. The sources give the function and the tolerance, not the outline, so every dimension is an estimate of a part of this class.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `r_in` | 75 mm | est.: scrapes a shaft collar or slinger ring of about 150 mm; no size in S1/S2 | +-40 % |
| `arc` | 150 deg | est.: scraper wraps about 150 deg of the collar | +-40 deg |
| `width` | 36 mm | est.: axial width of the scraper | +-40 % |
| `wall` | 5 mm | est.: radial thickness of the curved body | +-2 mm |
| `lip_t` | 1.5 mm | est.: scraping lip thickness | +-0.5 mm |
| `scoop_h` | 22 mm | est.: oil guide scoop standing off the body | +-8 mm |
| `lug_w` | 22 mm | est.: mounting lug width | +-6 mm |
| `lug_hole` | 8.5 mm | est.: M8 clearance hole in each lug | +-1 mm |
| `tol` | 0.4 mm | S1 text: tolerance +-0.4 mm | stated |

## What the evidence pins down

- an oil scraper for the shaft-line bearings, replacing a cast-and-machined original that was out of stock (S1)
- LPBF in an aluminum alloy; tolerance +-0.4 mm; reverse engineered from a scan and a drawing (S1, S2)
- wears on the splash plate and the bearing housing (S1)

## Still guessed

- all dimensions and the actual outline
- alloy grade
- the lug layout
- **Plausible, not from evidence:** every dimension (radius, arc, width, wall, lip, scoop)
- **Plausible, not from evidence:** AlSi10Mg as the alloy (S1 says aluminum alloy only)
- **Plausible, not from evidence:** two lugs with M8 holes
- **Plausible, not from evidence:** the scoop and its end rib

## Model and FT-1

- Bounding box 186.4 × 90.8 × 36.0 mm, volume 73.5 cm³ (196.2 g in AlSi10Mg by handbook density; 196.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.306x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.306 (up axis z, height 36.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.19 (up axis z, height 36.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.111 (up axis z, height 36.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole scraper is about 160 x 120 x 36 mm; a full-size 11 mm slice through the arc and lip (36 x 60 x 11 mm) fits T3

## Printing it on FT-1

About 160 mm wide, over T3's 112 mm. At about 0.31x on T3 it prints whole, flat on its side; or print a full-size 11 mm slice through the arc and lip. It is the part the source chose as a first test, since it carries no critical load.

## Notes

Size is a guess; the first test was selected because the part carries no critical mechanical stress for ship safety (S1).
