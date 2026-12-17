# Atlantis AM suprastructure (Dentsply Sirona, K193064): typical four-implant mandibular Hybrid framework drawn to the 510(k)'s AM design limits: reconstruction

A patient-specific, screw-retained framework that splints several implants and carries an acrylic (Hybrid) or veneered (Bridge) full-arch prosthesis. Dentsply Sirona designs it from the clinician's scan and makes the AM variants from Ti alloy or CoCr powder; K193064 is the clearest US clearance of an additively made implant suprastructure.

Catalog row `dentsply-atlantis-am-suprastructure-k193064` in [`../catalog.md`](../catalog.md). Process LPBF (AM, per K193064), material Ti-6Al-4V. **Fidelity D**: S1 gives design limits, not a part: max span 40 mm, max cantilever 15 mm and the 4.0 x 3.0 mm minimum section, which the model uses as its bar section all round. The arch form and size, the four implant positions, the 12 mm cantilevers, the cylinders, screw channels and retention pins are a typical full-arch layout (estimated), so this is a typical part of its class within the stated rules.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`dentsply-atlantis-am-suprastructure-k193064.step`](dentsply-atlantis-am-suprastructure-k193064.step), [`dentsply-atlantis-am-suprastructure-k193064.stl`](dentsply-atlantis-am-suprastructure-k193064.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [K193064 Atlantis suprastructures: 510(k) clearance letter and summary](https://www.accessdata.fda.gov/cdrh_docs/pdf19/K193064.pdf) (US FDA (Dentsply Sirona submission), 2020-03-03) | US-gov public domain | AM variants are Bridge and Hybrid, from Ti alloy or CoCr powder (ISO 22674); Table 5.2 AM design limits: max span between implants 40 mm, max cantilever 15 mm, min connection section 4.0 mm high x 3.0 mm wide; Ti-6Al-4V ELI fixation screws; optional pin or cell retention for veneering; internal or external connections to many implant systems. No figure of a part |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://www.elsevier.com/books/T/A/9780323263238) (Nelson SJ (Elsevier), 2015) | copyrighted, cited only | mean mandibular crown widths (via dental.MAND_TEETH), used to check the arch length to the first molars |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1's Table 5.2 sets the AM design rules: at most 40 mm between implants, at most 15 mm of cantilever and a
   section of at least 4.0 mm high by 3.0 mm wide. The bar is drawn at exactly that minimum section (with 0.8 mm
   rounded top edges), swept along a mandibular arch.
2. The arch (46 mm wide, 30 mm deep, p = 2.6, estimated) is 81.5 mm long along its centerline, about the sum of the
   mean crown widths from first molar to first molar (S2).
3. Four implants: two anterior ones 9 mm either side of the midline and two posterior ones 12 mm short of the
   framework's ends, so the cantilevers are 12 mm (within 15 mm) and the longest span is about 20 mm (within 40 mm).
   The script asserts both limits.
4. Each implant position gets a 5.0 mm cylinder, 6.0 mm tall above the abutment platform, bored with a 2.5 mm screw
   access down to a seat 1.5 mm above the platform and a 1.6 mm shank hole; retention pins 0.8 mm across stand on the
   bar between the cylinders.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `arch_width` | 46 mm | est.: mandibular ridge-crest width at the distal of the first molars (a typical adult edentulous arch) | +-5 mm |
| `arch_depth` | 30 mm | est.: midline to the line through the framework's distal ends; with the 46 mm width and p = 2.6 the half arch is 40.8 mm long, close to the 42.5 mm of mean crown widths from the central incisor to the first molar (S2) | +-4 mm |
| `arch_p` | 2.6 - | est.: arch-form exponent (rounded anterior arch) | +-0.4 |
| `s_anterior` | 9 mm | est.: anterior implants about 9 mm from the midline along the arch (lateral incisor to canine region), as in common four-implant full-arch layouts | +-3 mm |
| `cantilever` | 12 mm | est.: distal extension past the posterior implants to the first molar, inside S1's 15 mm AM limit | +-3 mm |
| `max_cantilever` | 15 mm | S1 Table 5.2 (stated): max cantilever, AM Bridge and Hybrid — checked, not drawn | limit |
| `max_span` | 40 mm | S1 Table 5.2 (stated): max span between implants, AM Bridge and Hybrid — checked, not drawn: the model's longest span is about 20 mm | limit |
| `bar_h` | 4 mm | S1 Table 5.2 (stated): min connection section height for AM, used as the bar height all round | limit (min) |
| `bar_w` | 3 mm | S1 Table 5.2 (stated): min connection section width for AM, used as the bar width all round | limit (min) |
| `bar_edge_r` | 0.8 mm | est.: rounded top edges of the bar section | +-0.4 mm |
| `cyl_od` | 5 mm | est.: framework cylinder over a 4.8 mm multi-unit abutment platform | +-0.5 mm |
| `cyl_h` | 6 mm | est.: cylinder height above the abutment platform, carrying the screw channel up through the acrylic | +-1.5 mm |
| `access_dia` | 2.5 mm | est.: screw access for a multi-unit prosthetic screw head | +-0.3 mm |
| `shank_dia` | 1.6 mm | est.: clearance for an M1.4 prosthetic screw | +-0.2 mm |
| `seat_z` | 1.5 mm | est.: screw-head seat above the abutment platform | +-0.5 mm |
| `pin_dia` | 0.8 mm | est.: retention pins for the acrylic (S1 names pin retention as an option; size not stated) | +-0.3 mm |
| `pin_h` | 1 mm | est.: retention pin height above the bar | +-0.5 mm |
| `pin_pitch` | 3.5 mm | est.: spacing of the retention pins along the bar | +-1.5 mm |

## What the evidence pins down

- the AM variant's limits: spans between implants up to 40 mm, cantilevers up to 15 mm, sections no smaller than 4.0 mm high x 3.0 mm wide (S1 Table 5.2); the model sits inside all three
- Ti alloy or CoCr powder to ISO 22674, Ti-6Al-4V ELI fixation screws (S1)

## Still guessed

- every patient framework differs: arch, implant count and positions come from the clinician's case (S1 states none)
- the bar's real section (likely larger than the minimum in most cases)
- the AM process and machine (S1 says only that the AM variants start from powder)
- **Plausible, not from evidence:** the mandibular arch (46 mm wide, 30 mm deep, p = 2.6) and the four-implant layout
- **Plausible, not from evidence:** parallel abutments with their platforms in one plane (real tilted posterior implants put the platforms at different heights and angles)
- **Plausible, not from evidence:** the cylinders, screw channels and flat seats on multi-unit abutments (no engaging feature drawn)
- **Plausible, not from evidence:** a row of 0.8 mm retention pins along the bar (S1 names pin retention, without sizes)

## Model and FT-1

- Bounding box 48.9 × 31.9 × 6.0 mm, volume 1.1 cm³ (4.9 g in Ti-6Al-4V by handbook density; 3.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.47 (up axis z, height 6.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.71 (up axis z, height 6.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.425 (up axis y, height 31.93 mm)
- Fine features: none flagged
- Full-size section that fits: one anterior cylinder with 10 mm of bar either side (about 22 x 6 x 6 mm), or the whole framework at full size on the T3 plate

## Printing it on FT-1

At about 49 x 32 x 6 mm the whole framework fits FT-1's T3 plate at full size, lying on its platform face (the bar's
flat underside and the cylinder bases down), well within 11 mm of height. It is too wide for the D40 plate at full
size. Printed flat, the screw-head seats are the only downward overhangs (flat ledges inside the channels); dental
labs tilt full-arch frameworks and support them under the cylinders. The thinnest wall is the cylinder around the
screw access (1.25 mm) and the 0.8 mm retention pins; both are above FT-1's limits. Ti-6Al-4V is a real Atlantis AM
alloy (CoCr is the other).
