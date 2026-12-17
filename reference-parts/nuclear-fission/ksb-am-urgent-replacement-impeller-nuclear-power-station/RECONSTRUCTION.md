# Urgently needed replacement pump impeller printed from a digital-warehouse model: reconstruction

Replacement impeller for a pump at a nuclear power station, made within 48 hours from KSB's digital warehouse [S1]

Catalog row `ksb-am-urgent-replacement-impeller-nuclear-power-station` in [`../catalog.md`](../catalog.md). Process metal AM, process not stated (LPBF assumed), material not stated (stainless steel assumed; 316L density used). **Fidelity D**: KSB publishes no size, type, blade count or photo for this impeller (S1 says only that it was made within 48 hours for a nuclear power station from a stored model). The model is a typical closed single-suction impeller of a power-plant auxiliary pump, sized so that it would print overnight (S3, which may be a different case).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`ksb-am-urgent-replacement-impeller-nuclear-power-station.step`](ksb-am-urgent-replacement-impeller-nuclear-power-station.step), [`ksb-am-urgent-replacement-impeller-nuclear-power-station.stl`](ksb-am-urgent-replacement-impeller-nuclear-power-station.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Looking into a 3D printer (Stream of Stories: additive manufacturing)](https://www.ksb.com/en-global/stream-of-stories/technology/additive-manufacturing) (KSB, 2024-09-18) | copyrighted, cited only | impeller for a nuclear power station within 48 hours, digital warehouse |
| S2 | [KSB (fonmag industry insight)](https://formnext.mesago.com/frankfurt/en/industry-insights/fonmag/fonmag_articles_new/ksb.html) (Formnext / Mesago, 2026-06-26) | copyrighted, cited only | Pegnitz AM, PED 2019, DNV AMC3, NAAREA SMR test pump parts |
| S3 | [Reverse engineering: better than the original](https://www.ksb.com/cs-cz/magazine/reverse-engineering-better-than-the-original) (KSB magazine, 2025-07-24) | copyrighted, cited only | 316L auxiliary pump impeller, printed overnight, 48 h, power plant overhaul (nuclear not stated) |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

No geometry is published (S1). The part is drawn as a typical closed single-suction impeller with the field's `radial_impeller()` (nf_shapes.py), using ratios common for low-specific-speed process pumps (eye 0.42 x D2, outlet width 0.06 x D2). The 160 mm diameter is chosen so the part would print overnight on an LPBF machine, as in KSB's related power-plant story (S3); treat every number as a placeholder for the class of part.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `impeller_od` | 160 mm | est.: S3 tells of a power-plant auxiliary-pump impeller printed overnight at Pegnitz (possibly a different case); a ~160 mm closed impeller prints in about that time — impeller outer diameter (D2) | +-60 |
| `eye_d` | 68 mm | est.: eye ~0.42 x D2, typical of a low-specific-speed closed impeller — eye (inlet) diameter | +-15 |
| `b2` | 10 mm | est.: outlet width ~0.06 x D2 — outlet width | +-4 |
| `b1` | 16 mm | est.: inlet width ~1.6 x b2 — blade height at the inlet | +-5 |
| `shroud_t` | 4 mm | est.: typical shroud thickness at this size — back and front shroud thickness | +-1.5 |
| `n_blades` | 6 count | est.: typical closed centrifugal impeller — blade count | +-2 |
| `blade_t` | 3.5 mm | est.: typical blade thickness at this size — blade thickness | +-1 |
| `beta1` | 20 deg | est.: typical inlet blade angle to the tangent — blade inlet angle | +-5 |
| `beta2` | 25 deg | est.: typical outlet blade angle to the tangent — blade outlet angle | +-5 |
| `hub_d` | 40 mm | est.: hub boss around a 25 mm bore — hub boss diameter | +-8 |
| `hub_len` | 15 mm | est.: hub boss length behind the back shroud — hub boss length | +-6 |
| `bore_d` | 25 mm | est.: typical small pump shaft — shaft bore | +-8 |
| `neck_h` | 12 mm | est.: eye neck (wear-ring land) height — eye neck height above the front shroud | +-5 |
| `neck_t` | 5 mm | est.: eye neck wall — eye neck wall thickness | +-2 |
| `keyway_w` | 8 mm | est.: DIN 6885 key for a 22-30 mm shaft — keyway width | +-2 |
| `keyway_d` | 3.3 mm | est.: DIN 6885 hub keyway depth for an 8 x 7 key — keyway depth into the hub | +-0.5 |

## What the evidence pins down

- a pump impeller for a nuclear power station, printed from a digital-warehouse model and delivered within 48 hours (S1)

## Still guessed

- type (closed, semi-open or open), size, blade count and shape
- alloy (a related KSB story names 316L, S3)
- pump and plant
- **Plausible, not from evidence:** the whole geometry: a 160 mm closed impeller with six backward-curved blades, coned front shroud, eye neck and keyed hub

## Model and FT-1

- Bounding box 159.9 × 159.9 × 51.0 mm, volume 183.9 cm³ (1462.1 g in not stated (stainless steel assumed; 316L density used) by handbook density; 491.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.224x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.216 (up axis z, height 51.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.224 (up axis z, height 51.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.13 (up axis z, height 51.0 mm)
- Fine features: none flagged
- Full-size section that fits: an 11 mm slice of the back shroud with blade roots, as a ~100 x 47 mm rim sector on T3, or the 40 mm hub with its keyed bore on D40 at 0.9x

## Printing it on FT-1

A 160 mm, 51 mm tall impeller does not fit FT-1 whole (best about 0.22x, on the D40 plate). As a coupon for this class of part, print a full-size rim sector on T3 (back shroud down, blade roots up), or the whole impeller at the best scale as a shape demonstrator; its closed passages need powder removal through the 10 mm outlets.
