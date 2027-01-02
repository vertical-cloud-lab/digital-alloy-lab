# Hybrid LPBF + milled CoCr telescopic (secondary) crown, typical upper premolar (TRUMPF TruPrint 1000 hybrid workflow): reconstruction

The outer (secondary) crown of a telescopic denture: it slides over a conical primary crown cemented on the abutment tooth and holds a removable prosthesis by friction. TRUMPF's workflow prints the crown near net shape and mills only the fitted inner surface on the same referenced platform.

Catalog row `trumpf-hybrid-cocr-telescopic-crowns` in [`../catalog.md`](../catalog.md). Process LPBF + milling (hybrid), material CoCr. **Fidelity D**: S1 shows telescopic crowns in photos and gives no dimensions; its page was not readable by the runner, so only the maker's claim and the 100 mm x 100 mm build cylinder are known. Tooth size is the S2 mean; the primary crown size, taper, friction gap and wall are typical design values (estimates). Not the maker's design.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`trumpf-hybrid-cocr-telescopic-crowns.step`](trumpf-hybrid-cocr-telescopic-crowns.step), [`trumpf-hybrid-cocr-telescopic-crowns.stl`](trumpf-hybrid-cocr-telescopic-crowns.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Telescopic crowns produced by hybrid manufacturing (example part) and 'Smart solution for dental technicians' (hybrid LPBF + milling on a pre-referenced platform)](https://www.trumpf.com/en_GB/solutions/example-parts/telescopic-crowns-produced-by-hybrid-manufacturing/) (TRUMPF, 2020s) | copyrighted, cited only | that telescopic crowns are printed in cobalt-chrome and re-milled on the fitted areas, that the TruPrint 1000 (100 mm diameter x 100 mm build cylinder) suits the process, and a build time of 12 minutes per part on a TruPrint 2000; read on 2026-12-18 in the Wayback copy of 2025-09-07 (the live page blocks the runner); no dimensions |
| S2 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed., tooth-measurement tables (mean crown sizes)](https://shop.elsevier.com/books/wheelers-dental-anatomy-physiology-and-occlusion/nelson/978-0-323-26323-2) (Nelson SJ (Elsevier), 2015) | copyrighted, cited only | mean upper first premolar crown 7.0 x 9.0 mm, 8.5 mm tall |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 gives no dimensions. A mean upper first premolar (S2: 7.0 x 9.0 mm, 8.5 mm tall) sets the size.
2. The primary crown is a 5 mm tall elliptical cone, 80 % of the tooth width at the base, with 6 deg walls.
3. The secondary crown is a 0.5 mm shell over the primary crown plus a 10 um friction gap, with a slightly wider rounded
   outer contour; it is the part LPBF prints and the mill finishes inside.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `tooth_md` | 7 mm | S2 table (mean): maxillary first premolar crown, mesiodistal | +-0.5 mm |
| `tooth_bl` | 9 mm | S2 table (mean): maxillary first premolar crown, buccolingual | +-0.5 mm |
| `tooth_h` | 8.5 mm | S2 table (mean): maxillary first premolar crown height | +-0.5 mm |
| `primary_md` | 5.6 mm | est.: primary (inner) crown 80 % of the tooth's mesiodistal width at its base | +-0.7 mm |
| `primary_bl` | 7.2 mm | est.: primary crown 80 % of the buccolingual width at its base | +-0.7 mm |
| `primary_h` | 5 mm | est.: usual 4-6 mm height of a conical primary crown | +-1 mm |
| `taper` | 6 deg | est.: telescopic primary crowns are milled with a 0-6 deg taper per wall; 6 deg taken | +-3 deg |
| `gap` | 0.01 mm | est.: milled friction fit between primary and secondary crown, about 10 um | +-0.01 mm |
| `wall` | 0.5 mm | est.: usual minimum metal thickness of a secondary crown's metal frame | +-0.1 mm |

## What the evidence pins down

- a CoCr secondary crown made by LPBF then milled on its fitted inner surface (S1)
- a premolar-size crown, about 9 mm across (S2)

## Still guessed

- every dimension of the maker's example
- the taper and the friction fit
- the tooth it was made for
- **Plausible, not from evidence:** the whole shape: a 6 deg conical secondary crown over a conical primary crown on a mean premolar
- **Plausible, not from evidence:** primary crown size and height, friction gap, wall thickness
- **Plausible, not from evidence:** the secondary crown is drawn without a veneering retention or occlusal anatomy

## Model and FT-1

- Bounding box 7.6 × 9.2 × 5.5 mm, volume 0.1 cm³ (1.1 g in CoCr by handbook density; 0.3 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 1.99 (up axis z, height 5.53 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 2.71 (up axis z, height 5.53 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 2.26 (up axis z, height 5.53 mm)
- Fine features: none flagged
- Full-size section that fits: the whole secondary crown at full size (about 7.6 x 9.2 mm across and 5.5 mm tall) on the D25 sleeve

## Printing it on FT-1

The crown is about 7.6 x 9.2 mm across and 5.5 mm tall, so it prints whole on any FT-1 bed. Print it open side down with
internal supports, or open side up. Its walls (0.5 mm) are above FT-1's 0.40 mm line. FT-1 has no mill, so the
telescopic fit surface stays as printed. CoCr is the real alloy; 316L or 17-4PH are FT-1's stand-ins.
