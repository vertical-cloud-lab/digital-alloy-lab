# SLM CoCr one-piece implant abutment-crown, mandibular second premolar (Vohra et al. 2024): reconstruction

A screw-retained single-tooth restoration in one printed piece: the abutment that fits the implant's internal connection and the premolar crown above it, with a channel through the crown for the screw. Printing it in CoCr skips the separate titanium base and cemented crown. The study measured the gap at the implant interface by micro-CT: the printed CoCr pieces, left as built, fit worse than preformed titanium abutments and better than milled zirconia, and were rougher (S1).

Catalog row `vohra-mlab-starbond-slm-cocr-one-piece-implant-abutment-crown` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), Concept Laser Mlab cusing, material CoCr (Starbond Easy Powder 30). **Fidelity C**: S1 states the implant (4.0 x 10 mm, internal connection), the 2 mm screw and that the crown is the design library's standard mandibular second premolar on the SuperLine platform; its Fig. 1B photo shows the printed piece (a two-cusp premolar narrowing to a short collar) and Fig. 4B's micro-CT shows the internal hex. The crown uses mean tooth sizes (S2), the neck and collar are scaled from Fig. 1B with the 4.0 mm implant, and the connection's taper and hex are estimates: C.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`vohra-mlab-starbond-slm-cocr-one-piece-implant-abutment-crown.step`](vohra-mlab-starbond-slm-cocr-one-piece-implant-abutment-crown.step), [`vohra-mlab-starbond-slm-cocr-one-piece-implant-abutment-crown.stl`](vohra-mlab-starbond-slm-cocr-one-piece-implant-abutment-crown.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Comparison of misfit and roughness of CAD-CAM ZrO, selective laser sintered CoCr and preformed Ti implant abutment crowns](https://pmc.ncbi.nlm.nih.gov/articles/PMC11344940/) (BMC Oral Health 24:999 (Vohra F, Alsaif R, Khan R, Bukhari IA), DOI 10.1186/s12903-024-04735-3, 2024-08-25) | CC BY 4.0 | Fig. 1 specimens, Fig. 4 micro-CT; methods give implant, screw, torque, machine and powder; results tables. Text: internal-connection implants 4.0 x 10 mm (Dentium); a 4.8 mm scan marker; the platform from the Dentium SuperLine library and the crown designed with standard mandibular second premolar dimensions; one-piece abutment-crowns printed on a Concept Laser Mlab cusing in Starbond Easy Powder 30 (Scheftner); a 2 mm titanium abutment screw torqued to 30 Ncm; micro-CT of the implant-abutment gap |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean mandibular second premolar crown, 7.0 mm mesiodistal, 8.0 mm buccolingual, 8.0 mm tall (MAND_TEETH in _lib/dental.py) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the implant (4.0 x 10 mm, internal connection), the 2 mm screw, the 30 Ncm torque and the design: the
   SuperLine platform from the implant library with a standard mandibular second premolar crown.
2. The crown is a two-cusp premolar body, 7.0 x 8.0 mm and 8.0 mm tall (S2's mean sizes), narrowing to about 4.6 mm
   at the collar as in Fig. 1B.
3. A 4.5 mm collar 1 mm tall sits on the platform (scaled from Fig. 1B with the 4.0 mm implant).
4. Below the platform, a 2 mm taper (3.4 to 2.9 mm) and a 2.5 mm hex 1.2 mm long engage the implant (estimates;
   Fig. 4B shows the hex).
5. A 2.1 mm hole takes the screw's shank and a 2.6 mm channel runs from its seat out through the occlusal surface.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `implant_d` | 4 mm | S1 (stated): internal-connection implants 4.0 x 10 mm | exact |
| `screw_d` | 2 mm | S1 (stated): titanium abutment screw with 2 mm diameter | exact |
| `md` | 7 mm | S2 (mean mandibular second premolar; S1: the library's standard second premolar) | +-0.5 mm |
| `bl` | 8 mm | S2 (mean mandibular second premolar buccolingual width) | +-0.5 mm |
| `crown_h` | 8 mm | S2 (mean crown height); S1 fig. 1B: the crown stands about 9 mm above the platform with its collar | +-1 mm |
| `neck_d` | 4.5 mm | S1 fig. 1B (scaled from the 4.0 mm implant): the neck at the platform is slightly wider than the implant, like the stated 4.5 mm control abutments | +-0.3 mm |
| `collar_h` | 1 mm | S1 fig. 1B (scaled): a short straight collar, like the controls' stated 1 mm soft-tissue height | +-0.5 mm |
| `waist` | 0.657 - | S1 fig. 1B (scaled): the crown narrows to about 4.6 mm at the collar (0.657 of its 7.0 mm width) | +-0.05 |
| `cone_d0` | 3.4 mm | est.: the internal connection's taper, 3.4 mm at the platform | +-0.3 mm |
| `cone_d1` | 2.9 mm | est.: and 2.9 mm at its bottom | +-0.3 mm |
| `cone_h` | 2 mm | est.: depth of the taper into the implant | +-0.5 mm |
| `hex_af` | 2.5 mm | est.: anti-rotation hex across flats (S1 fig. 4B micro-CT shows a hex in section) | +-0.3 mm |
| `hex_h` | 1.2 mm | est.: hex length below the taper | +-0.4 mm |
| `head_d` | 2.6 mm | est.: access channel for the screw's head and driver, through the crown | +-0.3 mm |
| `seat_z` | 0.8 mm | est.: the screw head's seat, 0.8 mm above the platform | +-0.5 mm |

## What the evidence pins down

- the 4.0 mm internal-connection implant and the 2 mm screw (S1)
- a one-piece abutment and crown, printed in CoCr (S1)
- a standard mandibular second premolar crown (S1, sized from S2)

## Still guessed

- the SuperLine connection's real taper, hex and depths (proprietary)
- the library crown's exact anatomy
- the access channel's size and the screw seat's height
- **Plausible, not from evidence:** a two-cusp premolar body (lofted ellipses with buccal and lingual cusps)
- **Plausible, not from evidence:** a 4.5 mm, 1 mm tall collar at the platform
- **Plausible, not from evidence:** a 3.4 to 2.9 mm internal taper and a 2.5 mm hex
- **Plausible, not from evidence:** a 2.6 mm occlusal access channel with the screw's seat 0.8 mm above the platform

## Model and FT-1

- Bounding box 7.6 × 8.7 × 12.2 mm, volume 0.3 cm³ (None g in CoCr (Starbond Easy Powder 30) by handbook density; 0.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.44 (up axis x, height 7.64 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.96 (up axis x, height 7.64 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 1.68 (up axis y, height 8.72 mm)
- Fine features: none flagged
- Full-size section that fits: the whole abutment-crown (about 7.6 x 8.6 x 12 mm) at full size on the D25 sleeve, standing with the crown up

## Printing it on FT-1

The whole piece fits FT-1's D25 sleeve standing up at full size (about 12 mm tall). It is a good precision test:
S1 measured the printed pieces' fit at the implant interface by micro-CT and found them rougher and less well fitting
than preformed titanium without finishing, so the hex, the taper and the screw seat are the features to inspect.
The real alloy is a CoCr dental alloy; FT-1's 316L or 17-4PH can stand in for a fit test.
