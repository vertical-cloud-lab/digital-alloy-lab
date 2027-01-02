# 3D-printed lower tube socket (bottom nozzle) prototype for CAP1400 fuel (CNNC, China North Nuclear Fuel): reconstruction

Bottom end fitting of a CAP1400 (17x17 PWR) fuel assembly: seats the assembly on the lower core plate, anchors the guide thimbles and, through its small flow holes, limits the size of debris entering the bundle (S2, S4).

Catalog row `cnnc-cap1400-am-lower-tube-socket-prototype` in [`../catalog.md`](../catalog.md). Process LPBF (selective laser melting per a trade-page search summary, unverified) [S3], material not stated (stainless steel assumed; 316L density used). **Fidelity D**: No image or dimension of the printed part was examined. The model is a conventional 17x17 debris filter bottom nozzle in the AP1000 envelope (S4: 8.426 in, 0.496 in pitch; the AP1000 bottom nozzle is a DFBN), with flow holes sized from the conventional DFBN patent (S7); CAP1400 is assumed to keep the AP1000 17x17 assembly (est.).

Files: [`build.py`](build.py) (CadQuery; every number is a named `Dim` with its source), [`cnnc-cap1400-am-lower-tube-socket-prototype.step`](cnnc-cap1400-am-lower-tube-socket-prototype.step), [`cnnc-cap1400-am-lower-tube-socket-prototype.stl`](cnnc-cap1400-am-lower-tube-socket-prototype.stl), [`part.yaml`](part.yaml), [`render.png`](render.png). Rebuild with `python build.py` in the CadQuery environment.

![render](render.png)

## Sources

| Id | Source | License | Used for |
|---|---|---|---|
| S1 | [3D printing debuts in nuclear fuel elements manufacturing](https://subsites.chinadaily.com.cn/cnnc/2016-01/12/c_1022876.htm) (CNNC (China Daily CNNC site), 2016-01-12) | copyrighted, cited only | CAP1400 prototype component printed Jan 9, 2016 at China North Nuclear Fuel |
| S2 | [China's CNNC Uses 3D Printing To Produce Fuel Assembly Component](https://www.nucnet.org/news/china-s-cnnc-uses-3d-printing-to-produce-fuel-assembly-component) (NucNet, 2016-01-18) | copyrighted, cited only | lower tube socket, pre-acceptance, BLT printer |
| S3 | [Eplus3D project page on the CAP1400 lower tube base](https://trends.directindustry.com/eplus3d/project-235666-1127878.html) (DirectIndustry e-magazine, ) | copyrighted, cited only | NOT OPENED in full (JS page); search summary says SLM at plant 202 |
| S4 | [AP1000 Design Control Document, Tier 2 Chapter 4 Reactor, Rev. 16, Table 4.1-1 (ADAMS ML071580895)](https://www.nrc.gov/docs/ML0715/ML071580895.pdf) (Westinghouse Electric Company / US NRC, 2007) | copyrighted, cited only | 17x17 overall 8.426 x 8.426 in, rod pitch 0.496 in |
| S5 | [China uses 3D printing in fuel assembly manufacture](https://www.neimagazine.com/news/china-uses-3d-printing-in-fuel-assembly-manufacture-4788787/) (Nuclear Engineering International, 2016-01-20) | copyrighted, cited only | CAP1400 lower tube socket, CNNC units and NanFang AM, BLT printer, pre-acceptance |
| S6 | [A Review of the Latest Developments in the Field of Additive Manufacturing Techniques for Nuclear Reactors](https://doi.org/10.3390/cryst12070918) (Nuclear Power Institute of China, Crystals 12(7) 918, 2022-06-28) | CC BY 4.0 | 'the bottom nozzle of a fuel assembly with 304L steel' |
| S7 | [US 4,900,507 A, Nuclear fuel assembly debris filter bottom nozzle](https://patents.google.com/patent/US4900507A/en) (Westinghouse Electric Corp., 1990-02-13) | US patent (public domain drawings) | conventional DFBN: flow holes about 0.190 +-0.008 in diameter at about 16 per square inch, with short inlet chamfers |

No third-party image that is not public domain or openly licensed is committed; such sources are cited above by link and figure.

## Method

A conventional 17x17 debris filter bottom nozzle in the AP1000 envelope (S4): a chamfered square box with a 15 mm perforated top plate, a skirt and four corner legs, two with alignment-pin holes. Flow holes are 4.83 mm (0.190 in, S7) on half the rod pitch, four per rod cell (16.3 per square inch, S7 says about 16), left out of the 25 guide-thimble and instrument cells, which get counterbored thimble-screw holes on the 17x17 pattern (`nf_common.GT_17x17`). The 1,056 holes are one boolean cut; the STL is meshed at 0.3 mm chord tolerance, because a face with about 1,000 round holes meshed at 0.06 mm exceeds the 3 GB cap.

## Dimensions

| Dimension | Value | Source | Uncertainty |
|---|---|---|---|
| `nozzle_envelope` | 214.02 mm | S4 Table 4.1-1 (AP1000 17x17 overall 8.426 in, stated); CAP1400 lattice assumed equal (est.: CAP1400 is an enlarged AP1000, S2) — nozzle envelope (square) | +-2 |
| `rod_pitch` | 12.598 mm | S4 Table 4.1-1 (0.496 in, stated) — rod pitch (sets the hole and boss pattern) | +-0.01 |
| `flow_hole` | 4.83 mm | S7 (0.190 in, stated for the conventional DFBN); the AP1000 bottom nozzle is a DFBN (S4) — flow hole diameter | +-0.2 |
| `hole_pitch` | 6.299 mm | S7 (about 16 holes per square inch) drawn as four holes per rod cell on half the rod pitch (16.3 per square inch) — flow hole pitch | +-0.3 |
| `height` | 68 mm | est.: typical 17x17 bottom nozzle height (not stated for CAP1400) — overall height including legs | +-15 |
| `plate_t` | 15 mm | est.: adapter (top) plate of a DFBN — top plate thickness | +-5 |
| `skirt_t` | 6 mm | est. — skirt wall | +-2 |
| `leg` | 30 mm | est.: corner pad size typical of 17x17 bottom nozzles — corner leg size | +-8 |
| `leg_h` | 12 mm | est. — leg height below the skirt | +-6 |
| `pin_hole` | 13 mm | est.: lower core plate alignment-pin hole in two diagonal legs — alignment pin hole | +-3 |
| `chamfer` | 8 mm | est.: chamfered vertical corners, as on Westinghouse-type nozzles — corner chamfer | +-3 |
| `gt_hole` | 10 mm | est.: thimble-screw hole at each guide-thimble and the instrument position — guide-thimble screw hole | +-2 |
| `gt_cbore` | 16 mm | est.: counterbore for the thimble-screw head on the underside — screw head counterbore | +-3 |
| `gt_cbore_d` | 6 mm | est. — counterbore depth | +-2 |

## What the evidence pins down

- a CAP1400 lower tube socket (bottom nozzle) prototype printed on 2016-01-09 at China North Nuclear Fuel (S1, S2)
- AP1000 17x17 envelope 8.426 in square and 0.496 in rod pitch (S4); the AP1000 bottom nozzle is a debris filter bottom nozzle whose flow passages limit debris size (S4)
- conventional DFBN flow holes about 0.190 in at about 16 per square inch (S7)

## Still guessed

- everything specific to the CNNC prototype: material, hole layout, height, legs
- whether the CAP1400 assembly keeps the AP1000 envelope
- **Plausible, not from evidence:** the whole shape: a typical Westinghouse-type 17x17 DFBN (perforated top plate on a skirt with four corner legs), not the CNNC prototype itself
- **Plausible, not from evidence:** height, plate thickness, skirt, legs and pin holes
- **Plausible, not from evidence:** thimble-screw holes and counterbores at the 25 guide-thimble and instrument positions

## Model and FT-1

- Bounding box 214.0 × 214.0 × 68.0 mm, volume 591.6 cm³ (4703.2 g in not stated (stainless steel assumed; 316L density used) by handbook density; 1579.6 g in AlSi10Mg), valid solid: True.
- **FT-1:** does not fit full size; best is 0.162x on T3 (112 x 51 mm, 11 mm tall) (or print a full-size section).
  - T3 (112 x 51 mm, 11 mm tall): largest scale 0.162 (up axis z, height 68.0 mm)
  - D40 (39.8 mm, 15 mm tall): largest scale 0.123 (up axis z, height 68.0 mm)
  - D25 (24.8 mm, 15 mm tall): largest scale 0.0713 (up axis z, height 68.0 mm)
- Fine features: smallest wall 0.238 mm at 0.162 scale: near FT-1's resolution (< 0.4 mm, est.); smallest channel/hole 0.781 mm at 0.162 scale: near FT-1's resolution (< 0.8 mm, est.)
- Full-size section that fits: a full-size 3 x 3-cell corner of the top plate with one leg (about 40 x 40 x 15 mm, cut down from 68 mm) on D40

## Printing it on FT-1

The nozzle is 214 mm square: far beyond FT-1. A full-size corner (3 x 3 cells with a leg and its pin hole, about 40 x 40 mm, cut to 15 mm) fits D40 and carries the 4.83 mm flow holes with 1.5 mm ligaments, the feature that sets the debris cut-off. Print the plate face down on the build plate is not possible with the legs; print legs down and let the plate bridge the skirt, or print the plate alone.
