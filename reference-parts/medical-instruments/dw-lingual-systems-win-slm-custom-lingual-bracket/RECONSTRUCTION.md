# WIN-vSL lingual bracket with an SLM-built body, upper canine (DW Lingual Systems): reconstruction

One of a full set of lingual brackets bonded to the inner surfaces of the teeth, so the appliance is not seen. DW Lingual Systems laser-melts the bracket bodies from about 20 pre-individualized versions, mills each patient's slot position into them, and welds them to custom bases; the WIN-vSL adds a NiTi clip that holds the wire in the vertical slot without ligatures.

Catalog row `dw-lingual-systems-win-slm-custom-lingual-bracket` in [`../catalog.md`](../catalog.md). Process SLM (LPBF) body, material 316L. **Fidelity D**: S1 states the 0.018 in vertical slot and the features (curved occlusal wings, gingival hooks, a NiTi clip, a flat build), S2 the laser-melted body, the re-milled slot and the welded base; no body or base size is published. The bracket is drawn as a typical flat lingual bracket on a mean upper canine (S3), so D with a stated slot. The material is drawn as 316L: S2 says only 'metal powder', and the catalog row records a steel alloy.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`dw-lingual-systems-win-slm-custom-lingual-bracket.step`](dw-lingual-systems-win-slm-custom-lingual-bracket.step), [`dw-lingual-systems-win-slm-custom-lingual-bracket.stl`](dw-lingual-systems-win-slm-custom-lingual-bracket.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Angulationskontrolle pur: das neue selbstligierende WIN-Bracket (KN Kieferorthopaedie Nachrichten 09/22)](https://www.zwp-online.info/fachgebiete/kieferorthopaedie/multibandtechnik/angulationskontrolle-pur-das-neue-selbstligierende-win-bracket) (ZWP online; figures by DW Lingual Systems and an orthodontic practice, 2022-09-12) | copyrighted, cited only | the WIN-vSL bracket: a vertical slot of exactly 0.018 in held closed by a c-shaped superelastic NiTi clip; bracket bodies made by selective laser melting; about 20 pre-individualized versions differing mainly in width and in the inclination of the wings and hooks; the individual bracket information is programmed in by a subtractive process, so the bracket stays as flat as the original WIN; curved occlusal wings behind which a thin round wire can be laid, and gingival hooks; archwires from 0.012 in round to 0.016 x 0.024 in steel |
| S2 | [WIN lingual brackets (orthodontic practice information page)](https://www.madsen.de/en/wp-json/wp/v2/pages/12743) (madsen.de (German orthodontic practice), ) | copyrighted, cited only | the bracket body is laser-melted from metal powder, not cast; the slot is re-milled; the bodies are welded to prefabricated bracket bases |
| S3 | [Wheeler's Dental Anatomy, Physiology and Occlusion, 10th ed. (tooth-measurement tables)](https://doi.org/10.1016/C2012-0-01325-2) (Nelson SJ, 2015) | copyrighted, cited only | mean maxillary canine crown: 7.5 mm mesiodistal, 8.0 mm labiolingual, 10.0 mm tall |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. S1 states the slot (0.018 in, vertical, i.e. opening toward the occlusal edge) and the features: curved occlusal
   wings, gingival hooks, a c-shaped NiTi clip and a body as flat as the original WIN. S2 states the laser-melted body,
   the re-milled slot and the weld to a prefabricated base. No sizes are published for the body or base.
2. The base is a 0.4 mm shell, 5.5 x 5 mm, curved to a 6 mm radius, on a mean upper canine (S3: 7.5 mm wide).
3. The body is 3.0 x 1.5 x 2.8 mm. The slot is 0.457 mm wide and 0.635 mm deep, opening occlusally, with its inner
   wall 0.45 mm from the base. A 0.55 mm lip stands 0.7 mm above the body on the lingual side (the curved occlusal
   wings), and a 0.7 mm round hook leaves the gingival edge.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `slot_w` | 0.457 mm | S1 (stated): the slot is exactly 0.018 in | exact (design) |
| `slot_d` | 0.635 mm | est.: 0.025 in slot depth, the usual partner of a 0.018 in slot; S1's largest wire is 0.016 x 0.024 in | +-0.05 mm |
| `pad_w` | 5.5 mm | est.: base covers most of the canine's lingual surface mesiodistally (7.5 mm crown, S3) | +-1 mm |
| `pad_h` | 5 mm | est.: base height from the cingulum toward the incisal third | +-1 mm |
| `pad_t` | 0.4 mm | est.: prefabricated custom base thickness | +-0.15 mm |
| `pad_r` | 6 mm | est.: radius of the lingual surface's mesiodistal curvature the base follows | +-2 mm |
| `body_w` | 3 mm | est.: body width mesiodistally (S1: widths are pre-individualized) | +-1 mm |
| `body_h` | 2.8 mm | est.: body height, gingival to occlusal | +-0.5 mm |
| `body_y` | 1.5 mm | est.: body projection lingually from the base ('flat', S1) | +-0.5 mm |
| `slot_y` | 0.45 mm | est.: slot's inner wall 0.45 mm from the base | +-0.2 mm |
| `wing_h` | 0.7 mm | est.: curved occlusal wings stand 0.7 mm above the body and curl toward the tooth | +-0.3 mm |
| `hook_d` | 0.7 mm | est.: gingival hook wire diameter | +-0.2 mm |
| `hook_l` | 1.4 mm | est.: gingival hook length | +-0.5 mm |

## What the evidence pins down

- a vertical slot of 0.018 in, opening occlusally, closed by a c-shaped superelastic NiTi clip (S1)
- the body is laser-melted, the slot re-milled and the body welded to a prefabricated base (S1, S2)
- curved occlusal wings and gingival hooks, and a flat overall build (S1)

## Still guessed

- the real body, wing and hook shapes (S1's fig. 1 shows the design without a scale)
- the base outline, which follows each tooth
- the clip (a separate NiTi part, not drawn)
- the steel grade
- **Plausible, not from evidence:** which tooth: an upper canine, where S1's cases show the vertical slot's angulation control
- **Plausible, not from evidence:** the base as a 5.5 x 5 x 0.4 mm shell curved to a 6 mm radius
- **Plausible, not from evidence:** the body (3.0 x 1.5 x 2.8 mm), the wing lip and the hook
- **Plausible, not from evidence:** the 0.025 in slot depth (S1 states only the 0.018 in width)

## Model and FT-1

- Bounding box 5.5 × 3.0 × 5.3 mm, volume 0.0 cm³ (0.2 g in 316L by handbook density; 0.1 g in AlSi10Mg), valid solid: True.
- **FT-1:** fits full size on T3 (112 x 51 mm, 11 mm tall), D40 (39.8 mm, 15 mm tall), D25 (24.8 mm, 15 mm tall).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 3.62 (up axis y, height 3.04 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 4.94 (up axis y, height 3.04 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 3.07 (up axis y, height 3.04 mm)
- Fine features: smallest channel/hole 0.457 mm full size: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: the whole bracket at full size (about 5.5 x 2.5 x 6 mm)

## Printing it on FT-1

The bracket is about 5.5 x 2.5 x 6 mm and fits any FT-1 bed many times over. Its 0.457 mm slot is under FT-1's 0.80 mm
line for open channels, so as printed it would need the same re-milling the maker does (S2); printed on FT-1 it tests
how much of the slot survives as built. Steel is the real material; 316L is one of FT-1's powders.
