# SI-BONE iFuse TORQ threaded implant, 10.0 x 45 mm (3D-printed Ti-6Al-4V ELI, K203247): reconstruction

Threaded through the ilium and across the sacroiliac joint into the sacrum over a guidewire, it fixes and fuses the joint (or fixes a pelvic fracture) while bone grows into its porous surface and fenestrations.

Catalog row `si-bone-ifuse-torq` in [`../catalog.md`](../catalog.md). Process powder bed fusion (3D printed; process not named in S1), material Ti-6Al-4V ELI. **Fidelity B**: diameter and length are stated in Table 1 of S1; thread form, tip, drive and fenestrations are plausible

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `si-bone-ifuse-torq.step`, `si-bone-ifuse-torq.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [iFuse-TORQ Implant System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf20/K203247.pdf) (US FDA, 2021-02-25) | US-gov public record | Table 1: diameters 10.0, 11.5, 13.5 mm, lengths 30-90 mm; 3D-printed implants |
| S2 | [iFuse TORQ Implant System 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf23/K231689.pdf) (US FDA, 2023-06-30) | US-gov public record | Ti-6Al-4V ELI per ASTM F3001 |
| S3 | [iFuse TORQ TNT 510(k) summary](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K241504.pdf) (US FDA, 2024-08-19) | US-gov public record | TNT variant: 8.7 mm diameter, 3.2 mm guidewire |
| S4 | [iFuse TORQ TNT GUDID records (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=brand_name:%22iFuse%20TORQ%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | 8.7 mm x 100 to 130 mm sizes |
| S5 | [openFDA 510(k) database record for K203247 (decision date, applicant, product code)](https://api.fda.gov/device/510k.json?search=k_number:%22K203247%22) (US FDA, 2026-12) | US-gov public record | decision date and applicant |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A sawtooth profile revolved about the axis gives ring teeth, a tip taper and a rounded trailing end; a cannula, hex recess and alternating cross fenestrations are cut.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `major_d` | 10 mm | S1 Table 1 (stated; 10.0, 11.5 or 13.5 mm) | exact |
| `length` | 45 mm | S1 Table 1 (stated range 30-90 mm; 45 mm chosen as the shortest practical for FT-1) | exact |
| `thread_depth` | 1.1 mm | est.: pelvic cancellous-bone screw thread depth | +-0.4 |
| `pitch` | 3 mm | est.: thread pitch is not published (S1) | +-1 |
| `tip_len` | 6 mm | est.: tapered leading end | +-2 |
| `cannula_d` | 3.4 mm | est.: S3 states a 3.2 mm guidewire; 0.2 mm clearance | +-0.3 |
| `drive_af` | 6 mm | est.: hex drive recess at the trailing end | +-1 |
| `drive_depth` | 8 mm | est. | +-2 |
| `fen_d` | 3 mm | est.: radial fenestrations (S1 describes a fenestrated implant) | +-1 |
| `fen_count` | 5 count | est. | +-2 |

## What the evidence pins down

- 10.0 mm diameter and 30-90 mm lengths (S1)
- 3.2 mm guidewire (S3, TNT variant)

## Still guessed

- thread pitch and depth
- flute geometry
- fenestration count and size
- porous layer
- **Plausible, not from evidence:** ring teeth in place of a helical thread
- **Plausible, not from evidence:** tip taper
- **Plausible, not from evidence:** hex drive
- **Plausible, not from evidence:** cross fenestrations
- **Plausible, not from evidence:** the porous surface is drawn solid in the envelope

## Model and FT-1

- Bounding box 10.0 × 10.0 × 45.0 mm, volume 1.8 cm³ (8.0 g in Ti-6Al-4V ELI by handbook density; 4.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis x, height 10.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.786 (up axis y, height 10.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.457 (up axis y, height 10.0 mm)
- Fine features: none flagged

## Printing it on FT-1

Fits FT-1 at full size on a T3 plate only, lying down: it is 10 mm across, under T3's 11 mm build height, and 45 mm long. It cannot stand on a D40 or D25 plate (45 mm against their 15 mm build height), and lying down it is longer than those plates are across. Print the whole implant lying on its side on a T3 plate.

## Regulatory route

- Regulator: FDA 510(k) K203247 (2021-02); K241504 (2024-08)
