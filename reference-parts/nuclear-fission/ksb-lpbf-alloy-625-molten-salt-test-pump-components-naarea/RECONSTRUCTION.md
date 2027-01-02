# Closed impeller, LPBF Alloy 625, of KSB's molten-salt reactor pump parts (taken to be NAAREA's SMR test pump; one of four components): reconstruction

Rotating impeller of a test pump (several L/s, about 500 C) for NAAREA's small modular reactor (S1); KSB's case study shows it printed in Alloy 625 for molten-salt reactors, with the pump casing and a flanged cooling insert (S2); that S1 and S2 describe the same parts is an inference (est.)

Catalog row `ksb-lpbf-alloy-625-molten-salt-test-pump-components-naarea` in [`../catalog.md`](../catalog.md). Process LPBF, material Alloy 625. **Fidelity D**: Only the impeller of the four components is reconstructed. KSB publishes three photos and no dimensions; the impeller photo (S2) has no scale object, so the diameter is a guess for a small pump of several L/s (S1). The eye, neck, hub and bore are ratios read from the near face-on photo; blades, widths and the back side are not visible and are drawn as a typical closed impeller with the field's radial_impeller builder.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ksb-lpbf-alloy-625-molten-salt-test-pump-components-naarea.step`](ksb-lpbf-alloy-625-molten-salt-test-pump-components-naarea.step), [`ksb-lpbf-alloy-625-molten-salt-test-pump-components-naarea.stl`](ksb-lpbf-alloy-625-molten-salt-test-pump-components-naarea.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Short lead times and top capacity utilization (KSB additive manufacturing, Pegnitz)](https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/ksb.html) (Formnext magazine (Mesago Messe Frankfurt), 2026-06) | copyrighted, cited only | NAAREA SMR test pump: four components, several L/s, about 500 C, delivered within a few weeks; Blykalla SEALER pump partnership; Pegnitz AM site |
| S2 | [KSB SupremeServ Parts On Demand in practice: components produced with additive manufacturing (section 'Components for molten salt reactors')](https://www.ksb.com/en-de/know-how/magazine/innovation-and-progress/parts-on-demand-in-practice) (KSB SE & Co. KGaA, 2025-07-24) | copyrighted, cited only | Alloy 625 Grade 2, LPBF, pressure-retaining parts, rotating equipment and cooling inserts for molten salt reactors above 500 C; three photos (flanged cooling insert, impeller, casing) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

The impeller is built with the field's shared radial_impeller() (nf_shapes.py): back shroud and hub, six log-spiral blades, a front shroud coned from 10 mm at the eye to 6 mm at the rim, and a raised eye ring; a bored boss is added inside the eye, as the photo shows. The eye, ring, boss and bore diameters are ratios read from KSB's near face-on photo (S2), applied to an assumed 150 mm diameter.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `impeller_od` | 150 mm | est.: no scale in the S2 photos; a small pump of several L/s [S1]; the build-plate bolt holes in the impeller photo suggest roughly 150-180 mm — impeller outer diameter | +-60 |
| `eye_d` | 44 mm | S2 impeller photo: eye opening about 0.29 of the shroud diameter (165 px of 570 px, near face-on view) — eye (inlet) diameter | +-15 |
| `neck_od` | 58 mm | S2 impeller photo: raised eye ring about 0.39 of the shroud diameter — eye ring (neck) outer diameter | +-15 |
| `hub_d` | 26 mm | S2 impeller photo: central boss inside the eye about 0.17 of the shroud diameter — hub boss diameter | +-8 |
| `bore_d` | 13 mm | S2 impeller photo: bore about 0.086 of the shroud diameter (the research row read 0.13) — hub bore | +-5 |
| `b2` | 6 mm | est.: outlet width for several L/s at about 23 m/s tip speed (150 mm at 2900 rpm): Q / (pi D2 cm2) with cm2 about 0.1 u2 gives about 5 mm — blade height at the outlet | +-3 |
| `b1` | 10 mm | est.: inlet width; front shroud coned down to the outlet — blade height at the inlet | +-4 |
| `n_blades` | 6 count | est.: typical for a small closed impeller; the thin slats seen through the eye in the S2 photo are many and close, more likely internal print supports than blades — blade count | +-2 |
| `blade_t` | 3 mm | est. — blade thickness | +-1 |
| `shroud_t` | 3 mm | est. — shroud thickness | +-1 |
| `hub_len` | 10 mm | est.: hub boss behind the back shroud — hub boss length behind the back shroud | +-5 |
| `neck_h` | 8 mm | est.: S2 photo shows the eye ring standing clear of the front shroud — eye ring height above the front shroud | +-4 |
| `beta1` | 20 deg | est.: typical inlet blade angle — blade inlet angle to the tangent | +-5 |
| `beta2` | 25 deg | est.: typical outlet blade angle — blade outlet angle to the tangent | +-5 |

## What the evidence pins down

- closed impeller with a flat front shroud, a raised eye ring and a bored central boss inside the eye (S2 photo)
- eye about 0.29, eye ring about 0.39, boss about 0.17 and bore about 0.09 of the shroud diameter (S2 photo)
- Alloy 625 Grade 2 by LPBF for a molten-salt pump at about 500 C (S1, S2); engraving "IN625" on the shroud (S2)

## Still guessed

- absolute size (+-40 %)
- blade count, angles and widths (the slats visible through the eye may be internal supports)
- the casing and the flanged cooling insert of the same set (S2 photos) are not modeled
- that the S2 parts are the NAAREA pump parts is an inference (S1 names NAAREA, S2 shows the parts)
- **Plausible, not from evidence:** 150 mm diameter (no scale in any photo)
- **Plausible, not from evidence:** six backward-curved blades, 3 mm thick, 10 mm inlet and 6 mm outlet width
- **Plausible, not from evidence:** hub boss 10 mm long behind the back shroud

## Model and FT-1

- Bounding box 149.9 × 150.0 × 34.0 mm, volume 127.6 cm³ (1076.7 g in Alloy 625 by handbook density; 340.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.314x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.314 (up axis z, height 34.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.239 (up axis z, height 34.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.139 (up axis z, height 34.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 36 mm core (boss, eye ring and blade roots) on D40, or the whole impeller at about 0.25x

## Printing it on FT-1

At about 150 mm the impeller does not fit FT-1 whole; at about 0.25x it fits D40 but the 6 mm outlet passages become 1.5 mm and are hard to clear of powder. A full-size core around the eye (boss, eye ring and blade roots, 36 mm across, cut to 15 mm tall) fits D40. KSB printed the impeller standing on edge with supports inside the passages (S2 photo); an open-impeller coupon (back shroud and blades only) avoids trapped powder.
