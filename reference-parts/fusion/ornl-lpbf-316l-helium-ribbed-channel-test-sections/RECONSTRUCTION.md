# ORNL HFLE helium-cooled first-wall channel test sections: LPBF 316L tubes with internal ribs (rifled one modeled): reconstruction

Heat-transfer test article for helium-cooled blanket first-wall channels: measures how printed ribs and printed roughness change friction and heat transfer in pressurized helium.

Catalog row `ornl-lpbf-316l-helium-ribbed-channel-test-sections` in [`../catalog.md`](../catalog.md). Process LPBF, material 316L. **Fidelity B**: the tube diameters, length, rib count, height, width, pitch, plain ends and probe trough are all stated in S1-S3 and S5; only the trough's angular position and the helix hand are read from photos.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `ornl-lpbf-316l-helium-ribbed-channel-test-sections.step` and `ornl-lpbf-316l-helium-ribbed-channel-test-sections.stl` (in the [`reference-parts-fusion` release zip](../README.md#files), not committed), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Preliminary assessment of additively manufactured cooling channel performance for helium-cooled blanket concepts (IEEE Trans. Plasma Sci., DOI 10.1109/TPS.2024.3388722; accepted manuscript)](https://www.osti.gov/servlets/purl/2429856) (ORNL Fusion Energy Division, 2024) | DOE public-access manuscript, cited only | GE Concept Laser M2 at ORNL's Manufacturing Demonstration Facility; two axial halves welded; hydrotest 6 MPa; OD 31.6 mm, ID 26.3 mm; He at 4.0 MPa, up to 42 kW/m2; fig. 2 build plate |
| S2 | [Predicting roughness effects in additively manufactured coolant channels with helical enhancements (Fusion Eng. Des., DOI 10.1016/j.fusengdes.2026.115851; accepted manuscript)](https://www.osti.gov/servlets/purl/3375745) (ORNL Fusion Energy Division, 2026) | DOE public-access manuscript, cited only | table I: D 26.3 mm, DH 20.3 mm, L 485 mm, e 1.9 mm, w 3.0 mm, H 178 mm, 5 ribs; ribs stop 20 mm from each end; 1.6 mm semicircular trough centered on the inner wall line, passing under the ribs; fig. 2b 72 deg, 71 mm; table III roughness |
| S3 | [Qualification and commissioning of Helium Flow Loop Experiment for blanket design measurements (Fusion Sci. Technol., DOI 10.1080/15361055.2023.2172952; accepted manuscript)](https://www.osti.gov/servlets/purl/1969832) (ORNL Fusion Energy Division, 2023) | DOE public-access manuscript, cited only | twelve AM test sections (3 smooth, 6 transverse-rib profiles, 1 staggered, 1 angled, 1 rifled); printed in the axial direction as two 250 mm pieces welded end to end; nominal ID 26.5 / OD 31.8 mm; probe groove 1.6 mm diameter, 0.8 mm deep; standard ribs 1.9 x 2.0 mm at 26 mm |
| S4 | [CFD simulation of He flow loop test section (Fusion Sci. Technol., DOI 10.1080/15361055.2021.1887717; accepted manuscript)](https://www.osti.gov/servlets/purl/1839588) (Missouri University of Science and Technology and ORNL, 2021) | DOE public-access manuscript, cited only | rib profiles (fig. 1); first and last 25.4 mm unribbed |
| S5 | [Optimized test section for helium flow loop experiment (report, DOI 10.2172/1896494)](https://www.osti.gov/servlets/purl/1896494) (Missouri University of Science and Technology for ORNL, 2022-10) | DOE report, cited only | table 1: rifled fin tube 0.485 m, OD 31.5 mm, ID 26.5 mm, fin 1.9 x 3.0 mm, rotation 450 deg |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Tube shell with five ribs made by twist-extruding the 1.9 x 3.0 mm rib section 450 degrees over the 445 mm ribbed length (CadQuery twistExtrude, a helical sweep about the tube axis), fused to the wall; a 1.6 mm cylinder on the inner wall line, cut along the full length, makes the semicircular probe trough and passes under the ribs.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `od` | 31.6 mm | S1: outer diameter 31.6 mm to mate to the HFLE pressure fittings (nominal 31.8, S3) | +-0.1 |
| `id` | 26.3 mm | S1 and S2 table I: inner diameter 26.3 mm (nominal 26.5, S3) | +-0.1 |
| `length` | 485 mm | S2 table I: AM rifled test section 485 mm (about 480 mm after trimming, S1) | +-5 |
| `rib_e` | 1.9 mm | S2 table I: rib height e 1.9 mm | +-0 |
| `rib_w` | 3 mm | S2 table I: rib width w 3.0 mm | +-0 |
| `pitch_180` | 178 mm | S2 table I: pitch H 178 mm for a 180 degree turn (y = 6.77) | +-0 |
| `n_ribs` | 5 count | S2: 5 helical ribs (72 degrees apart, fig. 2b) | +-0 |
| `end_plain` | 20 mm | S2: the ribbed section ends 20 mm from each end of the tube | +-0 |
| `rotation` | 450 deg | S5 table 1: rotation 450 deg; equals (485 - 2 x 20) / 178 x 180 | +-0 |
| `trough_d` | 1.6 mm | S2: 1.6 mm diameter semicircular trough, centerline on the inner wall line; S3: 0.8 mm deep | +-0 |
| `trough_angle` | 180 deg | est.: trough placed between two ribs at the inlet (S2 fig. 2a photo) | +-36 |
| `half_len` | 250 mm | S1, S3: printed as two pieces about 250 mm long, welded end to end (weld not modeled) | +-10 |

## What the evidence pins down

- LPBF 316L on a GE Concept Laser M2, printed axially as two halves welded together, hydrotested to 6 MPa (S1, S3)
- twelve test sections with different rib types (S3)
- helium at 4.0 MPa, Re up to about 190,000, wall heat flux 38-108 kW/m2 in the loop (S1-S3)

## Still guessed

- the weld joint at mid-length and any end preparation for the fittings
- the other eleven variants' ribs (transverse, staggered, angled) are not modeled
- **Plausible, not from evidence:** the hand of the helix (right-handed here)
- **Plausible, not from evidence:** the trough's angle relative to the ribs
- **Plausible, not from evidence:** square-cut rib ends

## Model and FT-1

- Bounding box 485.0 × 31.6 × 31.6 mm, volume 128.8 cm³ (1024.0 g in 316L by handbook density; 343.9 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.232x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.232 (up axis y, height 31.59 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.0737 (up axis y, height 31.59 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0428 (up axis y, height 31.59 mm)
- Fine features: smallest channel/hole 0.37 mm at 0.232 scale: BELOW FT-1's resolution (< 0.4 mm, est.)
- Full-size section that fits: a 15 mm long ring from the ribbed length (axis vertical) on D40

## Printing it on FT-1

485 x 31.6 mm: no bed takes the whole tube. A 15 mm ring cut from the ribbed length, axis vertical, fits D40 at full size and shows the five rib sections and the trough; the ribs lean only about 12 degrees from the axis, so they print without supports.
