# United Orthopedic U2 PF+ Patella 2403-5430, Medium, 32 mm: AM Ti-6Al-4V back and three pegs (K243656; polyethylene dome not modeled): reconstruction

Resurfaces the underside of the kneecap in a total knee: the porous titanium back and pegs (the printed part modeled here) are cemented or grow into the cut patella, while the polyethylene dome on the back glides in the femoral trochlear groove.

Catalog row `united-orthopedic-u2-pf-plus-patella` in [`../catalog.md`](../catalog.md). Process additive manufacturing (powder bed fusion assumed; the summary names no machine), material Ti-6Al-4V. **Fidelity B**: the modeled size's 32 mm diameter and 10 mm overall thickness are stated in its GUDID record (S2) and the three pegs in the summary (S1); the back's own thickness and the peg size are estimates

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), `united-orthopedic-u2-pf-plus-patella.step`, `united-orthopedic-u2-pf-plus-patella.stl`, [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment. STEP and STL files are in the zip on the draft release `reference-parts-medical-implants`, not in git.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [U2 Total Knee System - PF+ Patella; USTAR II System - PF+ Patella 510(k) summary (K243656)](https://www.accessdata.fda.gov/cdrh_docs/pdf24/K243656.pdf) (US FDA, 2025-07-31) | US-gov public record | AM metal back and three pegs, Ti-6Al-4V, porous on the bone, peg and poly sides; two types in five sizes |
| S2 | [FDA GUDID device record 2403-5430, U2 Total Knee System Patella, Onset, E-XPE, PF+, Medium (openFDA UDI API)](https://api.fda.gov/device/udi.json?search=company_name:%22United+Orthopedic%22+AND+device_description:%22Onset%22+AND+device_description:%22PF%22&limit=100) (US FDA / NLM, 2026-12) | US-gov public record | 32 mm diameter and 10 mm overall thickness of 2403-5430 (Medium) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The printed titanium part only: a round back at the 32 mm diameter stated for 2403-5430 (S2), 3 mm thick (est.), with three tapered pegs (S1) on the bone side. The polyethylene dome molded onto it is not printed and is left out.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `dia` | 32 mm | S2 GUDID 2403-5430 (stated: Patella, Onset, E-XPE, PF+, Medium, 32mm Dia. 10mm Thick); the back assumed to span the full diameter | -1.5/+0 |
| `T` | 10 mm | S2 same record (overall thickness with the polyethylene dome, pegs excluded); not modeled: the dome is not printed | exact |
| `n_pegs` | 3 count | S1 (stated: three pegs) | exact |
| `t_back` | 3 mm | est.: metal back plate including the porous layers | +-1 |
| `peg_d` | 6 mm | est.: peg root diameter | +-1.5 |
| `peg_len` | 7 mm | est.: peg length below the back | +-2 |
| `peg_r` | 9 mm | est.: radius of the peg circle on the back | +-2.5 |

## What the evidence pins down

- 32 mm diameter, 10 mm overall thickness (S2 GUDID 2403-5430)
- three pegs (S1)
- additively manufactured Ti-6Al-4V back (S1)

## Still guessed

- back plate thickness
- peg diameter, length and position
- how far the polyethylene wraps the back's rim
- **Plausible, not from evidence:** 3 mm back plate
- **Plausible, not from evidence:** three tapered 6 mm pegs on a 9 mm radius
- **Plausible, not from evidence:** the back spans the full stated diameter
- **Plausible, not from evidence:** the porous Ti on the bone, peg and poly sides is drawn solid

## Model and FT-1

- Bounding box 32.0 × 32.0 × 10.0 mm, volume 2.8 cm³ (12.6 g in Ti-6Al-4V by handbook density; 7.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.1 (up axis z, height 9.99 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.12 (up axis z, height 9.99 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.65 (up axis z, height 9.99 mm)
- Fine features: smallest channel/hole 0.4 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: none needed: the whole titanium back fits at full size

## Printing it on FT-1

The whole part fits FT-1 at full size on T3 (112 x 51 mm, 11 mm tall) and D40 (39.8 mm, 15 mm tall). Lay it plate down with the pegs up. The polyethylene dome is not part of the printed part.

## Regulatory route

- Regulator: FDA 510(k) K243656 (2025-07)
