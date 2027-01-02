# SLM Ti-6Al-4V ELI crown substructures, premolar and molar (Renishaw ELI-0406 powder; in-vitro fit study): reconstruction

The titanium substructure of a crown that is cemented on a prepared tooth. S1 compared how well SLM and milled titanium crown substructures fit their abutments; SLM fit was close to milling, better on the molar.

Catalog row `renishaw-ti64-eli-slm-crowns` in [`../catalog.md`](../catalog.md). Process SLM (LPBF), material Ti-6Al-4V ELI. **Fidelity D**: S1 states the cement gaps (0.085 mm internal, 0.045 mm at the chamfer) and the 140 deg chamfer angle but no tooth or crown dimensions and no wall thickness. Tooth sizes are S2 means; the preparation size, taper and 0.5 mm wall are typical values (estimates). The figures that show the crowns were not scaled. Both crowns are drawn as copings, not full anatomic crowns.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`renishaw-ti64-eli-slm-crowns.step`](renishaw-ti64-eli-slm-crowns.step), [`renishaw-ti64-eli-slm-crowns.stl`](renishaw-ti64-eli-slm-crowns.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [The Impact of Sintering Technology and Milling Technology on Fitting Titanium Crowns to Abutment Teeth (Materials 15(17):5835)](https://doi.org/10.3390/ma15175835) (Jagiellonian University group (see the paper), 2022) | CC BY 4.0 (cited only; no figure reproduced) | Methods and Results: SLM crown substructures of Ti6Al4V ELI-0406 powder (Renishaw) on a premolar (15) and a molar (36); cement gap 0.045 mm in the chamfer zone and 0.085 mm internally; chamfer preparation with a constant 140 +- 4 deg opening angle; wall thickness and tooth sizes not stated |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes)](https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2) (Nelson SJ (Elsevier), 2015) | copyrighted, cited only | mean upper second premolar 6.5 x 9.0 mm and lower first molar 11.0 x 10.5 mm crowns (also in _lib/dental.py) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives the cement gaps and chamfer angle only; the teeth are an upper second premolar (6.5 x 9.0 mm) and a lower
   first molar (11.0 x 10.5 mm) of mean size (S2).
2. Each is an elliptical coping, 0.5 mm thick, over an 80 % preparation 5 mm tall with 6 deg walls, with S1's 0.085 mm
   cement gap inside.
3. The two copings are shown side by side 14 mm apart.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `pm_md` | 6.5 mm | S2 table (mean): maxillary second premolar crown, mesiodistal | +-0.5 mm |
| `pm_bl` | 9 mm | S2 table (mean): maxillary second premolar crown, buccolingual | +-0.5 mm |
| `m_md` | 11 mm | S2 table (mean): mandibular first molar crown, mesiodistal | +-0.5 mm |
| `m_bl` | 10.5 mm | S2 table (mean): mandibular first molar crown, buccolingual | +-0.5 mm |
| `prep_frac` | 0.8 ratio | est.: prepared tooth is about 80 % of the crown width at its base | +-0.07 |
| `prep_h` | 5 mm | est.: usual 4-5 mm axial height of a crown preparation | +-1 mm |
| `taper` | 6 deg | est.: usual 6 deg per-wall taper (S1 states only the 140 deg chamfer opening angle) | +-2 deg |
| `gap_internal` | 0.085 mm | S1 (stated): cement gap 0.085 mm internally | exact |
| `gap_chamfer` | 0.045 mm | S1 (stated): cement gap 0.045 mm in the chamfer zone (not drawn separately: the model uses the internal gap throughout, a 0.04 mm difference) | exact |
| `wall` | 0.5 mm | est.: usual minimum wall of an SLM titanium substructure (S1 does not state it) | +-0.1 mm |
| `spacing` | 14 mm | est.: the two copings are placed side by side 14 mm apart for the model; in the study they were on different patients' abutments | n/a |

## What the evidence pins down

- the 0.085 mm internal cement gap and the Ti-6Al-4V ELI SLM route (S1)
- a premolar and a molar crown of mean size (S2)

## Still guessed

- the patients' real abutments and crown shapes
- wall thickness
- build orientation and supports
- **Plausible, not from evidence:** copings as simple elliptical lofts on 80 % preparations
- **Plausible, not from evidence:** the 0.5 mm wall and 6 deg taper
- **Plausible, not from evidence:** two crowns side by side, which the study never had

## Model and FT-1

- Bounding box 22.2 × 9.6 × 5.6 mm, volume 0.2 cm³ (0.7 g in Ti-6Al-4V ELI by handbook density; 0.4 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.96 (up axis z, height 5.6 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 1.61 (up axis z, height 5.6 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.938 (up axis z, height 5.6 mm)
- Fine features: none flagged
- Full-size section that fits: both copings at full size (about 22 x 10 x 5.6 mm) on the T3 plate

## Printing it on FT-1

Each coping is under 12 mm across and about 5.6 mm tall, so both print at full size on any FT-1 bed, on T3 together.
Print them open side down with internal supports. Walls of 0.5 mm are above FT-1's 0.40 mm line. Ti-6Al-4V ELI is the
real alloy; 316L or 17-4PH are FT-1's stand-ins.
