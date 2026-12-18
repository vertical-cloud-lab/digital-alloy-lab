# Titan / Trojan periscope clamp, additively manufactured in steel (Babcock, 2023): reconstruction

Small steel clamp (S2: 'the periscope clamp') in the periscope system on the British Army's Titan bridge-layer and Trojan armored engineer vehicles (both on the Challenger 2 hull), which gives the crews sight of their surroundings when closed down. The original was obsolete or needed only in small numbers; Babcock printed replacements at its additive manufacturing center with Plymouth Science Park and fitted them to in-service vehicles in January 2023, the first metal-printed parts on the Army's armored fleets (S1, S2, S3).

Catalog row `babcock-titan-trojan-periscope-steel-am-part` in [`../catalog.md`](../catalog.md). Process Metal AM ('Additive Layer Manufacturing'; LPBF est.), steel, material 316L. **Fidelity D**: outline read from Babcock's photo of the printed parts held in gloved hands (S3): a small stepped L-shaped block with a part number marked on its face, about 47 x 34 mm scaled from the gloved fingers (+-25 %). Each part spans only about 30 px and its depth and any holes are not visible (S1's photo is a stock image of the vehicle, not the part), so the model is an envelope. S1 says steel; the grade is not given, so 316L is assumed for the mass estimate.

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`babcock-titan-trojan-periscope-steel-am-part.step`](babcock-titan-trojan-periscope-steel-am-part.step), [`babcock-titan-trojan-periscope-steel-am-part.stl`](babcock-titan-trojan-periscope-steel-am-part.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [Babcock produces first 3D metal parts for UK's armoured fleets](https://www.army-technology.com/news/babcock-produces-first-3d-metal-parts-for-uks-armoured-fleets/) (Army Technology, 2023-01-13) | copyrighted text; photo MOD/Defence Imagery via Flickr, CC BY-SA 2.0 | 'the steel components have been fitted onto in-service Titan and Trojan vehicle fleets'; 'used on the vehicles' periscope system'; obsolete parts printable 'in just days'. Its photo, captioned 'The 3D metal part featured on the Titan armoured vehicle's periscope system', is a stock MOD image of a Titan carrying its bridge: the part itself is not visible in it |
| S2 | [Babcock installs first AM parts in active British Army vehicles](https://www.metal-am.com/babcock-installs-first-3d-printed-parts-in-active-british-army-vehicles/) (Metal AM magazine, 2023-01-17) | copyrighted, cited only | second account, read through a browser on a university network on 2026-12-18 (the site refuses the runner): steel components, the first AM parts supplied to the MOD, fitted to in-service Titan and Trojan vehicles as part of a periscope system; it names the part: 'parts that are obsolete or required in low quantity (such as the periscope clamp)' |
| S3 | [Babcock produces first 3D metal parts for British Army Titan and Trojan vehicle fleets](https://militaryleak.com/2023/01/14/babcock-produces-first-3d-metal-parts-for-british-army-titan-and-trojan-vehicle-fleets) (Military Leak, 2023-01-14) | copyrighted, cited only (photo kept out of the repo) | Babcock's photo 'Babcock engineers first 3D metal parts for British Army to tackle obsolescence. (Photo by Babcock)' (800 x 548 px): two engineers each hold one small printed steel part, a stepped L-shaped block with a part number marked on its face, in gloved hands; shape and size are read from it |
| S4 | [British Army tackles obsolescence with their first metal 3D printed parts](https://3dadept.com/british-army-tackles-obsolescence-with-their-first-metal-3d-printed-parts/) (3D ADEPT Media, 2023-01) | copyrighted, cited only | the same Babcock photo (465 x 350 px) and account |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

1. Babcock's photo (S3, also in S4) shows two printed parts in gloved hands: each a stepped L-shaped block, its tall
   end about 0.6 of the length and its lower step about 0.46 of the height, with a part number marked on the face.
2. A gloved finger (about 22 mm) spans about 15 px, so about 1.45 mm/px: the part is about 47 x 34 mm.
3. The depth (18 mm) and the hole in the lower step are assumed. S1's photo shows only a Titan carrying its
   bridge, so no published view shows the part fitted or its depth.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `length` | 47 mm | S3 photo, each part spans about 30-33 px at about 1.45 mm/px (gloved fingers for scale) — sets the scale of the rest | +-25 % |
| `height` | 34 mm | S3, about 23-24 px tall | +-25 % |
| `step_len` | 18.8 mm | S3, the lower step takes about 0.4 of the length | +-25 % |
| `step_h` | 15.64 mm | S3, the lower step stands about 0.46 of the full height | +-25 % |
| `depth` | 18 mm | est.: not visible (the parts lie in the palm); a block about 0.4 of its length deep | +-50 % |
| `hole` | 6.6 mm | est.: an M6 clearance hole through the lower step (no hole visible at this resolution) | +-2 mm |
| `edge_r` | 1 mm | est.: edge break | +-1 mm |

## What the evidence pins down

- a small stepped (L-profile) steel block, about 47 x 34 mm, marked with a part number (S3)
- steel, fitted to the periscope system of in-service Titan and Trojan vehicles in January 2023 (S1)
- the part is the periscope clamp (S2)

## Still guessed

- the depth and every hole, slot or thread
- how the clamp holds the periscope
- the steel grade and the printing process
- **Plausible, not from evidence:** the through hole in the lower step
- **Plausible, not from evidence:** the depth
- **Plausible, not from evidence:** edge breaks

## Model and FT-1

- Bounding box 47.0 × 18.0 × 34.0 mm, volume 21.9 cm³ (174.3 g in 316L by handbook density; 58.5 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.626x on D40 (39.8 mm, 15 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.611 (up axis y, height 18.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.626 (up axis y, height 18.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.418 (up axis z, height 34.0 mm)
- Fine features: none flagged
- Full-size section that fits: the whole part fits the T3 plate at full size lying on its side (47 x 34 mm footprint) if its 18 mm depth is sliced into two 9 mm builds, or at 0.6x whole

## Printing it on FT-1

At about 47 x 18 x 34 mm the part is small: lying on its L-profile face it covers 47 x 34 mm of the T3 plate but
stands 18 mm tall, over the 11 mm build height, so print it at about 0.6x whole, or full size in two slices along its
depth. It would make a good full-size, like-for-like LPBF print in 316L once its depth and holes are known.
