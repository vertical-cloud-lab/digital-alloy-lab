# Closed pump impeller made by hybrid laser metal deposition and 5-axis milling, for a nuclear application: reconstruction

Closed pump impeller for a nuclear application, made by Sulzer's hybrid laser metal deposition and milling route [S1][S2]

Catalog row `sulzer-hybrid-lmd-closed-pump-impeller-nuclear` in [`../catalog.md`](../catalog.md). Process hybrid DED: laser metal deposition on a machined wrought core, alternating with 5-axis milling, material metal (alloy not stated; 316L density used). **Fidelity D**: Sulzer states only that it made a pump impeller for a nuclear application by its hybrid route and shows a photo without scale (S1); the route is described in S2 and the machine envelope in S3. The model is a typical closed impeller sized to the researcher's 350 mm estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`sulzer-hybrid-lmd-closed-pump-impeller-nuclear.step`](sulzer-hybrid-lmd-closed-pump-impeller-nuclear.step), [`sulzer-hybrid-lmd-closed-pump-impeller-nuclear.stl`](sulzer-hybrid-lmd-closed-pump-impeller-nuclear.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Transforming industry with additive manufacturing](https://www.sulzer.com/en/shared/stories/transforming-industry-with-additive-manufacturing) (Sulzer Ltd, n.d. (page accessed 2026-12-17)) | copyrighted, cited only | statement that Sulzer has deployed AM to create a pump impeller for the nuclear industry; photo captioned 'Complex impeller geometry created using Sulzer's hybrid manufacturing process for nuclear application'; hybrid = LMD combined with machining |
| S2 | [The next generation of impeller manufacturing (Annual Report 2017)](https://report.sulzer.com/ar17/en/the-next-generation-of-impeller-manufacturing) (Sulzer Ltd, 2017) | copyrighted, cited only | hybrid closed-impeller route: wrought billet, impeller core machined to final geometry, rest built up radially by LMD and milled; figure of the three stages; LMD deposition rate 5-15x SLM; casting route 25-35 days |
| S3 | [Customer story: Sulzer Management Ltd (LASERTEC 65 DED hybrid)](https://en.dmgmori.com/news-and-media/customer-stories/sulzer-management-ltd) (DMG MORI, 2022-01-24) | copyrighted, cited only | machine used for Sulzer's hybrid impellers: LASERTEC 65 DED hybrid, travels 735 x 650 x 560 mm; build rate about 1 kg/h depending on material; lead time cut from at least 25 weeks to under one week; channels wrapping up to 360 degrees |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No dimension is published (S1). The impeller is drawn with the field's `radial_impeller()` (nf_shapes.py) as a typical closed single-suction impeller: 350 mm across (the researcher's estimate; the LASERTEC 65 DED hybrid limits it to ~650 mm, S3), eye 0.42 x D2, outlet width 0.05 x D2, six log-spiral blades at low angles (15-20 deg) so each channel wraps about 210 deg, a coned front shroud, an eye neck and a keyed hub. In Sulzer's route the hub, back shroud and blade roots are the machined wrought core and the rest is deposited radially (S2); the model does not split them.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `impeller_outer_diameter` | 350 mm | est.: typical mid-size process/plant pump impeller; must fit within the 650 mm Y travel of the LASERTEC 65 DED hybrid (S3) — impeller outer diameter | +-150 |
| `maximum_diameter_that_fits_the_machine` | 650 mm | S3 (travels 735 x 650 x 560 mm, stated; upper bound) — maximum diameter that fits the machine | upper bound |
| `blade_count` | 6 count | est.: common closed centrifugal impeller blade count (5-7) — blade count | +-1 |
| `eye_d` | 147 mm | est.: eye ~0.42 x D2, typical of a closed single-suction impeller — eye (inlet) diameter | +-40 |
| `b2` | 18 mm | est.: outlet width ~0.05 x D2 — outlet width | +-8 |
| `b1` | 30 mm | est.: inlet width ~1.7 x b2 — blade height at the inlet | +-10 |
| `shroud_t` | 8 mm | est.: typical shroud thickness at this size — back and front shroud thickness | +-3 |
| `blade_t` | 6 mm | est.: typical blade thickness at this size — blade thickness | +-2 |
| `beta1` | 15 deg | est.: low blade angles give the long-wrap channels Sulzer cites for hybrid impellers (S3) — blade inlet angle | +-5 |
| `beta2` | 20 deg | est.: typical outlet blade angle — blade outlet angle | +-5 |
| `hub_d` | 80 mm | est.: hub boss around a 50 mm bore — hub boss diameter | +-15 |
| `hub_len` | 25 mm | est.: hub boss length behind the back shroud — hub boss length | +-10 |
| `bore_d` | 50 mm | est.: typical shaft of a ~350 mm impeller — shaft bore | +-12 |
| `neck_h` | 20 mm | est.: eye neck (wear-ring land) height — eye neck height above the front shroud | +-8 |
| `neck_t` | 8 mm | est.: eye neck wall — eye neck wall thickness | +-3 |
| `keyway_w` | 14 mm | est.: DIN 6885 key for a 44-50 mm shaft — keyway width | +-3 |
| `keyway_d` | 3.8 mm | est.: DIN 6885 hub keyway depth for a 14 x 9 key — keyway depth into the hub | +-0.5 |

## What the evidence pins down

- a closed pump impeller for a nuclear application made by Sulzer's hybrid route (S1)
- hybrid route: wrought core machined to final shape, outer blades and front shroud built up radially by LMD and milled (S2)
- made on a LASERTEC 65 DED hybrid (travels 735 x 650 x 560 mm), so under ~650 mm across (S3)

## Still guessed

- size (350 mm +-150), blade count and shape
- alloy
- pump, plant and installation
- **Plausible, not from evidence:** the whole geometry: a 350 mm closed impeller with six long-wrap backward-curved blades (2D-curved here), coned front shroud, eye neck and keyed hub

## Model and FT-1

- Bounding box 350.0 × 349.9 × 91.0 mm, volume 1643.3 cm³ (13064.1 g in metal (alloy not stated; 316L density used) by handbook density; 4387.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.121x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.121 (up axis z, height 91.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.102 (up axis z, height 91.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0594 (up axis z, height 91.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 11 mm slice of the back shroud with blade roots, as a ~100 x 47 mm rim sector, on the T3 plate

## Printing it on FT-1

At ~350 mm across the impeller is far beyond FT-1 (best about 0.12x, on T3). The rim sector at full size on T3 tests the blade roots and shroud; a powder-bed print is a different route from Sulzer's hybrid DED, so it compares geometry, not process.
