# Spinal Simplicity Patriot SI implant, 10 mm diameter, about 30 mm long (AM Ti-6Al-4V ELI, K232259): reconstruction

Driven from the back of the pelvis into the sacroiliac joint along the joint line, over a guidewire, so its threads grip both the sacrum and the ilium and hold the joint still while bone grows into its lattice and the joint fuses.

Catalog row `spinal-simplicity-patriot-si` in [`../catalog.md`](../catalog.md). Process powder bed fusion (AM; ASTM F3001 material), material Ti-6Al-4V ELI. **Fidelity C**: the 10 mm diameter and tri-lead thread are stated (S4) and the length is scaled from the company's photos with that diameter (S5); thread form, drive and fenestrations are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `spinal-simplicity-patriot-si.step`, `spinal-simplicity-patriot-si.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [510(k) summary K232259, Patriot-SI Posterior Implant System](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K232259.pdf) (US FDA (510(k) summary), 2024-04-19) | US-gov public record | additively manufactured Ti-6Al-4V ELI per ASTM F3001, optional HA per F1185, one size |
| S2 | [510(k) summary K250001, Patriot SI Implant System](https://www.accessdata.fda.gov/cdrh_docs/pdf25/K250001.pdf) (US FDA (510(k) summary), 2025-06-03) | US-gov public record | updated indications; same AM material; cadaveric biomechanical testing |
| S3 | [510(k) summary K261607, Minuteman MIS Fusion Plates, Liberty SI and Patriot SI (SimpliFuse nano-HA coating)](https://www.accessdata.fda.gov/cdrh_docs/pdf26/K261607.pdf) (US FDA (510(k) summary), 2026-10-02) | US-gov public record | Patriot SI is additively manufactured Ti6Al4V ELI; 10-20 nm nano-HA layer |
| S4 | [A Novel Posterior Implant System for Sacroiliac Joint Fusion: Preliminary Cadaveric and Clinical Results](https://doi.org/10.7759/cureus.89633) (North J et al., Cureus 17(8): e89633, 2025) | CC BY 4.0 | 10 mm diameter, tri-lead thread, fully cannulated, AM lattice and fenestrations |
| S5 | [Patriot SI product page](https://spinalsimplicity.com/patriot/) (Spinal Simplicity, 2026) | copyrighted, cited only | product photos: deep three-start thread, about 3 diameters long (length scaled from the 10 mm diameter) |
| S6 | [FDA Clears Spinal Simplicity's Sacroiliac Joint System](https://www.odtmag.com/breaking-news/fda-clears-spinal-simplicitys-sacroiliac-joint-system/) (Orthopedic Design & Technology, 2024-05-06) | copyrighted, cited only | AM titanium, one size, internal lattice |
| S7 | [openFDA 510(k) and GUDID records (Patriot SI, model 10-0175-000 'Posterior SI Joint Fusion Implant')](https://api.fda.gov/device/udi.json?search=brand_name:%22Patriot%20SI%22&limit=100) (US FDA (openFDA), 2026-12-18) | US-gov public record | K-numbers, decision dates, one implant catalog number (no size field) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Built as a true three-start thread: the transverse section (6 mm root circle with three lobes to the 10 mm major diameter) swept up the axis with a helical auxiliary spine of lead 3 x pitch; a cannula, a hex recess and alternating cross fenestrations are cut.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `major_d` | 10 mm | S4 (stated: 10 mm in diameter) | exact |
| `length` | 30 mm | S5 photos scaled from the stated 10 mm diameter: about 3.0 diameters long (est.) | +-4 |
| `starts` | 3 count | S4 (stated: tri-lead thread) | exact |
| `pitch` | 5 mm | est.: crest-to-crest spacing in S5's photos, about half the diameter | +-1.5 |
| `root_d` | 6 mm | est.: deep thread (the photos show grooves about a fifth of the diameter deep) | +-1 |
| `crest_w` | 1.2 mm | est.: crest land width | +-0.5 |
| `cannula_d` | 2.5 mm | est.: guidewire cannula (S4: fully cannulated; guidewire size not stated) | +-0.5 |
| `drive_af` | 4 mm | est.: hex drive across flats | +-1 |
| `drive_depth` | 5 mm | est. | +-2 |
| `fen_d` | 2.2 mm | est.: fenestrations into the lattice core (S4 names fenestrations) | +-0.5 |
| `fen_count` | 4 count | est. | +-2 |
| `tip_chamfer` | 1.2 mm | est.: blunt leading end with a chamfer | +-0.5 |

## What the evidence pins down

- 10 mm diameter (S4)
- three thread starts (S4)
- fully cannulated (S4)
- one size (S1)

## Still guessed

- length (scaled from photos)
- thread lead, depth and crest width
- drive type
- the lattice core and fenestration layout
- **Plausible, not from evidence:** a three-start thread with deep grooves
- **Plausible, not from evidence:** a 2.5 mm guidewire cannula and a hex drive
- **Plausible, not from evidence:** four cross fenestrations into the core
- **Plausible, not from evidence:** the internal lattice (S4, S6) is drawn solid

## Model and FT-1

- Bounding box 10.0 × 10.0 × 30.0 mm, volume 1.2 cm³ (5.3 g in Ti-6Al-4V ELI by handbook density; 3.2 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis x, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.16 (up axis y, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.671 (up axis y, height 10.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole implant fits FT-1; print it whole

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Lay it on its side, since standing up it is taller than either build height; the downward thread crests then need light supports, and the crests, cannula and fenestrations are the features to check.

## Regulatory route

- Regulator: FDA 510(k) K232259 (2024-04-19); K250001 (2025-06-03); K261607 (2026-10-02)
