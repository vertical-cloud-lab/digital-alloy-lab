# Louvered ventilation cover (diffuser), USS Kentucky (SSBN 737): aluminum LPBF, MDMC Production Plant Barstow: reconstruction

Louvered diffuser cover on a bunkroom ventilation outlet of an Ohio-class ballistic missile submarine (S1, S2, S4).

Catalog row `mdmc-ssbn737-kentucky-vent-diffuser-cover` in [`../catalog.md`](../catalog.md). Process LPBF (EOS, written '400-1'; likely an EOS M 400-1), material AlSi10Mg. **Fidelity D**: the layout follows the USMC photo 221024-M-ML346-001 (S3), which shows nothing of known size, so the size is the catalog's 5-6 in estimate; every dimension is an estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `mdmc-ssbn737-kentucky-vent-diffuser-cover.step` and `mdmc-ssbn737-kentucky-vent-diffuser-cover.stl` (in the [release zip](../README.md#cad-files-step-and-stl); `build.py` regenerates them), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Depot tackles supply chain issues with advanced manufacturing](https://seapowermagazine.org/depot-tackles-supply-chain-issues-with-advanced-manufacturing/) (Marine Corps Logistics Command (via Seapower Magazine), 2023-09-06) | copyrighted (reprint of a USMC release) | cover for a ventilation system on USS Kentucky; drawings re-engineered for printing; aluminum, EOS '400-1'; the catalog row describes USMC photo 221024-M-ML346-001 (about 13 covers on a table), which is no longer on this page |
| S2 | [Depot tackles supply chain issues with advanced manufacturing](https://www.logcom.marines.mil/News/Article/3566744/depot-tackles-supply-chain-issues-with-advanced-manufacturing/) (US Marine Corps Logistics Command, 2023-10-24) | US-gov public domain | the same release (text only on this page) |
| S3 | [Photo 221024-M-ML346-001: aluminum covers printed by MDMC Production Plant Barstow for USS Kentucky](https://www.logcom.marines.mil/News/Article/3566744/depot-tackles-supply-chain-issues-with-advanced-manufacturing/) (US Marine Corps (media.defense.gov), 2023-10-24) | US-gov public domain | 13 covers on a desk mat, one standing face-up (read for layout; no object of known size) |
| S4 | [Bunkroom ventilation louvre/diffusers (one-page slide)](https://www.logcom.marines.mil/Portals/184/Docs/Sites/mdmc/files/AM%20SITE/VENT.pdf) (Marine Depot Maintenance Command, 2024-12-05 (file date)) | US-gov public domain | names the part: 'Aluminum bunkroom ventilation louvre/diffusers printed by Marine Depot Maintenance Command's Production Plant Barstow using an EOS 400-1 machine for the USS Kentucky'; the same photo as S3, no dimensions |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimension is published and the photo the catalog row describes was not on the source pages when this was built (the Seapower reprint now shows a stock photo). The model follows the row's description: a round cover with a rim, a solid half-plate, concentric arc louvers on the other half, a center hub with a tapped hole and a web across the middle. The louvers are drawn at 45 deg and overlap in plan, as on a directional diffuser.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 139.7 mm | est.: catalog row reads the photo as about 5-6 in across (not scaled here) | +-15 mm |
| `height` | 18 mm | est.: shallow louver depth of a ceiling diffuser cover | +-6 mm |
| `rim_w` | 7 mm | est. | +-3 mm |
| `plate_t` | 3 mm | est.: solid half | +-1 mm |
| `n_louvers` | 4 louvers | est.: row: concentric arc-shaped louvers on one half | +-2 |
| `louver_t` | 2.5 mm | est.: horizontal thickness of a 45 deg louver (about 1.8 mm normal to it) | +-0.8 mm |
| `louver_slant` | 10 mm | est.: radial offset from bottom to top edge, so the louvers overlap in plan | +-4 mm |
| `hub_d` | 20 mm | est.: row: center hub with a tapped hole | +-5 mm |
| `tap` | 5 mm | est.: tap drill for an M6 mounting screw | +-1 mm |
| `web_t` | 3 mm | est.: row: radial web across the middle | +-1 mm |

## What the evidence pins down

- round aluminum cover with a solid half and a half of concentric arc louvers, a center hub with a tapped hole and a radial web; about 13 printed (row's reading of the USMC photo)
- printed by MDMC Barstow on an EOS machine from re-engineered drawings; the first AM metal part to fix a supply problem on Ohio-class submarines (S1)

## Still guessed

- every dimension
- louver count, angle and thickness
- how the cover mounts (the hub screw is assumed)
- **Plausible, not from evidence:** 140 mm OD, 18 mm deep, 7 mm rim
- **Plausible, not from evidence:** four 45 deg concentric louvers on one half, a 3 mm solid plate on the other
- **Plausible, not from evidence:** M6 tapped hole in a 20 mm hub; 3 mm web
- **Plausible, not from evidence:** AlSi10Mg (S1: aluminum)

## Model and FT-1

- Bounding box 139.7 × 139.7 × 18.0 mm, volume 99.5 cm³ (265.7 g in AlSi10Mg by handbook density; 265.7 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.337x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.337 (up axis z, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.256 (up axis z, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.149 (up axis z, height 18.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole cover (140 mm) is too wide for T3; a full-size 100 x 45 mm segment of the louvered half (11 mm of its 18 mm depth, or the full depth at 0.6x) fits T3

## Printing it on FT-1

140 x 140 x 18 mm: wider than T3 and taller than its 11 mm. The whole cover fits only at about 0.34x on T3 or 0.26x on D40 (the 51 mm plate width sets the scale); a full-size segment of the louvered half tests 1.8 mm louvers at 45 deg, printable without supports if the louvers are oriented toward the build direction.

## Notes

Re-checked 2026-12-18: the USMC photo (221024-M-ML346-001, S3) is retrievable from a Wayback copy of the media.defense.gov file. It shows 13 covers fanned out on a desk mat, with one standing face-up: a round cover with a rim, three to four concentric stepped arc louvers, a solid sector, a radial rib and a central hub with a threaded hole, matching the model's layout. Nothing in it has a known size (the desk mat's printed seal is of unknown diameter, no hand or ruler), so the grade stays D. A known size for the mat or the hub screw would fix the scale. MDMC's own one-page slide (S4, read through the lab's network) names the part a bunkroom ventilation louvre/diffuser and shows the same photo, again with no dimensions.
