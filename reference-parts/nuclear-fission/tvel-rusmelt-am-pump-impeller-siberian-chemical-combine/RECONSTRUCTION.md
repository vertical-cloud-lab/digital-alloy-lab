# Centrifugal pump impeller (working wheel) for the uranium conversion (sublimate) plant: reconstruction

Impeller of a centrifugal pump that circulates water through an internal heat exchanger at the Siberian Chemical Combine's uranium conversion plant [S1][S3]

Catalog row `tvel-rusmelt-am-pump-impeller-siberian-chemical-combine` in [`../catalog.md`](../catalog.md). Process LPBF (selective laser melting, RusMelt-300), material metal (alloy not stated; 316L density used). **Fidelity D**: Rosatom publishes no dimension, blade count or photo of the part; it says only that the impeller has a strictly defined shape with bends (S1). The model is a typical closed single-suction impeller of a ~200 mm process cooling-water pump, within the RusMelt-300 class.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`tvel-rusmelt-am-pump-impeller-siberian-chemical-combine.step`](tvel-rusmelt-am-pump-impeller-siberian-chemical-combine.step), [`tvel-rusmelt-am-pump-impeller-siberian-chemical-combine.stl`](tvel-rusmelt-am-pump-impeller-siberian-chemical-combine.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [V Rosatome vpervye na 3D-printere napechatana detal' dlya yadernogo ob'ekta (press release, Russian)](https://atommedia.online/wp-content/uploads/2024/11/koleso-6-11-10.00.docx) (Rosatom Fuel Division (TVEL), via Atommedia, 2024-11-06) | copyrighted, cited only | SLM on RusMelt-300, impeller for SCC sublimate plant, planned use, 10 reference parts |
| S2 | [Rosatom 3D-prints first part for use in a nuclear facility](https://world-nuclear-news.org/articles/rosatom-3d-prints-first-part-for-use-in-a-nuclear-facility) (World Nuclear News, 2024-11-06) | copyrighted, cited only | summary, 10 reference samples incl. anti-debris filter and VVER-TOI baffle |
| S3 | [Rosatom 3D prints first part for nuclear facility](https://neimagazine.com/?p=91293) (Nuclear Engineering International, 2024-11-07) | copyrighted, cited only | uranium conversion facility in Seversk, centrifugal pump circulating water through an internal heat exchanger, HF production, RusMelt-300 by NPO Centrotech |
| S4 | [Rosatom vpervye ispol'zuet na atomnom ob'ekte detal', napechatannuyu na 3D-printere](https://www.interfax.ru/russia/990364) (Interfax, 2024-11-06) | copyrighted, cited only | pump duty (water circulation through an internal heat exchanger, HF production area) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No geometry is published (S1-S4). The part is drawn with the field's `radial_impeller()` (nf_shapes.py) as a typical closed single-suction impeller of a process cooling-water pump: 200 mm across (the researcher's estimate, bounded by the RusMelt-300 build volume), eye 0.42 x D2, outlet width 0.06 x D2, six log-spiral blades, a coned front shroud, an eye neck and a keyed hub. Treat every number as a placeholder for the class of part.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `impeller_outer_diameter` | 200 mm | est.: typical closed impeller of a process cooling-water pump; RusMelt-300 build plate (~300 mm class by its name) bounds it — impeller outer diameter | +-80 |
| `blade_count` | 6 count | est.: typical closed centrifugal impeller — blade count | +-2 |
| `eye_d` | 84 mm | est.: eye ~0.42 x D2, typical of a low-specific-speed closed impeller — eye (inlet) diameter | +-20 |
| `b2` | 12 mm | est.: outlet width ~0.06 x D2 — outlet width | +-5 |
| `b1` | 20 mm | est.: inlet width ~1.6 x b2 — blade height at the inlet | +-6 |
| `shroud_t` | 5 mm | est.: typical shroud thickness at this size — back and front shroud thickness | +-2 |
| `blade_t` | 4.5 mm | est.: typical blade thickness at this size — blade thickness | +-1.5 |
| `beta1` | 18 deg | est.: typical inlet blade angle to the tangent — blade inlet angle | +-5 |
| `beta2` | 24 deg | est.: typical outlet blade angle to the tangent — blade outlet angle | +-5 |
| `hub_d` | 50 mm | est.: hub boss around a 32 mm bore — hub boss diameter | +-10 |
| `hub_len` | 18 mm | est.: hub boss length behind the back shroud — hub boss length | +-8 |
| `bore_d` | 32 mm | est.: typical shaft of a ~200 mm process-pump impeller — shaft bore | +-8 |
| `neck_h` | 14 mm | est.: eye neck (wear-ring land) height — eye neck height above the front shroud | +-5 |
| `neck_t` | 6 mm | est.: eye neck wall — eye neck wall thickness | +-2 |
| `keyway_w` | 10 mm | est.: DIN 6885 key for a 30-38 mm shaft — keyway width | +-2 |
| `keyway_d` | 3.3 mm | est.: DIN 6885 hub keyway depth for a 10 x 8 key — keyway depth into the hub | +-0.5 |

## What the evidence pins down

- a centrifugal pump impeller for the pump that circulates water through an internal heat exchanger in the HF production area of the Seversk conversion plant (S3, S4)
- printed by SLM on a RusMelt-300 in November 2024 for planned use (S1)

## Still guessed

- size, blade count and shape
- alloy
- whether it was installed
- **Plausible, not from evidence:** the whole geometry: a 200 mm closed impeller with six backward-curved blades, coned front shroud, eye neck and keyed hub (2D-curved blades stand in for the 3D-twisted ones)

## Model and FT-1

- Bounding box 199.9 × 199.9 × 62.0 mm, volume 355.7 cm³ (2827.9 g in metal (alloy not stated; 316L density used) by handbook density; 949.8 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.179x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.177 (up axis z, height 62.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.179 (up axis z, height 62.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.104 (up axis z, height 62.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice of the back shroud with blade roots, as a ~100 x 47 mm rim sector on T3, or the 50 mm hub with its keyed bore on D40 at 0.7x

## Printing it on FT-1

A 200 mm impeller does not fit FT-1 whole (best about 0.18x). As a coupon for this class of part, print a full-size rim sector on T3 (back shroud down, blade roots up), or the whole impeller at the best scale as a shape demonstrator.
