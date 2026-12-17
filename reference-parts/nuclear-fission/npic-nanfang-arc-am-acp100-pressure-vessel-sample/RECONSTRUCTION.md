# ACP100 reactor pressure vessel sample (test piece) made by heavy-metal 3D printing: reconstruction

Test piece for the reactor pressure vessel of the ACP100 (Linglong One) small modular reactor, printed to show that a heavy low-alloy steel vessel section can be made by arc-based AM [S1][S2][S3]

Catalog row `npic-nanfang-arc-am-acp100-pressure-vessel-sample` in [`../catalog.md`](../catalog.md). Process arc-based heavy-metal 3D printing ("electric melting" / electro-fusion forming, wire-arc DED type), material 508-III low-alloy steel (SA508 Gr.3 type; 7.85 g/cm3 used). **Fidelity D**: Only the part type (an ACP100 pressure vessel sample), the printing route and the material class are public (S1-S3); no image or dimension. The model is a generic thick shell ring with a nozzle boss in the researcher's estimated 1 m envelope.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`npic-nanfang-arc-am-acp100-pressure-vessel-sample.step`](npic-nanfang-arc-am-acp100-pressure-vessel-sample.step), [`npic-nanfang-arc-am-acp100-pressure-vessel-sample.stl`](npic-nanfang-arc-am-acp100-pressure-vessel-sample.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [China 3D-prints first ACP100 pressure vessel sample](https://en.imsilkroad.com/p/58182.html) (Xinhua Silk Road (Xinhua), 2016-12-20) | copyrighted, cited only | NPIC printed the first ACP100 pressure vessel sample; heavy-metal 3D print technology by Nanfang Zengcai |
| S2 | [CGN: metal 3D-printed chiller end cover completes engineering demonstration application at Daya Bay NPP (Chinese)](https://www.nbd.com.cn/articles/2018-02-12/1192392.html) (National Business Daily (nbd.com.cn), 2018-02-12) | copyrighted, cited only | mentions ACP100 small-reactor pressure vessel test piece printed December 2016 |
| S3 | [A Review of the Latest Developments in the Field of Additive Manufacturing Techniques for Nuclear Reactors](https://doi.org/10.3390/cryst12070918) (Nuclear Power Institute of China, Crystals 12(7) 918, 2022-06-28) | CC BY 4.0 | AM applied to 'the pressure vessel of a small reactor with 508-III steel' |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

Xinhua reports that NPIC printed the first ACP100 pressure vessel sample using Nanfang Zengcai's heavy-metal 3D printing (S1); NPIC's review says the small-reactor vessel work used 508-III steel (S3). No geometry is published. The sample is drawn as a 1 m shell ring with a 100 mm wall (the researcher's estimates; the full ACP100 vessel is ~3.4 m across, est.), 600 mm tall, with one radial nozzle boss through the wall at mid-height. Treat every number as a placeholder.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `sample_outer_diameter` | 1000 mm | est.: reduced-scale vessel sample; full ACP100 RPV is ~3.4 m diameter (est.) — sample outer diameter | +-600 |
| `wall_thickness` | 100 mm | est.: thick low-alloy steel shell representative of an RPV — wall thickness | +-60 |
| `sample_h` | 600 mm | est.: shell-ring test piece height — sample height | +-300 |
| `nozzle_od` | 300 mm | est.: nozzle boss, the feature that distinguishes a vessel shell course from a plain ring — nozzle boss outer diameter | +-120 |
| `nozzle_bore` | 150 mm | est. — nozzle bore | +-60 |
| `nozzle_proj` | 150 mm | est.: boss projection beyond the shell outer surface — nozzle boss projection | +-80 |

## What the evidence pins down

- NPIC printed the first ACP100 pressure vessel sample in China with Nanfang Zengcai's heavy-metal printing, reported December 2016 (S1, S2)
- NPIC's AM work on the small-reactor pressure vessel used 508-III steel (S3)

## Still guessed

- size, shape and features of the sample (shell ring, head or nozzle section)
- wall thickness
- test results
- **Plausible, not from evidence:** the whole geometry: a 1 m shell ring, 100 mm wall, 600 mm tall, with one 300 mm nozzle boss

## Model and FT-1

- Bounding box 1149.4 × 999.7 × 600.0 mm, volume 176221.3 cm³ (1383337.5 g in 508-III low-alloy steel (SA508 Gr.3 type; 7.85 g/cm3 used) by handbook density; 470511.0 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.025x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.0183 (up axis z, height 600.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.025 (up axis z, height 600.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0178 (up axis z, height 600.0 mm)
- Fine features: none flagged
- Full-size section that fits: a full-size 108 x 47 x 11 mm block across the 100 mm wall, on the T3 plate

## Printing it on FT-1

A 1 m, ~1.4 t shell is far beyond FT-1 and was made by wire-arc DED in a low-alloy steel FT-1 does not print. The only meaningful FT-1 print is a full-size block across the wall for comparison with a 316L coupon.
